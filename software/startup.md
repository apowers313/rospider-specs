<!--
title: Start-up
description: "What happens between switching the robot on and all of its programs running -- how to tell that it is ready, the chain from the first service to the last program, each step in order, and which file starts what."
part: software
status: draft
order: 4
group: From power-on to the last program
-->
# Start-up

The start-up chain turns a robot that is switched off into one that stands in its start pose and obeys commands. Walking, the arm,
the sensors and the phone app all depend on it, because it starts the programs behind them. The chain begins in the
computer's own Linux system, which runs one script. The script restarts the container, a closed-off second Linux system, and there one command
starts all of the robot's programs.

Remember two things. The legs and the arm move by themselves during the start. And the script goes by the clock and tests
nothing, so neither a failure on the way nor the beep at the end tells you whether the robot is ready.

This page rests on the maker's scripts and launch files and on two starts of the examined robot. In the first the computer started from power-on, on a wall
supply of its own, and the servos had no power. In the second only the robot's programs were started, by hand and on the battery. The time from the
power switch was not measured, and no failure was provoked.

Read first: [the software stack](software-stack.md), if you do not know yet how the computer, the container and ROS 2 fit together. What
runs before the Linux kernel, and from which memory, is on [storage and boot](storage-and-boot.md).

<!-- BEGIN GENERATED hazards id=charger-while-on form=short -->
- HAZARD: Never switch the robot on while its charger is plugged in. ([full text](../hardware/power.md#charge))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=voice-device-moves-robot form=short -->
- HAZARD: If the maker's voice device is plugged in, every start of the robot also starts a program that walks on spoken words. ([full text](../api/using-display-and-controls.md#spoken-orders))
<!-- END GENERATED -->

In the drawing, follow the thick arrows: this one path leads to the start pose, and the beep hangs on a clock beside it. The
times count from the start of the Linux kernel, the core of the computer's system.

```mermaid
flowchart TB
  power[Power switch] --> board["Control board: its own firmware"]
  power ==> boot["Computer: start-up code, then the Linux kernel, 0 s"]
  boot ==> systemd["systemd, 4 s"]
  systemd --> net["Four network and button programs, 10 s"]
  systemd --> desk["Desktop, 16 s"]
  systemd --> first["Docker and the container, first time"]
  systemd ==> script["Script start_node.sh, 10 s"]
  script == "waits 5 s" ==> docker["Docker and the container again, 16 s"]
  docker == "waits 10 s" ==> launch["Launch file bringup.launch.py, 31 s"]
  launch == "loads for 27 s" ==> programs["The robot's programs, 58 s"]
  programs == "servo program ready" ==> pose["Start pose: legs and arm move"]
  programs --> web["Bridge for web clients, 80 s"]
  programs -- "waits 100 s, tests nothing" --> beep["Beep, not before 158 s"]
```

## How one start runs, from the switch to the beep

The power switch feeds two things at once. The [control board](control-board-firmware.md), which drives the servos, begins to run its own firmware and waits for nobody. The
computer runs NVIDIA's start-up code, which loads the Linux kernel. The kernel starts systemd, the part of Linux that starts and
watches background services.

systemd starts several services side by side. Docker is one of them, and it brings up the [container](container.md) `rospider`. In it lies ROS 2, the
[framework](../api/ros2-basics.md) through which the robot's programs exchange messages. The
service `start_app_node.service` is another. It runs the maker's script `start_node.sh`, which waits 5 seconds and restarts
Docker, and the container with it, although both have only just started. Why the maker does this is not known.

The container by itself starts only a shell, not the robot's programs. So the script waits another 10 seconds and then gives the command that
matters. It starts `bringup.launch.py`, a launch file: a list of ROS 2 programs to start together. Loading it took 27 seconds on the measured
start. Then 28 programs started within a second of each other.

These programs sort out their order themselves, by waiting for each other. The board driver (`/ros_robot_controller`) opens the link to the control
board. The servo program (`/controller_manager`) waits for the board driver, because it reaches the servos through it. The program `init_pose` waits for
the servo program and then moves the robot into its start pose. But `startup_check` waits for no other program: it counts 100 seconds, beeps and ends.

This has three consequences. A slow or failed step goes unnoticed, and the script takes its next step all the same. A robot program that ends stays
ended, because nothing starts it again. And the beep tells you only that 100 seconds have passed.

How this is known: measured, from the services, the script and the times of the programs on the robot on 2026-12-29; the waits of the programs from Hiwonder's code.
The 158 seconds in the drawing are the start of the programs plus the wait (inferred).

## How to tell that the robot is ready

Because no link of the chain reports a failure, you judge the start by two things together: the robot takes its start pose, and the list of running programs is complete.

1. **Before you switch on, put the robot in its starting posture** on a flat surface, with nothing in reach of the legs and the arm, because
   the joints will move. The picture of the correct posture, and what the lights show, are in
   [Hiwonder's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.3.2.2.
2. **Switch on and leave the robot alone.** During the start the program `imu_calib` sets the zero of the gyroscope, the part of the
   [motion sensor](../hardware/imu.md) that feels turning. If the robot is moved at that moment, its sense of turning is wrong until the next start.
3. **Watch it take its start pose.** When the programs were started by hand, the pose was done 43 seconds after the launch
   command. After a power-on it comes later, because the computer and the container have to start first.
4. **Wait for one short beep.** It comes about 100 seconds after the robot's programs were started, so after the pose. The manual names the
   beep and the pose in the opposite order; see [the beep at the start is only a timer](#the-beep-at-the-start-is-only-a-timer).
5. **Ask for the list of programs.** Type this on the computer ([how to log in](network.md#connect-to-the-robot)). It moves nothing:

   ```sh
   docker exec -u ubuntu -w /home/ubuntu rospider /bin/zsh -c 'source ~/.zshrc; ros2 node list'
   ```

   A robot that is ready lists `/ros_robot_controller` (the board driver), `/controller_manager` (the servo program), `/controller` (the walking
   program) and `/init_pose` (the start pose) among about forty names. A name in this list is a node, the form in which a program shows itself in ROS 2.

The list alone is not enough, because a name says only that the program runs. On the start with the servos without power all of these names were there,
and yet nothing moved.

A short list, on the other hand, does not prove that programs are missing. Once the command printed only 7 names, although all programs were running. It asks a helper process that collects the names. That helper had only just been started, so most
likely it did not know the others yet (inferred). Before you look for a fault, ask again in this form, which does without the helper and listens for 10 seconds:

```sh
docker exec -u ubuntu rospider /bin/zsh -c 'source ~/.zshrc; ros2 node list --no-daemon --spin-time 10 | sort -u'
```

On the examined robot it found all of them half a minute later. Because `sort -u` leaves out repeated names, this form gives 32 names and not about forty.

How this is known: the short and the full list were [measured on 2026-12-29](../evidence/2026-12-29-system-load-and-graphics/README.md), the second with `sort | uniq`, which does the same as `sort -u`; the movement and the beep from the manual, section 1.3.2.2, and from Hiwonder's code (`src/bringup/launch/bringup.launch.py` in
[Hiwonder's code](../overview/references.md#maker-code), and `src/bringup/bringup/startup_check.py` in the workspace on the robot). The list
of names was measured on 2026-12-29 (`evidence/2026-12-29-computer-and-container/ros-nodes.txt`), the time of the pose on 2026-12-28.

### If it is not ready

First give the start its time: on the measured start the robot's programs appeared only 58 seconds after the kernel. If names are still missing, or the robot has not
taken its pose, go through this table from the top and stop at the first check that fails. Type the commands on the computer; they change nothing.

| Link | Check | What you should see | If not |
|---|---|---|---|
| Control board | `ls -l /dev/rrc` | A link to `ttyACM0` | The board has no power, or its USB cable is loose |
| Container | `docker ps` | `rospider` with the status "Up" | The launch file cannot start |
| Start script | `systemctl status start_app_node.service` | "active (running)" | The script has ended, and it runs as long as the launch file does. The robot's programs do not start, and nothing tries again |
| Launch file | `docker top rospider` | `ros2 launch` among the programs | No ROS 2 program runs, and nothing tries again |

The first row is a case of its own, because the script does not test whether the board is there. By the code, programs can then run and wait for the board
driver without a message ([who waits for whom](../rebuild/ros-setup-processes.md#who-waits-for-whom-at-the-start)).

Even a board that is plugged in can be silent, and none of the four checks shows it. On two starts of the examined robot on 2026-12-29 the control board sent nothing. The first followed a failed trial of another kernel; before the second the computer's supply had been pulled out and put back.
Both times the main power switch was off, so the board had power from USB only. With that supply it had still answered earlier the same day.

About four minutes after the first of these starts `/dev/rrc` was there, the launch file, the board driver and `imu_calib` were running, and the topics for the battery and the motion sensor existed. Only the messages were missing. So a program of yours should wait for a message and not for a topic. To check by hand, ask for one battery message, which normally comes about once a second. Type
this on the computer (a short form of the command that was run); it moves nothing:

```sh
docker exec -u ubuntu rospider /bin/zsh -c 'source ~/.zshrc; timeout 15 ros2 topic echo --once /ros_robot_controller/battery'
```

If nothing is printed within the 15 seconds, the board does not answer or the board driver [no longer listens](../api/control-board-serial-protocol.md#reports-from-the-control-board-can-end-for-good-after-five-quiet-seconds). Check first that the main power switch is on; before you switch it on, put the robot on a stand, because its joints can then move.

On both starts a direct reading of the port, with the robot's programs stopped, gave no byte either, so the fault was not in the robot's programs (inferred). The program that read the port had not been tried on a board that answers. Why the board was silent was not found.

What to do about a failed check is on [recover from a fault](operations.md#recover-from-a-fault). How to check every other step is in the
[reference part](#reference) of this page.

How this is known: `/dev/rrc` and `docker ps` were read on 2026-12-29; the other two are ordinary commands of Ubuntu and Docker, and no run of them was recorded.
What you see after a failure is read from the scripts (not tried on the robot), except for the silent board: [measured on 2026-12-29](../evidence/2026-12-29-makers-system-after-restarts/README.md) on two starts, the robot's programs and topics only on the first, with the computer on a supply of its own and the main power switch off. That the board answered
earlier that day is from the [reading of the computer](../evidence/2026-12-29-computer-and-container/README.md).

## The steps in order

A start that seems stuck may only be slow, so this table shows how far one start had come after how many seconds. Steps with nearly the same time run side by side. On this
start the servos had no power, so nothing moved and the start pose has no time. The two steps before the kernel cannot be
timed from the kernel's records.

<!-- BEGIN GENERATED table file=data/software/startup-steps.yaml columns=step,what_runs,runs_on,time_after_kernel_start_s,known_by sort=step notes=no -->
| Step | What runs | Runs on | Seconds after the kernel started | Known by |
|---|---|---|---|---|
| 1 | The control board's firmware | control-board | does not apply | Hiwonder's firmware file |
| 2 | NVIDIA's start-up code: boot ROM, TegraBoot, CBoot and U-Boot, one after the other | computer | does not apply | part maker's document |
| 3 | The Linux kernel 4.9.337-tegra | computer | 0 | measured |
| 4 | systemd, which starts all services of the computer | computer | 4 | measured |
| 5 | The serial port of the control board appears as /dev/rrc | computer | 8 | measured |
| 6 | The maker's services wifi, button_scan, find_device and remote | computer | 10 | measured |
| 7 | The maker's start script start_node.sh | computer | 10 | measured |
| 8 | Docker, and with it the container, for the first time | computer | unknown (read it from the robot while it is switched on) | measured |
| 9 | The graphical desktop | computer | 16 | measured |
| 10 | Docker again, then the container | computer | 16 | measured |
| 11 | The launch file bringup.launch.py of the package bringup | container | 31 | measured |
| 12 | 28 programs, of which 26 keep running: control board driver, servos, walking, arm, motion sensor, camera, lidar, gamepad, the phone app's modes, the start pose, and others | container | 58 | measured |
| 13 | Zero setting of the gyroscope by the program imu_calib | container | unknown (read it from the robot while it is switched on) | measured |
| 14 | The hotspot's name and the robot's address appear on the display | container | unknown (read it from the robot while it is switched on) | Hiwonder's code |
| 15 | The start pose: the legs and the arm move | container | unknown (read it from the robot while it is switched on) | measured |
| 16 | The bridge for web clients, rosbridge_websocket, and rosapi | container | 80 | measured |
| 17 | One short beep, and the hotspot's name and the address on the display | container | unknown (read it from the robot while it is switched on) | Hiwonder's code |
<!-- END GENERATED -->

Most of the time before step 12 goes into waiting and loading: 15 seconds of fixed waits in the script, then 27 seconds until the launch file has
been read. A program of your own that needs the robot's programs should therefore wait for the topics and services it uses, not for a
number of seconds.

For the gyroscope and the start pose there are times only from the other start, when the launch file was started by hand on a computer that was already warm. There the programs were started within 8
seconds of the command, not 27. The zero of the gyroscope was set between 27 and 32 seconds, the board driver was ready after 29 and the servo program
after 40, and the start pose was done after 43. So keep your hands off the robot until it has taken its pose.

The stages before the kernel are on [storage and boot](storage-and-boot.md#what-starts-from-where). What the control board does from the moment it
has power is on [the control board's firmware](control-board-firmware.md#what-the-board-does-by-itself).

How this is known: the last column gives it for each step; the times in the table were read on 2026-12-29 and are right to about 1 second. The start by hand was measured on 2026-12-28.

## What starts what

The steps tell you when something starts. To change or remove one program you also need to know which file starts it. Each line here is started by the line it is indented under.

```text
systemd                                                on the computer
  service wifi.service                                 sets up the hotspot or joins a network
  service button_scan.service                          watches the two buttons of the expansion board
  service find_device.service                          lets the maker's phone app find the robot
  service remote.service                               lets the phone app choose the robot's network
  service gdm.service                                  the desktop
  service docker.service                               starts the container rospider by itself
  service start_app_node.service
    script /home/ubuntu/software/start_node.sh
      waits 5 s, restarts Docker (and so the container), waits 10 s
      launch file bringup bringup.launch.py            in the container, all that follows too
        startup_check                                  waits 100 s, beeps once, ends
        controller.launch.py
          imu_calib, imu_filter                        motion sensor
          joint_state_publisher, robot_state_publisher
          ros_robot_controller                         board driver, the link to the control board
          ekf_filter_node                              position filter
          oled_show                                    writes the hotspot name and the address to the display, ends
          servo_controller                             servo program, all servos
          search_kinematics_solutions                  arm
          move_controller                              walking program
        depth_camera.launch.py                         camera program, two fixed transforms
        lidar.launch.py                                lidar program, scan filter
        rosbridge_websocket_launch.xml                 bridge for web clients
        web_video_server                               camera page
        start_app.launch.py                            the phone app's programs
        joystick_control.launch.py                     gamepad
        init_pose.launch.py                            moves the robot into its start pose
```

The names under a launch file are those of the programs or their nodes. The order shown is not the order in which they become ready, because the launch file
starts its programs at almost the same time. The bridge for web clients comes 22 seconds after the others, through a launch of its own. Several programs then wait for another one:
`oled_show` and `init_pose`, for example, hold back until the servo program reports that it is ready. The full list is under
[who waits for whom](../rebuild/ros-setup-processes.md#who-waits-for-whom-at-the-start).

The programs are described on [ROS 2 nodes](../api/ros2-nodes.md), the arguments of the launch files on
[ROS 2 launch files](../api/ros2-launch-files.md), and the services on [systemd services](systemd-services.md).

How this is known: the services and the script measured on 2026-12-29 (unit files and script on the robot); the launch files from
[Hiwonder's code](../overview/references.md#maker-code), compared with the list of programs that were running. `startup_check` and `oled_show` had ended by then.

## What depends on the kit and the settings

Not every robot goes through the whole tree in the same way. Three branches of it depend on a setting or on what is plugged in, and this table says on which. The lidar has a switch
too, but the chain does not look at it.

| Branch | Decided by |
|---|---|
| Which camera program starts | The switch `DEPTH_CAMERA_TYPE` |
| Voice control | Whether a voice device is connected when `startup_check` starts (the device `/dev/ring_mic` exists), then the switch `MIC_TYPE` |
| Hotspot or your network | `WIFI_MODE` in the settings of the Wi-Fi program |
| The lidar's program | Nothing: the LD19 driver always starts, whatever `LIDAR_TYPE` says |

The row to watch is voice control, because plugging in a device is enough to start a program that can make the robot walk. The switches are on
[configuration](configuration.md#the-makers-switches).

How this is known: Hiwonder's code on the robot.

## Changing what starts

Beyond these switches you can keep the robot's programs from starting at power-on, all of them together. How to do that, and how to bring them back, is on [operations](operations.md#choose-what-starts-at-power-on).
Where to add a program of your own to the chain is not described yet.

Whatever you change, do not count on a second try. The service that starts the robot's programs has systemd's setting `Restart=no`. So when
they end, or are stopped, they stay stopped until you [start them again](operations.md#start-the-robots-programs-again) or switch the robot off and on.

A single program that ends by itself is not started again either, because the launch files ask for no restart. The others go on
without it, so the robot can look healthy and lack one function.

Left alone, the programs last. On the examined robot all 26 that keep running were still there almost 20 hours after the start, and the list of nodes had the same names as 3 hours after it. The robot did not move in that
time and its servos had no power. So if a program is missing on an idle robot, look for a cause and do not put it down to the long run.

How this is known: the 20 hours were [measured on 2026-12-29](../evidence/2026-12-29-system-load-and-graphics/README.md) after one start; in the container were 29 processes, which are the 26 programs, two launch programs and the container's shell (the sharing out is inferred). Measured too is the unit file `/etc/systemd/system/start_app_node.service` on the robot; for single programs Hiwonder's code,
`src/bringup/launch/bringup.launch.py` and the launch files it includes.

## Other ways in which programs start

A program that you find running need not come from the chain. There are four other ways in which one can start.

- **With a desktop session.** When a session of the desktop is opened, it starts one script of the maker, `.display.sh`, and programs of its own, the sound server among them.
- **From a desktop icon.** SLAM, Navigation, Tool and ROSpider (the motion editor). SLAM and Navigation first end the robot's programs,
  which do not come back when their window is closed; see [mapping and navigation](scripts.md#mapping-and-navigation).
- **On a timer.** Only Ubuntu's own: package lists and updates, cleaning of temporary files, trimming of the storage. The maker has none.
- **By hand.** The mapping, navigation, camera, voice and language model programs do not start at power-on; see
  [the maker's applications](../api/maker-applications.md).

How this is known: measured on 2026-12-29 (the files on the robot, and the timers in
`evidence/2026-12-29-computer-and-container/service-timers.txt`).

## Limits and known problems

The one that misleads most is the beep, because it sounds like a report and is only a clock.

<!-- BEGIN GENERATED problems page=software/startup.md -->
### The beep at the start is only a timer

- **Affects:** start of the robot
- **What you see:** The manual says that the beep and then the start pose end the start, and that a missing beep points to a fault of the motion sensor, buzzer or buttons. On the examined robot the start pose comes well before the beep.
- **Why:** The program `startup_check` waits 100 seconds (50 in the public code), then beeps and writes to the display. It tests nothing.
- **What to do:** Judge the start by the topics and services that are there, not by the beep.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/bringup/bringup/startup_check.py, function main; [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.3.2.2; pending: reading of 2026-12-28, maker-programs-restarted.log, the start pose

### The clock is wrong for a while after the start

- **Affects:** time stamps of files and messages
- **What you see:** On 2026-12-29 the clock jumped ahead by about two and a half hours after the start, when the network was up.
- **Why:** The computer takes up the time it last knew until it can ask a time server. (inferred)
- **What to do:** Wait for the network before you start a recording, and measure durations with a clock that does not jump (`time.monotonic()` in Python).
- **Known by:** inferred
- **Evidence:** [evidence/2026-12-29-computer-and-container/service-timers.txt](../evidence/2026-12-29-computer-and-container/service-timers.txt) motd-news.timer and systemd-tmpfiles-clean.timer
<!-- END GENERATED -->

## Reference

These tables hold every recorded detail of the steps, for looking up.

<details>
<summary>All 17 steps: how to check each one, what you see if it fails, where its messages are</summary>

<!-- BEGIN GENERATED table file=data/software/startup-steps.yaml columns=step,what_runs,how_to_tell,if_it_fails,log,known_by sort=step notes=no -->
| Step | What runs | How to tell it worked | If it fails | Log | Known by |
|---|---|---|---|---|---|
| 1 | The control board's firmware | By the firmware file, the display shows `---.---.---.---` in two lines and, one to two seconds later, a third line such as `BAT:11031mv`, the battery voltage in millivolts, until the computer sends its own text. | not recorded | not recorded | Hiwonder's firmware file |
| 2 | NVIDIA's start-up code: boot ROM, TegraBoot, CBoot and U-Boot, one after the other | unknown (read it from the robot while it is switched on) | The computer does not start at all. | not recorded | part maker's document |
| 3 | The Linux kernel 4.9.337-tegra | uname -r prints 4.9.337-tegra | Without the memory card the start stops with an error message after about 10 s, and nothing tries again. (inferred) | dmesg | measured |
| 4 | systemd, which starts all services of the computer | systemd-analyze prints the time the start took: 39.2 s on 2026-12-29 | not recorded | journalctl -b | measured |
| 5 | The serial port of the control board appears as /dev/rrc | ls -l /dev/rrc shows a link to ttyACM0 | /dev/rrc is missing: the board has no power or its USB cable is loose. | not recorded | measured |
| 6 | The maker's services wifi, button_scan, find_device and remote | the blue network light flashes, then follows the state of the network | If your network cannot be joined, the hotspot opens. The other three services are started again by systemd after 5 s. | /home/ubuntu/wifi_manager/wifi.log for the network; the others throw their messages away | measured |
| 7 | The maker's start script start_node.sh | systemctl status start_app_node.service shows active (running) | The robot's programs do not start; nothing tries again. | none, its messages are thrown away | measured |
| 8 | Docker, and with it the container, for the first time | not recorded | not recorded | journalctl -u docker.service | measured |
| 9 | The graphical desktop | systemctl status gdm.service shows active (running) | No desktop; the robot's programs start all the same (inferred, not tried). | journalctl -u gdm.service | measured |
| 10 | Docker again, then the container | docker ps shows rospider with the status Up | docker ps does not list rospider, and the next step fails. | journalctl -u docker.service | measured |
| 11 | The launch file bringup.launch.py of the package bringup | docker top rospider lists ros2 launch | No ROS 2 program runs; nothing tries again. | a new folder for each start under /home/ubuntu/.ros/log in the container | measured |
| 12 | 28 programs, of which 26 keep running: control board driver, servos, walking, arm, motion sensor, camera, lidar, gamepad, the phone app's modes, the start pose, and others | ros2 node list shows about forty names | A program that ends is not started again; the others go on. (Hiwonder's code) | the same folder as the step before | measured |
| 13 | Zero setting of the gyroscope by the program imu_calib | the log says that the gyro calibration is complete | unknown (read it from the robot while it is switched on) | not recorded | measured |
| 14 | The hotspot's name and the robot's address appear on the display | the display shows a line that begins with SSID: and one that begins with IP: | The display keeps its first lines until the beep, when startup_check writes the same text. | the folder of the launch file; it says only that oled_show has finished | Hiwonder's code |
| 15 | The start pose: the legs and the arm move | the robot takes its stance; the log says start for init_pose | unknown (read it from the robot while it is switched on) | not recorded | measured |
| 16 | The bridge for web clients, rosbridge_websocket, and rosapi | ros2 node list shows /rosbridge_websocket | Web clients cannot connect to ROS. (inferred) | its own folder under /home/ubuntu/.ros/log in the container | measured |
| 17 | One short beep, and the hotspot's name and the address on the display | you hear it | No beep; the other programs do not depend on it. | not recorded | Hiwonder's code |
<!-- END GENERATED -->

</details>

<details>
<summary>All 17 steps: what starts each one, the command, what it waits for, and notes</summary>

<!-- BEGIN GENERATED table file=data/software/startup-steps.yaml columns=step,started_by,command,waits_for,origin,known_by sort=step -->
| Step | Started by | Command | Waits for | Origin | Known by |
|---|---|---|---|---|---|
| 1 | the power switch (Hiwonder's schematic) | not recorded | not recorded | custom (Hiwonder) | Hiwonder's firmware file |
| 2 | the power switch | not recorded | not recorded | off the shelf | part maker's document |
| 3 | U-Boot | the file /boot/Image of the built-in memory (inferred) | the memory card, found after 2.3 s; its system partition is mounted after 3.1 s | off the shelf | measured |
| 4 | the kernel | not recorded | not recorded | off the shelf | measured |
| 5 | the kernel, when it finds the board on USB | not recorded | not recorded | custom (Hiwonder) | measured |
| 6 | systemd | the four scripts in /home/ubuntu/wifi_manager | NetworkManager.service | custom (Hiwonder) | measured |
| 7 | start_app_node.service | /bin/bash /home/ubuntu/software/start_node.sh | NetworkManager.service; then waits 5 s by itself | custom (Hiwonder) | measured |
| 8 | systemd (docker.service); Docker starts the container because of its restart setting | not recorded | containerd, which started after 11 s | off the shelf | measured |
| 9 | systemd (gdm.service) | not recorded | not recorded | off the shelf | measured |
| 10 | start_node.sh, 5 s after its own start | systemctl restart docker | nothing; the script waits another 10 s after it | off the shelf | measured |
| 11 | start_node.sh, through docker exec | ros2 launch bringup bringup.launch.py, in a shell that has read ~/.zshrc | the fixed 10 s of start_node.sh | custom (Hiwonder) | measured |
| 12 | bringup.launch.py and the launch files it includes | not recorded | the launch program itself, which needed 27 s to load on this start | custom (Hiwonder) | measured |
| 13 | bringup.launch.py | not recorded | the first readings of the motion sensor | unknown | measured |
| 14 | the program oled_show | /home/ubuntu/ros2_ws/src/driver/controller/controller/oled_show.py | the servo program, until it reports that it is ready | custom (Hiwonder) | Hiwonder's code |
| 15 | the program init_pose | plays the stored motion init; see stored motions | the servo program, until it reports that it is ready | custom (Hiwonder) | measured |
| 16 | a second ros2 launch, started by bringup.launch.py | ros2 launch rosbridge_server rosbridge_websocket_launch.xml | not recorded | off the shelf | measured |
| 17 | the program startup_check, which started with the others | not recorded | a fixed 100 s; it checks nothing | custom (Hiwonder) | Hiwonder's code |

- **1:** It runs side by side with the start of the computer and does not wait for it.
- **2:** NVIDIA's description of the module; of these programs only U-Boot was read on the robot. By its built-in settings U-Boot waits 2 s before it looks for a kernel. All this comes before the kernel, so the time is not in the kernel's records.
- **4:** The services below start side by side as soon as what they wait for is there. The whole start of the computer's own system was over after 39 s, before the robot's programs were running.
- **5:** The control board's own firmware runs from the moment the board has power, before this port is there.
- **6:** With an existing network chosen, the first login over SSH succeeded 22 to 33 s after the kernel started, in eleven starts on 2026-12-29. These are upper limits, because a login was tried only every few seconds. The computer was on a supply of its own; the robot's own hotspot was not timed.
- **7:** It runs side by side with the four services above.
- **8:** Only for a few seconds: the next step but one starts it again.
- **9:** PulseAudio, which plays the container's sound, runs only while a session of the desktop is open.
- **10:** The container's own first program ran at 20 s. It is only a shell; the robot's programs are not started by the container itself.
- **12:** They start within 1 s of each other and get ready at different times. On 2026-12-28, when the launch file was started by hand on a computer that was already warm, the programs were started within 8 s; the control board driver was ready 29 s and the servo program 40 s after the launch. On 2026-12-29 all 26 were still running 19 hours and 53 minutes after the start of the computer; the robot had not moved and its servos had no power. Some are not the maker's own work.
- **13:** On 2026-12-28 it ran from 27 s to 32 s after the launch. The robot must stand still while it runs, or its sense of turning is wrong until the next start. The program is a ROS 2 rewrite of a public ROS 1 package; who rewrote it is not known.
- **14:** On 2026-12-28 the program had ended between 40 s and 43 s after the launch file was started by hand, just before the start pose. The display itself was not looked at.
- **15:** On 2026-12-28 it was done 43 s after the launch file was started by hand. On 2026-12-29 the battery did not feed the servos, so nothing moved.
- **16:** They are the last programs to start.
- **17:** If a voice module is connected (/dev/ring_mic exists), startup_check also starts the voice control when it starts itself, not after the wait. Another source says: Hiwonder's manual says that the start is over with the beep and then the start pose; on 2026-12-28 the start pose came 43 s after the launch, before the beep. Hiwonder's public code waits 50 s instead of 100 s.
<!-- END GENERATED -->

</details>

The nine scripts that take part in a start or run beside it, such as `start_node.sh`, are on [scripts](scripts.md#scripts-that-run-by-themselves), with the exact behavior of each. To write the
units and scripts of the start again, read [the start-up chain](../rebuild/start-up-chain.md).

**Next:** [systemd services](systemd-services.md) for the services that begin this chain and those that run beside it, or [operations](operations.md) to stop and start the robot's programs.

## Open questions

The gaps are mostly times: nobody has yet measured a whole start from the power switch on the battery. Until then, go by the start pose and the list of programs, not by a clock.
What a failed start looks like is not known from a trial either.

<details>
<summary>Values in the records that are still unknown</summary>

<!-- BEGIN GENERATED unknowns files=data/software/startup-steps.yaml -->
**Read it from the robot while it is switched on** (25)

- `data/software/startup-steps.yaml` control-board-firmware, time after power on s: how soon the display shows its first lines
- `data/software/startup-steps.yaml` start-up-code, kernel, systemd, control-board-port, wifi-services, start-node, docker-first, desktop, docker-again, launch-file, ros-programs, gyro-zero, display-text, start-pose, web-bridge, ready-beep, time after power on s: measure from the power switch, on the battery
- `data/software/startup-steps.yaml` start-up-code, how to tell: what a person sees before the kernel starts
- `data/software/startup-steps.yaml` docker-first, time after kernel start s: the first Docker process had been replaced when the reading was taken; journalctl -u docker.service has the time
- `data/software/startup-steps.yaml` gyro-zero, display-text, time after kernel start s: the time after a power-on
- `data/software/startup-steps.yaml` gyro-zero, if it fails: what the program does when the control board sends no readings
- `data/software/startup-steps.yaml` start-pose, time after kernel start s: on the battery, from the power switch
- `data/software/startup-steps.yaml` start-pose, if it fails
- `data/software/startup-steps.yaml` ready-beep, time after kernel start s: by the code about 100 s after the program itself has started, so not before 158 s on the start of 2026-12-29
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The steps in order:** measure the time of each step after the power switch, over three starts, and record the conditions.
- TODO(robot-on): **How to tell that the robot is ready:** enter what a person sees and hears during a normal start (lights, sounds, movement of the legs and the arm), with the time of each and the step in which a joint first moves.
- TODO(saved-files): **Changing what starts:** say where to add a program of your own so that it starts with the robot, and which of the maker's files an update would overwrite.
- TODO(robot-on): **Changing what starts:** list the running programs several times while the robot is in use on its battery, and explain any that appear or end. On an idle robot without power for the servos none did between 3 and 20 hours after the start.
- TODO(robot-on): record what happens when the control board, the lidar or the camera is not connected at power-on. A control board that was connected but silent is described on this page; one whose cable is out was not tried.
- TODO(robot-on): **How to tell that the robot is ready:** measure the time from the power switch to the start pose, to the beep and to the full list of programs, on the battery.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/driver/controller/controller/oled_show.py
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 2, power input
  - sheet 2, switch S1 between the battery and the board's supply
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - section 1.3.2.2
  - section 1.3.1
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))
  - address 0x08019A98, the first text of the two lines
  - address 0x080198AB, the text of the voltage line
- [WonderEcho Pro command words](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#Command%20Word%20Broadcast%20Protocol%20English%20Template.xlsx) ([details](../overview/references.md#maker-wonderecho-pro-command-words))
- [Jetson Linux developer guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/index.html) ([details](../overview/references.md#nvidia-jetson-linux-developer-guide))
  - topic "Jetson Nano Boot Flow"
  - topic "Partition Configuration", Jetson Nano Production Module (P3448-0002)
- [imu_calib (ROS 1 original)](https://github.com/dpkoch/imu_calib/tree/master) ([details](../overview/references.md#dpkoch-imu-calib-source)): the names of files and settings

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
