<!--
title: Operations
description: "How to stop, start, shut down, back up and restore the robot -- as exact commands with what they do and how to undo them; also how to restart one program, cure the camera, recover from a fault and save the robot's state."
part: software
status: draft
order: 11
group: Run it and set it up
-->
# Operations

The robot's programs drive the legs, the arm and the sensors. They run on the robot's computer, start as one set at power-on, and stay until you stop them or switch the
robot off. You will want to stop them, because a program of your own often needs the same hardware. After this page you can do that, start them again, find a fault, shut
the robot down and save its state. All you need is a login on the computer and a support for the robot.

Remember two moments. When the programs start, the legs and the arm move by themselves. When the power goes off, every joint lets go.

The stop command, the cure for the camera and the script that saves the robot's state were run on the examined robot. The other procedures come from the maker's manual, scripts and
service settings, and say so where nobody tried them. A backup of both memories was made and checked, but none was ever written back.

Read first: [how to log in](network.md#connect-to-the-robot). Type every command on the computer, not in [the container](container.md), unless a step says otherwise.

One hazard belongs to every procedure that stops programs or switches the power off:

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

## How the robot's programs start and stop

Follow the set of programs from one power-on to the next. When the computer starts, Ubuntu runs the service `start_app_node.service`, and this starts the whole set
([the chain in full](startup.md#how-one-start-runs-from-the-switch-to-the-beep)). The programs run in the container `rospider`, a closed-off second Linux system, and exchange messages through ROS 2.
Docker, the program that runs the container, is restarted on the way.

Among these programs are the three that every motion command passes: the walking program (`/controller`), the servo program (`/controller_manager`) and the board driver
(`/ros_robot_controller`). The board driver speaks to the control board, which drives the 24 servos in the joints. Near the end of the start another program moves all legs and the arm into the start pose.

To stop the set, you run the maker's stop script. It ends the programs in the container and leaves the rest alone: the computer, the container and the control board go on running. The servos
keep holding their position. The power switch takes their force away, but shutting down the computer should not (inferred).

The drawing shows these states and what leads from one to the next. The two arrows that lead into "Programs running" both move the joints.

```mermaid
stateDiagram-v2
  off: Switched off, joints limp
  running: Programs running, robot obeys commands
  stopped: Programs stopped, joints hold
  halted: Computer shut down, joints should still hold (inferred)
  [*] --> off
  off --> running: power switch ON, joints move
  running --> stopped: stop script
  stopped --> running: restart the service, joints move
  running --> halted: sudo poweroff
  stopped --> halted: sudo poweroff
  halted --> off: power switch OFF, joints go limp
```

This has three consequences:

- A stop lasts until you start the programs or switch the robot off and on, because the service does not restart what has ended.
- Every start moves the joints, wherever they are at that moment.
- A program that runs on the computer itself survives the stop. One of them, which watches the two buttons, goes on holding the control board's port.

Each step of the start, with its time, is on [start-up](startup.md#the-steps-in-order).

How this is known: the service's settings, the start script and the holding force after a stop are measured, and the start pose was seen on 2026-12-28. What the stop script ends is read from the script. That the
joints go limp without power, and that the servos keep their power when the computer shuts down, is inferred.

## See what is running

Before you stop or start anything, find out which of these states the robot is in. The three commands change nothing. They follow the chain of the start, from the service to the programs. For a quick
answer use the last row, because it shows the programs themselves:

| Question | Command | What you see |
|---|---|---|
| Has the service that starts the robot's programs run? | `systemctl status start_app_node.service` | "active (running)" while the programs it started are running |
| Is the container running? | `docker ps` | One line for `rospider` with "Up" in it |
| Which programs run in it? | `docker top rospider` | One line per program; with the robot's programs stopped, only the container's own `/bin/zsh` and what you started yourself |

These commands show that a program is there, not that ROS 2 can reach it. So also ask ROS 2 which programs answer (run on the examined robot):

```sh
docker exec -u ubuntu -w /home/ubuntu rospider /bin/zsh -c 'source ~/.zshrc; ros2 node list'
```

On a robot that is ready, the list holds about forty names, among them the three motion programs named above. The rest of the check is on
[start-up](startup.md#how-to-tell-that-the-robot-is-ready).

If a program is missing, look for its messages in the container. Each start of the programs writes a new folder there, under `/home/ubuntu/.ros/log`. Do not search the system journal,
because the service throws its output away.

How this is known: measured on 2026-12-29 (`docker ps`, the list of ROS 2 programs and the service's settings) and 2026-12-28 (the log folder).
`docker top` and `systemctl status` are ordinary commands of Docker and Ubuntu; no run of them was recorded.

### What the programs use of the computer

If your own program runs slowly, the maker's programs may be the reason. Even while the robot is idle they keep about 2.1 of the 4 processor cores busy, so less than half of the computer is left for you.
One program takes most of it: the camera's driver needs nearly a whole core all the time. The next two are the gamepad's program and one of the app's modes, which both run although nobody uses them.

| Program | Share of one core | What it is |
|---|---|---|
| `aurora930_node` | 94 percent | driver of the depth camera |
| `joystick_control` | 29 percent | gamepad |
| `intelligent_kick` | 20 percent | app mode that kicks a ball |
| `joint_state_publisher` | 17 percent | publishes the joint positions |
| `search_kinematics_solutions` | 14 percent | calculates arm positions |
| one `python3` | 10 percent | name not shown by the command |
| `servo_controller` | 9 percent | the servo program |
| each of the others | under 5 percent | |

The working memory is less of a limit. The programs held 772 MB, and another 377 MB of theirs had been moved to the swap. Of the 3963 MiB in all, 1890 MiB could still be had for new programs. The desktop, which the robot does not need for walking,
held about 395 MB more. To see the same on your robot, type this on the computer; it changes nothing:

```sh
docker stats --no-stream
ps -eo pcpu,rss,comm --sort=-pcpu | head -15
free -m
```

`docker stats` shows the container's whole share, where 100 percent is one core; the examined robot showed 214. Its figure for the memory, 1.37 GiB, is higher than the 772 MB, because it counts copies of files that the kernel gives back when memory is needed.
In the list of `ps`, `%CPU` is the average since a program started, and names are cut at 15 letters; the table gives them in full. If you need the processor for yourself, [stop the robot's programs](#stop-the-robots-programs). That stops walking, camera and sensors too.

How this is known: [measured on 2026-12-29](../evidence/2026-12-29-system-load-and-graphics/README.md) on one robot in the power mode `MAXN`, about 19 hours after the start, over 20 seconds. The robot did not move and its servos had no power. The load while it
walks or while an app mode is in use was not read.

## Stop the robot's programs

Once you know that the programs run, stop them before you start a program that uses the same hardware. The maker's manual asks for this before nearly every example.

1. **End any walk** ([how](../api/walking.md#stop-the-robot)), because the stop script was tried only with the robot standing still.
2. **Set the robot on a stand or on its body, and support the arm.** What the joints do at the moment the programs end is not recorded.
3. **Run the maker's stop script** (run on the examined robot):

   ```sh
   docker exec -u ubuntu rospider bash /home/ubuntu/.stop_ros.sh
   ```

   The command may end with an error or the word `Killed`, because by its code the script ends itself too. Judge by the next step.
4. **Check with `docker top rospider`.** You should see none of the robot's programs. The servos still hold their position.

The script ends, at once and without letting them close down, all programs in the container that have "ros" in their command line. That can include
[a program of yours](#limits-and-known-problems).

To undo the stop, [start the programs again](#start-the-robots-programs-again), or switch the robot off and on. If you do not want them at the next power-on either,
[choose what starts](#choose-what-starts-at-power-on).

The manual names a second way, `sudo systemctl stop start_app_node.service`. Use the script instead, because nobody has tried whether the programs in the container end with the service.

How this is known: measured (run on 2026-12-28; two readings on that day with the programs stopped found the holding force of all 24 servos on) and the script on the robot. The manual names both ways in
[Hiwonder's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.7.3.

### Free the control board's port as well

After the stop one more program still holds the control board's serial port, `/dev/rrc`: the one that watches the two buttons of the expansion board. It runs on the computer, where the stop script does
not reach it. By its code it only sends beeps and reads nothing, so it does not take replies away from your program. Stop its service if you need the port for yourself alone (run on the examined robot):

```sh
sudo systemctl stop button_scan.service
```

To see that the port is free, type `sudo fuser -v /dev/ttyACM0`. It names every program that still holds the port, also those in the container, and prints nothing if there is none. On the examined robot it printed nothing after both stops. The two buttons then do nothing, so you cannot shut the computer down with one of them either. To undo it, type `sudo systemctl start button_scan.service`. The way your program opens the port matters too:

<!-- BEGIN GENERATED hazards id=serial-port-reset-lines form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](../api/control-board-serial-protocol.md#link-settings))
<!-- END GENERATED -->

How this is known: measured on 2026-12-29, when two programs held the port open, and again that day when [both had been stopped](../evidence/2026-12-29-makers-system-after-restarts/README.md), twice, with the servos without power. That the buttons then do nothing was not tried. What the button program sends is read from its code, `/home/ubuntu/wifi_manager/button_scan.py`.

## Start the robot's programs again

This is the way back after a stop, and also after the board driver has ended by itself. **The joints move:** near the end of the start all legs and the arm go to the start pose within one second,
from wherever they are. With one accessory plugged in, the robot can also walk afterward:

<!-- BEGIN GENERATED hazards id=voice-device-moves-robot form=short -->
- HAZARD: If the maker's voice device is plugged in, every start of the robot also starts a program that walks on spoken words. ([full text](../api/using-display-and-controls.md#spoken-orders))
<!-- END GENERATED -->

1. **Rest the body and the arm on a stand or a support,** not in your hands. Keep hands, cables and tools clear.
2. **Leave any shell you have open in the container,** because the start restarts Docker and ends every one of them.
3. **Restart the service** (not run on the examined robot):

   ```sh
   sudo systemctl restart start_app_node.service
   ```

   It runs the maker's start script again, which waits about 15 seconds before it starts the programs.
4. **Wait for the beep, then look at the list of programs,** as in [see what is running](#see-what-is-running). The beep comes about 100 seconds after the programs were started and tests nothing, so only the
   list tells you that they run. If programs are missing, go to [recover from a fault](#recover-from-a-fault).

To undo the start, [stop the programs](#stop-the-robots-programs).

How this is known: Hiwonder's document ([Hiwonder's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.7.3)
and the start script on the robot; the time of the beep from Hiwonder's code.

<details>
<summary>Start the programs without restarting Docker</summary>

The last line of the start script can be given alone, so that your shells in the container stay open. The joints move in the same way.
[Stop the robot's programs](#stop-the-robots-programs) first, or two copies of them will command the same servos. Rest the body and the arm as in step 1 above. With the option `-d` the
programs keep running after you log out (this form was not tried on the robot):

```sh
docker exec -d -u ubuntu -w /home/ubuntu rospider /bin/zsh -c 'source ~/.zshrc; ros2 launch bringup bringup.launch.py'
```

How this is known: the launch command in it was run by hand on 2026-12-28 after the stop script, and all programs came back. The servo
program was ready and the start pose taken 43 seconds later (measured, from the log of that start).

</details>

## Restart one program

If only one program misbehaves, you can often restart it alone, without a new start of all the others. Do not do this with the board driver, the servo program or the walking program, the three that every
motion command passes. For those, stop and start everything. In a list of processes they are called `ros_robot_controller`, `servo_controller` and `move_controller`.

1. **End the walk if this program makes the robot walk** ([how](../api/walking.md#stop-the-robot)). By the maker's code the robot walks on when the program that gave the command ends.
2. **Look up which launch file starts the program,** on [ROS 2 launch files](../api/ros2-launch-files.md). Do this before you end anything, because some files also start a second copy of the servo programs or move the joints.
3. **Find the program,** in [a shell in the container](container.md#getting-a-shell-with-ros-ready): `pgrep -af <part of its name>` prints its number and command line. The gamepad's
   program, for example, is `joystick_control`.
4. **End it as Ctrl+C would:** `kill -INT <number>`. The command of step 3 should now print nothing.
5. **Start it with its own launch file** ([how](../api/ros2-launch-files.md#starting-a-launch-file-by-hand)). The command of step 3 should list it again.

The change lasts until the programs are started again or the robot is switched off.

How this is known: measured for the camera program only, on 2026-12-28; the next section is that case in full.

## Restart the camera program with larger shared memory

The one program that is known to need such a restart is the camera's, because its pictures can stop arriving [after some minutes](../overview/known-problems.md#camera-pictures-stop-arriving-after-some-minutes).
The camera program hands each picture to other programs through [shared memory](../overview/references.md#eprosima-fast-dds-shared-memory-documentation), a block that its messaging library, Fast DDS, sets up.
As shipped the block holds about 0.5 MB, less than one color picture, and this is most likely the cause (inferred).

The cure is to start the camera program again with a settings file that asks for 64 MB. It moves nothing, and it was run on the examined robot.

1. **Save the settings file.** On the computer, save this text as `/home/ubuntu/docker/tmp/camera-64mb.xml`. The container sees the same file as
   `/home/ubuntu/share/tmp/camera-64mb.xml`.

   ```xml
   <?xml version="1.0" encoding="UTF-8" ?>
   <profiles xmlns="http://www.eprosima.org/XMLSchemas/fastRTPS_Profiles">
     <transport_descriptors>
       <transport_descriptor>
         <transport_id>shared_memory_64mb</transport_id>
         <type>SHM</type>
         <segment_size>67108864</segment_size>
       </transport_descriptor>
       <transport_descriptor>
         <transport_id>udp</transport_id>
         <type>UDPv4</type>
       </transport_descriptor>
     </transport_descriptors>
     <participant profile_name="large_messages" is_default_profile="true">
       <rtps>
         <userTransports>
           <transport_id>shared_memory_64mb</transport_id>
           <transport_id>udp</transport_id>
         </userTransports>
         <useBuiltinTransports>false</useBuiltinTransports>
       </rtps>
     </participant>
   </profiles>
   ```

2. **End the camera program.** In [a shell in the container](container.md#getting-a-shell-with-ros-ready), type the first command, and repeat the second until it prints nothing:

   ```sh
   pkill -INT -f aurora930_node
   pgrep -af aurora930_node
   ```

3. **Start it again** in the same shell:

   ```sh
   FASTRTPS_DEFAULT_PROFILES_FILE=/home/ubuntu/share/tmp/camera-64mb.xml \
     nohup ros2 launch /home/ubuntu/ros2_ws/src/peripherals/launch/include/aurora930_launch.py \
     > /home/ubuntu/share/tmp/camera.log 2>&1 < /dev/null &
   ```

4. **Check the memory and the pictures.** In the container, `ls -l /dev/shm` shows a file of more than 60 MB, and
   `ros2 topic hz /depth_cam/rgb/image_raw` keeps printing a rate (stop it with Ctrl+C).

On the examined robot the color, depth and infrared pictures then each arrived 10.5 times a second for the whole 160 seconds of a recorded walk, with the infrared
picture switched on as well. The program that received them did not need the settings file.

The launch file also starts second copies of two programs that publish the camera's fixed position. They send the same values as the first ones.

You need not undo anything. None of the maker's files is changed, so at the next start of the robot's programs the camera program runs as the maker set it up, and the
fault can return. How to have the settings file at every start is on [delivery settings](../rebuild/ros-setup-delivery.md#more-shared-memory-for-the-pictures) (not tried on the robot).

How this is known: measured on 2026-12-28. There the program was ended by its process number instead of by name.

## Shut down and switch off

At the end of the work, shut the computer down first and cut the power last. The body and the arm come before both, because every joint goes limp with the power. This order of steps was not yet
recorded on the examined robot.

1. **Set the robot on a stand or on its body,** and hold or support the arm.
2. **Shut the computer down:**

   ```sh
   sudo poweroff
   ```

   Your login ends at once, which is not yet the sign that the computer has stopped.
3. **Give it time to stop.** How to tell from the outside that it has, and how long it takes, is not known yet.
4. **Set the power switch to OFF.** Be ready for every joint to go limp. A posture in which the examined robot did not drop is on [first movements](../rebuild/commissioning-joints.md#a-posture-in-which-the-robot-can-be-switched-off); the maker's programs have not been used to reach it.

To start again, unplug the charger if it is in, then switch the robot on ([how](../hardware/power.md#switch-on)). The joints move. If the power went away before the computer was shut down, [look at the file systems](storage-and-boot.md#after-a-loss-of-power) after the start.

**If you cannot log in,** replace step 2 by a button. Hold `KEY2` on the [expansion board](../hardware/expansion-board.md#buttons-and-lights) for about 1.5
seconds until the robot beeps. The program that watches the two buttons then halts the computer (not tried on the robot). Do not take the button `KEY1`, which sits beside it (inferred), because a short press
there ends the network choice made in the phone app.

How this is known: `sudo poweroff` is Ubuntu's own command. The buttons are from Hiwonder's code, `/home/ubuntu/wifi_manager/button_scan.py` on the robot.

## Recover from a fault

Two faults cannot wait for a search, and both end at the power switch:

- **A joint pushes against a stop.** Use the power switch at once. The robot then drops.
- **There is smoke or a smell.** Unplug the charger, use the power switch, and then unplug the battery. The switch alone is not enough, because it does not cut off the battery input and the charger jack
  ([what is protected, and what is not](../hardware/power.md#what-is-protected-and-what-is-not)).

For every other fault, find the first row that fits. The first seven rows go from the computer to the servos, so
the first that fits is closest to the cause. The last six can happen while all programs run.

| What you see | Do this |
|---|---|
| The computer does not start at all | If the servos hold all the same, its supply may have [switched itself off](../hardware/power.md#if-the-computer-goes-dark-while-the-servos-still-hold); try that first. The next step erases the card: write its memory card again ([restore](#restore-a-backup-or-the-makers-image)). If that does not help, the start-up code in the built-in memory may be damaged ([storage and boot](storage-and-boot.md#what-starts-from-where)) |
| The robot is on, but you cannot reach it over your network | Look for its hotspot: it opens one when it cannot join your network. Then see [changing the network](network.md#changing-the-network). The manual also has [a way in over a USB cable](network.md#connect-without-wi-fi) |
| `docker ps` does not list `rospider` | `docker ps -a` shows it with the time it ended; start it with `docker start rospider`, then [start the robot's programs](#start-the-robots-programs-again) |
| The container runs, but the robot's programs do not | [Start them again](#start-the-robots-programs-again) |
| The robot ignores commands, and `ros2 node list` lacks `/ros_robot_controller` | The board driver has ended, and nothing starts it again. Rest the body and the arm on a support, not in your hands, [stop](#stop-the-robots-programs) what is left, then [start again](#start-the-robots-programs-again) |
| No battery, motion sensor or gamepad message comes, and the power switch is off while the computer runs on a supply of its own | The control board can be silent in this state without being broken: [what to do](../hardware/power.md#with-the-power-switch-off-the-control-board-can-send-nothing-at-all) |
| The programs run, but no servo answers | The control board has no battery power, or its firmware has stopped. Support the robot, look at the battery and the power switch, then switch the robot off and on |
| Camera pictures stop for about 2 seconds and go on by themselves | The camera dropped off USB and came back. Nothing needs a restart; [look at its plugs](../hardware/depth-camera.md#the-camera-drops-off-usb-and-comes-back) |
| Camera pictures stop arriving and do not come back | [Restart the camera program](#restart-the-camera-program-with-larger-shared-memory) |
| The storage is full | `df -h /` on the computer. What only grows: small files in `/tmp` and logs under `/home/ubuntu/.ros/log`, both in the container ([details](container.md#files-that-pile-up)). Do not remove the container to gain space |
| The kernel log holds `soctherm: OC ALARM` | The computer's 5 V supply is too weak for the load: [what to do](../hardware/computer-supply.md#when-the-supply-is-too-weak-for-the-computer) |
| A few beeps in a row, again and again | The battery is low: the control board gives this alarm by itself below 9.6 V. Lower the robot, [switch it off](#shut-down-and-switch-off), then [charge it](../hardware/power.md#charge-switch-on-switch-off); never charge it switched on |
| The computer froze, or it restarted by itself | Stay clear of the joints and wait about three minutes: a watchdog most likely restarts it with the robot's programs (inferred; seen only when another kernel hung). If not, support the robot and switch it off and on. Then ask the kernel [why it restarted](operating-system.md#why-the-computer-last-restarted) |

Whatever the fault, never remove the container, because the robot's programs exist nowhere else on the robot ([what is only there](container.md#what-is-only-in-the-container)).

How this is known: the table is put together from the other sections of these pages. Except for the two camera faults, the silent control board and the line in the kernel log, its cases were not seen on the robot under the maker's system. The battery alarm is read
from Hiwonder's published firmware file and was most likely heard once (reported by its owner), and that a supply switched itself off is inferred.

## Save the state of the robot

To find out later what a teardown, an update or a fault has changed, you need a record of the robot from before. So save its state while it works, and compare afterward. The script
`tools/read-robot/read_robot.sh` in this repository reads the computer and the container over the network and moves nothing. Start it while the robot's programs run, because it asks them too.

Run it on your own computer, in this repository's folder (run on the examined robot):

```sh
sh tools/read-robot/read_robot.sh <user>@<address> <folder outside this repository>
```

You get one file per reading: versions, packages, services, storage, USB devices, serial ports, and every ROS 2 node, topic, service and parameter, with the rate of each topic.
The files hold private data, so clean them as [CONTRIBUTING](../CONTRIBUTING.md#adding-evidence) says before any of them goes into `evidence/`. What a
[reading](../evidence/2026-12-29-computer-and-container/README.md) looks like after that is in this repository.

The script does not read the servos, although their settings belong to the robot's state too. Do not try to read them all yourself with a quick command:

<!-- BEGIN GENERATED hazards id=servo-state-request-ends-driver form=short -->
- HAZARD: Asking through ROS for a servo's voltage or torque state ends the program that drives all 24 servos. ([full text](../api/servo-control.md#ask-a-servo-where-it-really-is))
<!-- END GENERATED -->

A procedure for reading them safely is not written yet; what is known is on [servo control](../api/servo-control.md#ask-a-servo-where-it-really-is).

How this is known: measured (run on 2026-12-29).

## Choose what starts at power-on

For longer work on the robot you may want it to come up without its programs, so that no joint moves. Turn off the service that starts them (not tried on the robot):

```sh
sudo systemctl disable start_app_node.service
```

From the next power-on the programs that drive the servos and read the sensors are not started. The container still starts, and so do the network and your login. The command does not stop what is
running now. After a restart, `docker top rospider` should show only the container's own `/bin/zsh`.

To undo it, type `sudo systemctl enable start_app_node.service`. The maker's other services are on [systemd services](systemd-services.md).

How this is known: inferred from the service's settings and the container's restart setting (both measured on 2026-12-29).

## Power the computer alone

A second way to work on the software without moving joints is to give the servos no power. The computer can run from a wall supply of its own, without the battery. What to look for in a supply, and what to unplug
first, and how the examined computer was fed, is on [supply of the computer](../hardware/computer-supply.md#run-the-computer-without-the-battery). Then look whether [the supply is strong enough](../hardware/computer-supply.md#when-the-supply-is-too-weak-for-the-computer), because the computer runs on without a word when it is not.

The robot's programs start in this state too. Whether the control board answers over its USB cable is not certain: on 2026-12-29 it did at first, and after a restart of the computer it
[sent nothing any more](../hardware/power.md#with-the-power-switch-off-the-control-board-can-send-nothing-at-all). Even if it answers, do not trust what the programs report: readings that depend on the control board's supply, such as the servos,
the motion sensor and the battery voltage, are not those of a robot on its battery. Depth camera and lidar [do work in this state](../hardware/computer-supply.md#run-the-computer-without-the-battery).

How this is known: measured on 2026-12-29, when the examined computer ran this way and the battery did not feed the servos; the silence [from that day on](../evidence/2026-12-29-control-board-on-usb-power/README.md).

## Back up

A saved state only tells you what was there; a backup is meant to bring it back. Make one before your first large change. What it must hold is on
[storage and boot](storage-and-boot.md#what-a-backup-must-hold), and what Docker's commands for a copy of the container do is on [the container](container.md#making-a-copy).

Both memories of the examined robot were copied whole over the network, while its computer ran. You need about 25 GB on a PC with Linux and about an hour:

| Memory | Size in bytes | Time | Compressed |
|---|---|---|---|
| memory card, `/dev/mmcblk1` | 62,534,975,488 | 42 minutes | 23.1 GB |
| built-in memory, `/dev/mmcblk0` | 15,758,000,128 | 11 minutes | 2.1 GB |

1. Lower the robot onto a support and switch it off. Then let the computer run [alone on a supply of its own](#power-the-computer-alone), so that no battery runs empty in the middle. An earlier try on the robot's battery was broken off before a third was read, because the battery ran low.
2. [Stop the robot's programs](#stop-the-robots-programs). They write to the card, and they slow the copy: with them it ran at about 16 MB a second, without them at about 25.
3. Read each memory in one pass. On the computer the copying command is this one, run as administrator. It only reads, and it gives way to every other program:

   ```sh
   ionice -c3 nice -n 19 dd if=/dev/mmcblk1 bs=4M status=none
   ```

   It writes the whole memory to its output. Started over `ssh` from the PC, that output went into `gzip -6` there and then into a file. Nothing but the data may come out on that way, so check the sizes in step 4. Check `if=` twice, and never use `of=` with a device.
   Then do the same with `/dev/mmcblk0`.
4. Check the sizes. `gzip -dc <file> | wc -c` on the PC must print the number of bytes in the table, or for your robot the one that `sudo blockdev --getsize64 /dev/mmcblk1` prints.
5. Check the content. Unpack the file, cut partition 1 out of it and run `e2fsck -fy` on that piece, never on your only copy. In the card's copy it starts at sector 28,672 and has 122,109,919 sectors of 512 bytes; in the built-in memory's it starts at 34 and has 29,360,128.
   A second run, `e2fsck -fn`, must find nothing.

The card's copy is never quite clean at first, because the system goes on running while it is read. On the examined robot the check cleared 16 files that had been open and corrected the counts of free space, and after that it found nothing. The built-in memory's copy was clean at once.

Three things are not in these copies. The two small start-up areas of the built-in memory, `/dev/mmcblk0boot0` and `/dev/mmcblk0boot1`, are devices of their own and were not read. The settings in the servos and the control board's firmware are not on the computer at all.

How this is known: [measured on 2026-12-28](../evidence/2026-12-28-storage-backup/README.md) on one robot, with the computer on a power bank. The sizes were checked with other commands than the two in step 4. That no copy was written back means that it is not proved yet that the robot starts from one.

Do not count on the maker's system image, a file with the whole content of a memory card, in place of a backup. It is not known whether the image you are sent is the state of your robot.

A backup holds everything on the robot, private data included. Keep it private, and never share it or add it to this repository.

## Restore a backup or the maker's image

If the memory card is damaged and you have no backup, the maker's system image is the way back. **Writing it erases the card,** and everything you changed with it.

How to get the image, where the maker's steps are and what the image leaves alone is on [storage and boot](storage-and-boot.md#the-makers-system-image). Ask for it before you need it, because it is sent only on request.

Steps for restoring a backup of your own are not written yet, because nobody has tried it. One thing is certain: a card for the copy must hold at least 62,534,975,488 bytes. Cards sold as 64 GB differ a little, so take a larger one. Write to a second card and keep the original,
because the computer [starts from any card that holds a fitting system](storage-and-boot.md#start-another-system-from-a-second-card).

## Update the software

Without a tested way back, an update is a risk. Do not upgrade the computer or the container as a whole without a backup, because many versions in the container fit each other only as they are
([Python packages](container.md#python-packages)). Do not copy the maker's public code over the robot's either; what would break is on
[the maker's workspace](ros2-workspace.md#the-robots-copy-is-not-the-public-copy).

If you need one newer package, look it up first. What an update of each package changes, as far as known, is on [operating system](operating-system.md#packages-worth-knowing) and
[software stack](software-stack.md#packages-in-the-container-worth-knowing).

## Limits and known problems

One problem belongs to the procedures of this page, and it can hit a program of your own: the stop script may end it together with the robot's programs.

<!-- BEGIN GENERATED problems page=software/operations.md -->
### The maker's stop script ends every program with "ros" in its command line

- **Affects:** any program that runs beside the robot's programs
- **What you see:** A program of your own that runs in the container beside the robot's programs is ended too when they are stopped. Programs on the computer itself are not touched, so `button_scan.service` goes on holding the control board's port.
- **Why:** The script lists the processes of the container and kills every one whose line holds the three letters anywhere, including a folder name.
- **What to do:** Keep those letters out of the path and arguments of anything that must survive the stop.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/.stop_ros.sh inside the container; robot:/home/ubuntu/wifi_manager/button_scan.py
<!-- END GENERATED -->

## Helper scripts

The stop script is one of 20 that run only when you, a desktop icon or another program calls them. Seven others are of use in daily work: `slam.sh` and `navigation.sh` for maps, and `tool.sh`, `actionset_editor.sh`, `servo_tool.sh`,
`lab_tool.sh` and `collect_picture.sh` for the maker's windows. What each does, where to type it and what it does to the running programs is on [scripts](scripts.md#scripts-you-run).

Four of them need care. `slam.sh` and `navigation.sh` end the robot's programs first and do not bring them back, so [start those again](#start-the-robots-programs-again) when you are done. Support the body and the
arm before you open `actionset_editor.sh`, which can move every joint or make it go limp, or `servo_tool.sh`, which can move a joint. Some of the rest are [better left alone](scripts.md#scripts-to-leave-alone).

How this is known: Hiwonder's code on the robot. Only the stop script was run.

**Next:** [configuration](configuration.md) to change what the programs start with, or [walking](../api/walking.md) to use the robot once its programs run.

## Open questions

The largest gap is the way back: a backup was made and checked, but no restore has been tried, so treat every change to the software as one you may not be able to undo. Most other gaps are procedures that nobody has run from
start to end.

<details>
<summary>Still to be entered on this page</summary>

- TODO(saved-files): **Save the state of the robot:** enter the command that reads the battery voltage the robot reports.
- TODO(saved-files): **Save the state of the robot:** enter a script that reads ID, position, offset, temperature and limits of all servos and saves them to a file, never asking for voltage or torque state; link to [servo control](../api/servo-control.md).
- TODO(robot-on): **Save the state of the robot:** run the whole set twice, with a restart of the robot between, and enter which values differ although nothing was changed. The offsets and the temperature limits of the 24 servos were [the same](../hardware/servos.md#position-units) in two readings two days apart.
- TODO(robot-on): **Stop the robot's programs:** say what the legs and the arm do at the moment the programs end, and in which position the robot must be put first.
- TODO(robot-on): **Start the robot's programs again:** say how the legs and the arm move during the start, and how much room the robot needs.
- TODO(saved-files): **Restart one program:** list the programs that can be restarted alone and the launch file of each, and the ones that take others down with them; link to [ROS 2 launch files](../api/ros2-launch-files.md).
- TODO(robot-on): **Choose what starts at power-on:** switch the robot off and on with the start turned off, check that no program that drives the servos runs, then turn it back on and check that everything starts; enter the output of both checks.
- TODO(robot-on): **Choose what starts at power-on:** enter and test a way to read ID, position, offset, temperature and limits of all servos while the robot's programs are kept from starting at power-on, sending no movement; say which single program must run for it, if any.
- TODO(saved-files): **Power the computer alone:** enter tested steps for powering the computer alone, with the rating of a supply that gives no alarm, and how to check that the servos have no power; link to [power](../hardware/power.md).
- TODO(saved-files): **Power the computer alone:** say how the robot's programs behave when the control board sends nothing; known so far: they start, and `/ros_robot_controller/battery` stays empty.
- TODO(robot-on): **Back up:** read the start-up areas `/dev/mmcblk0boot0` and `/dev/mmcblk0boot1` too, and enter the command with its check.
- TODO(saved-files): **Back up:** enter a shorter procedure that saves only what an owner changes: programs, settings, maps, stored motions and servo offsets.
- TODO(saved-files): **Restore a backup or the maker's image:** enter the procedure for writing a backup, and for writing the maker's image, to the memory device it belongs on, and what has to be set again afterward.
- TODO(saved-files): **Update the software:** enter the commands to update the computer's own system, the container's packages and the maker's workspace, each with what is known to break.
- TODO(saved-files): **Update the software:** say how the maker publishes updates. The version of the robot's software is the line `VERSION` of `.typerc`, with its date ([configuration](configuration.md#the-makers-switches)); which one is the latest is not known.
- TODO(saved-files): **Recover from a fault:** the login password is lost; link to [accounts and security](accounts-and-security.md).
- TODO(part-document): **Recover from a fault:** how the start-up code in the computer's built-in memory is written again, from NVIDIA's developer guide.
- TODO(robot-on): run every procedure on this page from start to end, and record the date and the result.
- TODO(robot-on): with the robot's body on a stand and the arm supported, stop the container and start it again, and record what the joints do and whether the robot's programs come back by themselves.
- TODO(ask-maker): whether the maker offers an update that keeps an owner's settings.
- TODO(robot-on): **See what is running:** read the processor share of the robot's programs while the robot walks and while an app mode runs; only the idle robot was read.
- TODO(robot-on): **Stop the robot's programs:** try `sudo systemctl stop start_app_node.service` with the body supported, and say whether the programs in the container end with it.
- TODO(robot-on): **Start the robot's programs again:** run the service command and the command with `-d`, and enter the time until the beep.
- TODO(robot-on): **Restart the camera program with larger shared memory:** try the permanent way of the page on delivery settings, and count the pictures for ten minutes.
- TODO(robot-on): **Shut down and switch off:** enter how to tell from the lights that the computer has stopped, and how long it takes.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions get_bus_servo_state and get_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_read_position and bus_servo_read_and_unpack (and the two functions called that do not exist)
  - src/driver/ros_robot_controller_msgs/msg/BusServoState.msg
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic)): sheet 1, serial download circuit and buttons
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): section 1.7.3
- [Pull request 3 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/3) ([details](../overview/references.md#maker-code-pull-request-3)): (open, not merged)
- [WonderEcho Pro command words](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#Command%20Word%20Broadcast%20Protocol%20English%20Template.xlsx) ([details](../overview/references.md#maker-wonderecho-pro-command-words))
- [Fast DDS shared memory](https://fast-dds.docs.eprosima.com/en/v2.6.8/fastdds/transport/shared_memory/shared_memory.html) ([details](../overview/references.md#eprosima-fast-dds-shared-memory-documentation))
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source)): rclpy/rclpy/executors.py, class SingleThreadedExecutor (an error in a service's program is raised again and ends the node)

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
