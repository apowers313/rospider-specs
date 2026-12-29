<!--
title: Start-up chain
description: "Every unit and script between the kernel and a robot that stands ready -- exact settings, waits, order, failures and stop, written so that you can make them again, with tests for a copy."
part: rebuild
status: draft
order: 32
group: The computer and its software base
-->
# Start-up chain

The start-up chain turns a computer that has just loaded Linux into a robot in its start pose, without anybody logging in. Walking, the arm and the sensors all depend on it, because it starts the robot's programs. You make very little: one background service with its short script, one small ROS 2 package, and two helpers for the memory card and the screen. They have to work with stock Ubuntu and Docker below them, and with the [container](../software/container.md) and the [launch files](launch-tree.md) above. Remember that fixed waits hold the chain together, not tests. It never finds out whether a step has worked.

This page rests on the service files and scripts read on the examined robot, and on one start whose times were read on 2026-12-29. No failure was provoked, so what follows a failure is read from the code. Two things stay open: the text of the screen script was not read, and the exchange of the [network programs](#the-network-and-button-units) with the maker's phone app is outside what the spec describes. Read first: [start-up](../software/startup.md), the same chain as its user sees it, with the time of each step.

Two hazards belong to every start of the chain, also to the start of your copy:

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=voice-device-moves-robot form=short -->
- HAZARD: If the maker's voice device is plugged in, every start of the robot also starts a program that walks on spoken words. ([full text](../api/using-display-and-controls.md#spoken-orders))
<!-- END GENERATED -->

The drawing shows one path with thick arrows from Linux to the start pose. Everything else hangs beside it, and nothing on the path waits for a side branch.

```mermaid
flowchart TB
  subgraph computer ["Computer: Ubuntu 18.04"]
    S["Linux kernel,<br/>then systemd"] ==> A["start_app_node.service<br/>runs start_node.sh"]
    S --> D1["docker.service<br/>starts the container"]
    S --> W["four network and<br/>button units"]
    S --> G["graphical desktop<br/>(gdm)"]
    A == "waits 5 s" ==> D2["Docker and the container<br/>start again"]
  end
  subgraph container ["Container rospider: ROS 2"]
    L["bringup.launch.py"] ==> R["the robot's programs"]
    L --> C["startup_check:<br/>beeps after 100 s"]
    R ==> I["init_pose:<br/>start pose"]
    R --> O["oled_show:<br/>display text"]
  end
  D2 == "waits 10 s" ==> L
```

## How the chain works

Follow one start. The Linux kernel starts systemd, the part of Linux that starts and watches background services. systemd calls everything it manages a *unit*, and reads what to do from a short text, the unit file. One of these units is `start_app_node.service`. As soon as NetworkManager has been started, systemd starts this unit, and the unit runs the script `start_node.sh` on the computer.

Docker starts at about the same time and brings up the container `rospider`, a closed-off second Linux system that holds ROS 2 and the robot's programs. The script waits 5 seconds and then restarts Docker all the same, and the container with it. Why the maker does this is not known.

Ten seconds later the script gives the command that matters. Through `docker exec`, which starts something inside a container, it opens a shell that reads the set-up files and then runs `bringup.launch.py`. This is a *launch file*, a list of ROS 2 programs to start together. The script stays at this command for as long as the launch runs, so systemd shows the unit as active for as long as the robot's programs live.

The launch file starts all programs at once, and they sort out their order themselves. The servo program (`/controller_manager`) offers a ROS service, a request that other programs can make, when it is ready. `oled_show`, which writes the display text, and `init_pose`, which takes the start pose, wait for that service. `startup_check` waits for nothing but the clock, and beeps after 100 seconds.

Beside this path systemd starts four units for the network and the buttons, and the graphical desktop (gdm). When a session of the desktop is open, PulseAudio, which plays the container's sound, runs in it. Opening the session also runs the script `.display.sh`.

This has three consequences:

- A slow or failed step is not noticed, and the next one runs anyway.
- A robot program that ends stays ended, because neither the unit nor the launch file asks for a restart.
- Restarting the unit always restarts Docker, so it ends every shell and every program in the container.

How this is known: the unit file and the scripts read on the robot; the order of the processes measured on 2026-12-29.

## What you need

The files on this page need these things to be there first. The first four rows are stock software for the computer; the others belong to the container and are made on the pages linked.

| Part | Version on the examined robot | Where it comes from |
|---|---|---|
| Ubuntu for the Jetson Nano, with systemd | 18.04 | [computer's system](computer-system-image.md) |
| Docker (package `docker.io`) | 20.10.21 | Ubuntu's archive |
| `xhost` and `xrandr` (package `x11-xserver-utils`), for the screen | 7.7+7build1 | Ubuntu's archive |
| `gdisk`, `parted`, `fdisk`, `resize2fs`, for the memory card | 1.0.3, 3.2, 2.31.1, stock | Ubuntu's archive |
| The container `rospider`, with the robot's programs | -- | [fill the container](commissioning-container.md) |
| zsh, the shell in the container | 5.8.1 | [container](../software/container.md) |
| Shell set-up files in the container | -- | [ROS 2 set-up](ros-setup.md#the-four-shell-files) |

The last row matters most, because with a mistake in the set-up files no robot program starts.

Files alone are not enough: the chain also needs a few rights and one free port, which are set on other pages. Check these five before you enable anything. The table says what fails if one is missing:

| What must be set | Without it | Where |
|---|---|---|
| The account `ubuntu` has the number 1000, and the account that you give the start unit may use Docker (group `docker`) | the shared folders do not fit, or the start script cannot run `docker exec` | [computer's system](computer-system-image.md) |
| The start unit may restart Docker | the restart fails | [below](#the-right-to-restart-docker) |
| `nvgetty.service` is disabled | it takes the lidar's port | [services of the computer](computer-system-services-and-files.md) |
| The device rules are in place | the board driver does not find `/dev/rrc` | [helper scripts](helper-scripts.md#device-rules) |
| Owner and mode of each file are right | a script without the right to be run does not start | [helper scripts](helper-scripts.md#what-you-need) |

## The unit that starts the robot's programs

The chain begins with a unit that does one thing: it runs the start script once at every power-on. Put its file at `/etc/systemd/system/start_app_node.service`, owned by root and with mode 644, as Ubuntu's own unit files are. These are the settings that decide how the start runs:

| Section | Setting | Value | What follows |
|---|---|---|---|
| Unit | Description | `start node` | shown by `systemctl status` |
| Unit | After | `NetworkManager.service time-sync.target` | an order only: it does not wait for a network link or a correct clock, and it does not require either unit |
| Service | Type | `simple` | the unit counts as started as soon as the script runs |
| Service | Restart | `no` | an ended launch stays ended |
| Service | RestartSec | `30` | without effect while Restart is `no` |
| Service | KillMode | `mixed` | at a stop only the script gets the polite signal (SIGTERM); what is left of the unit is then killed |
| Service | ExecStart | `/bin/bash /home/ubuntu/software/start_node.sh` | runs the [start script](#the-start-script) |
| Service | StandardOutput, StandardError | `null`, `null` | nothing of the start reaches the journal, systemd's record of messages |
| Install | WantedBy | `multi-user.target` | the desktop is not needed for the start |

The unit names no dependency on `docker.service`, although the script needs Docker. Under which account a copy runs the unit is your choice. The account must be able to use Docker and to read the files under `/home/ubuntu`; see [the right to restart Docker](#the-right-to-restart-docker).

[Enable the unit](../software/systemd-services.md#commands-to-inspect-and-control-a-service) last, when everything it starts has been tested. From the next power-on it moves the legs and the arm; [first start on the stand](commissioning.md#10-first-start-on-the-stand) says when a new robot is ready for that.

### The right to restart Docker

In a copy that runs the unit as an ordinary account, two things need a right: using Docker, and restarting `docker.service`. The first comes with the group `docker`. The simplest way to the second one is to let systemd do it. Move steps 2 and 3 of the [script](#the-start-script) into the unit, as two lines `ExecStartPre=/bin/sleep 5` and `ExecStartPre=+/bin/systemctl restart docker` (not tried on the robot). The `+` makes systemd run that one command as root, whatever account you gave the unit; systemd 237 of Ubuntu 18.04 knows it. If the right is missing, the restart fails without a word, and the launch runs in the container that was started first.

The two lines run before the script, so in such a copy Docker is older than the script and not younger. The time from the start of the unit to the launch stays the same. The [test of the times](#the-whole-chain) gives the values for both forms.

### The unit in the public code

Do not take the unit of the same name from Hiwonder's public code (`src/bringup/scripts/`), because it is made for a robot without a container: it runs the launch file on the computer itself, and starts it again whenever it ends. Write yours from the table above. What the public file holds is on [the page of the spare files](helper-scripts-spare-files.md#the-starters-for-a-robot-without-a-container).

How this is known: `/etc/systemd/system/start_app_node.service` read on the robot; the public unit from [Hiwonder's code](../overview/references.md#maker-code).

## The start script

The unit's only job is to run this script, and the script makes the order of the whole chain with two waits. `/home/ubuntu/software/start_node.sh` is run by bash, has mode 775 and belongs to `ubuntu`. It has no variables, no tests and no messages of its own. Its steps:

1. Let the container's programs draw on the desktop's screen, with `xhost`. In a copy the rule `xhost +si:localuser:ubuntu` does this, because those programs run under the account number 1000, which is `ubuntu` (not tried on the robot).
2. Wait 5 s.
3. Restart Docker: `systemctl restart docker`; how a copy gets the right to do so is [above](#the-right-to-restart-docker). The command returns when Docker is up again; Docker then starts the container by itself.
4. Wait 10 s.
5. Run in the container, as `ubuntu`, in the folder `/home/ubuntu`, without a terminal and without open input, the command below. It was seen running on the examined robot. It moves the legs and the arm.

   ```sh
   docker exec -u ubuntu -w /home/ubuntu rospider /bin/zsh -c 'source ~/.zshrc; ros2 launch bringup bringup.launch.py'
   ```

   Keep the `;` between the two commands and do not write `&&`. With `;` the launch is tried even if the reading of `~/.zshrc` ends with an error, for example because a comfort package is missing.

6. End when that command ends, with its result.

### Step 1 does little

Step 1 most likely fails at every power-on, and nothing depends on it. The unit gives the script no `DISPLAY`, the variable that names a screen, so `xhost` does not know which screen is meant (inferred). Programs of the container do not need the step to reach the screen of an open desktop session. The container has `DISPLAY=:0` and the socket folder `/tmp/.X11-unix`, and a script of Ubuntu that runs when a session opens already permits programs of the same account number (inferred). The step has an effect only when a person runs the script in a terminal of the desktop.

### What happens when a step fails

The script goes on in every case. The third row is the one to design against, because it leaves a robot without programs and without a message.

| Failure | What follows |
|---|---|
| `xhost` cannot reach the screen | nothing; see above |
| Docker does not restart | step 5 fails, or runs in the container that was started first; the message is thrown away |
| The container is not up 10 s after the restart | step 5 fails at once, the unit ends as `failed`, no robot program runs, and nothing tries again |
| A robot program ends | the launch goes on with the others |
| The launch itself ends | the script ends with its result, and the unit with it: `inactive` after the result 0, `failed` after any other (inferred) |
| The [stop script](helper-scripts.md#the-stop-script) kills the launch | the same with the result 137 (128 and signal 9), so the unit shows `failed` although nothing is wrong (inferred) |

### What a stop of the unit ends

Stopping the unit is not a way to stop the robot's programs. `systemctl stop` ends the script and the `docker exec` command on the computer. But Docker does not pass that end on to a program started with `docker exec`, so the robot's programs should go on running in the container (inferred, not tried on the robot).

A restart of the unit does end them, because it restarts Docker; then it starts them again. To stop only the robot's programs, use the [stop script](helper-scripts.md#the-stop-script).

How this is known: the script read on the robot, and its last command seen running on 2026-12-29. What `xhost` meets at power-on is inferred from the unit and from Ubuntu's package `x11-common`; the failures are read from the script.

## The container's own start

Between the two waits of the script the container has to come up without help, and it does so twice at every power-on. This needs five settings when the container is made. All others are on [the container](../software/container.md#set-up).

| Setting | Value | Why the chain needs it |
|---|---|---|
| Restart | `always` | Docker starts it at power-on and after its own restart |
| Command | `/bin/zsh`, as root, in `/` | a process that stays; no robot program is started here |
| Terminal and input | both on (`-t` and `-i`) | without them the shell would end at once and Docker would start it again without end |
| Name | `rospider` | every script calls it by this name |
| Host name | `ubuntu` | ROS's log folders carry it |

The container has no start script (entry point) in its settings. The file `/ros_entrypoint.sh` in it is left from the official image and is not called.

### The command that makes the container

You make the container once, on a computer that has none of that name, and Docker keeps the settings. First make the two folders `/home/ubuntu/software` and `/home/ubuntu/docker/tmp`, which the container will share. The maker's own command is not known. The following one leads to the same settings; it was put together from Docker's record of the container (not tried on the robot).

```sh
docker run -d -i -t --name rospider --hostname ubuntu --restart always \
  --network host --privileged --device /dev/snd --device-cgroup-rule 'a *:* rmw' \
  -e DISPLAY=:0 -e XAUTHORITY= -e LIBGL_ALWAYS_SOFTWARE=1 \
  -e PULSE_SERVER=unix:/run/user/1000/pulse/native \
  -v /dev:/dev -v /tmp/.X11-unix:/tmp/.X11-unix \
  -v /run/user/1000/pulse:/run/user/1000/pulse \
  -v /home/ubuntu/software:/home/ubuntu/software \
  -v /home/ubuntu/docker/tmp:/home/ubuntu/share/tmp \
  YOUR_IMAGE /bin/zsh
```

`YOUR_IMAGE` is the image that you built ([fill the container](commissioning-container.md)). The maker's has the name `ros:humble`, but the official image of that name will not do: it lacks zsh, the account `ubuntu` with number 1000 and the workspaces, the folders with the robot's packages. The original also has one unnamed, empty volume that nothing uses; leave it out.

On a robot that already has a container `rospider`, Docker refuses the command. Do not remove the old container to make room, because [the robot's programs are only in it](../software/container.md#what-survives).

### Sound needs an open desktop session

One of the shared folders, `/run/user/1000/pulse`, belongs to the desktop session, and the container's programs have sound only through it. If they have none although a session is open, [start the robot's programs again](../software/operations.md#start-the-robots-programs-again), which also starts the container again and moves the joints (not tried on the robot). The robot's motion does not depend on the sound.

A copy that is to play sound or show windows therefore needs an open desktop session of `ubuntu`. How it comes to one is your choice and not part of this chain.

How this is known: Docker's record of the container, read on 2026-12-29.

## Shell environment at the start

Once the container is up, the command of the start script first reads `~/.zshrc`, and the robot's programs get exactly the environment that this file builds. It must work in a shell without a terminal. Four things in it decide the start:

- `need_compile`, here `False`, and `DEPTH_CAMERA_TYPE`, here `aurora`. The launch files read both, and the launch stops with an error if one is missing.
- The search paths of the four workspaces. Without them ROS 2 finds neither its own packages nor the robot's.
- `ROS_DOMAIN_ID`, here `14`. ROS 2 programs with another number do not see the robot's.

What to write into each set-up file, step by step, is on [ROS 2 set-up](ros-setup.md#the-four-shell-files). To check a copy, open a shell in the same way and compare its variables with this list:

<details>
<summary>The variables of the start and their values, about 40 names</summary>

| Variable | Value |
|---|---|
| `ROS_DISTRO`, `ROS_VERSION`, `ROS_PYTHON_VERSION` | `humble`, `2`, `3` |
| `ROS_DOMAIN_ID`, `ROS_LOCALHOST_ONLY` | `14`, `0` |
| `COLCON_PREFIX_PATH` | `/home/ubuntu/third_party_ros2/aurora_ws/install:/home/ubuntu/third_party_ros2/third_party_ws/install:/home/ubuntu/ros2_ws/install` |
| `PATH` | `/home/ubuntu/third_party_ros2/third_party_ws/install/costmap_converter/bin:/opt/ros/humble/bin:/usr/local/cuda/bin:/home/ubuntu/.local/bin:` and then the path of the container's settings, `/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin` |
| `LIDAR_TYPE`, `DEPTH_CAMERA_TYPE`, `MIC_TYPE` | `LD19`, `aurora`, `xf` |
| `MACHINE_TYPE`, `HOST`, `MASTER`, `ASR_LANGUAGE` | `ROSpider`, `/`, `/`, `English` |
| `need_compile`, `working_space` | `False`, `/home/ubuntu` |
| `VERSION` | `\|V1.1.0\|App_ROS2_1.0\|2026-02-06\|` |
| `CYCLONEDDS_URI` | `file:///etc/cyclonedds/config.xml` |
| `CUDA_HOME`, `AUDIODRIVER`, `RCUTILS_COLORIZED_OUTPUT` | `/usr/local/cuda`, `alsa`, `1` |
| `_colcon_cd_root`, `NVM_DIR` | `/opt/ros/humble/`, `/home/ubuntu/.nvm` |
| `ROSDISTRO_INDEX_URL` | `https://mirrors.tuna.tsinghua.edu.cn/rosdistro/index-v4.yaml` |
| `XMODIFIERS`, `GTK_IM_MODULE`, `QT_IM_MODULE` | `@im=fcitx`, `fcitx`, `fcitx` |
| `ZSH` | `/home/ubuntu/.zsh` |
| From the container's settings: `DISPLAY`, `LIBGL_ALWAYS_SOFTWARE`, `PULSE_SERVER`, `XAUTHORITY` | `:0`, `1`, `unix:/run/user/1000/pulse/native`, empty |

Six more are set and follow from the four workspaces, so their values are left out here: `LD_LIBRARY_PATH`, `PYTHONPATH`, `AMENT_PREFIX_PATH`, `CMAKE_PREFIX_PATH`, `PKG_CONFIG_PATH` and `ROS_PACKAGE_PATH`.

</details>

`RMW_IMPLEMENTATION`, which would choose the library that carries ROS 2's messages, is not set. So ROS 2 uses Fast DDS.

How this is known: measured on 2026-12-29 in a shell opened the same way; that the launch stops without the two variables is from the maker's code.

## The package bringup

With the environment in place, the start script calls the first of the robot's own packages. `bringup` holds the launch file at the top and the program that beeps. It is a Python package of the kind `ament_python`, version 0.0.0, that depends on `rclpy`, the Python library of ROS 2. It installs every file of its folder `launch` that has a dot in its name, and offers one program, `startup_check`, which is the function `main` of the module `bringup.startup_check`.

The original's `package.xml` names no other package for the running robot, only four for tests: `ament_copyright`, `ament_flake8`, `ament_pep257` and `python3-pytest`. In your copy also name what the package really uses: `launch`, `launch_ros`, `ament_index_python`, `python3-psutil`, `ros_robot_controller_msgs`, `controller`, `peripherals`, `app`, `rosbridge_server` and `web_video_server`. The folder `test` holds the three style checks that ROS 2 puts into every new Python package, and the folder `scripts` holds [spare files](helper-scripts-spare-files.md#the-starters-for-a-robot-without-a-container). A copy needs neither.

### The launch file `bringup.launch.py`

This file starts every program of the robot, directly or by including other launch files. It takes no arguments. Beside `ros2 launch`, plain `python3` with the file's path starts the same list; nothing on the robot uses that. When it is run it does this:

1. Read the variable `need_compile`. If it is missing, the launch stops with an error. If it is exactly `True`, take the launch files of the packages `controller`, `app` and `peripherals` from the built workspace. Otherwise take them from `/home/ubuntu/ros2_ws/src/driver/controller`, `/home/ubuntu/ros2_ws/src/app` and `/home/ubuntu/ros2_ws/src/peripherals`.
2. Start the following nine entries in this order, without waiting between them. No entry asks for a restart, and none ends the launch when it ends.

| Order | What | How | Arguments |
|---|---|---|---|
| 1 | program `startup_check` of `bringup` | node, output to the screen | none |
| 2 | `controller` `launch/controller.launch.py` | included | none |
| 3 | `peripherals` `launch/depth_camera.launch.py` | included | none |
| 4 | `peripherals` `launch/lidar.launch.py` | included | none |
| 5 | `ros2 launch rosbridge_server rosbridge_websocket_launch.xml` | a separate process, output to the screen | none |
| 6 | program `web_video_server` of `web_video_server` | node, output to the screen | none |
| 7 | `app` `launch/start_app.launch.py` | included | none |
| 8 | `peripherals` `launch/joystick_control.launch.py` | included | none |
| 9 | `controller` `launch/init_pose.launch.py` | included | `namespace` empty, `use_namespace` `false`, `action_name` `init` |

Because entry 5 is a launch of its own, its two programs come last, about 22 s after the others on the examined robot. What the included files (entries 2, 3, 4, 7, 8 and 9) start is on [the launch tree](launch-tree.md).

How this is known: the file read on the robot; Hiwonder's public copy is the same. The start of the programs was measured on 2026-12-29.

## The program startup_check

The first entry of that launch file, `startup_check`, tells a person that the start should be over, and starts voice control if a voice module is there. It tests nothing, so its beep is a clock and not a report. Its ROS node, the name under which it appears in ROS, is `startup`.

It has no parameters, reads no topic and offers no service. It only sends, on two topics, the named channels on which ROS programs exchange messages. Both lead to the board driver (`/ros_robot_controller`), which passes them to the control board:

| Topic | Type | Queue | Content |
|---|---|---|---|
| `/ros_robot_controller/set_buzzer` | `ros_robot_controller_msgs/msg/BuzzerState` | 1 | one message |
| `/ros_robot_controller/set_oled` | `ros_robot_controller_msgs/msg/OLEDState` | 1 | two messages |

It does this:

1. Start a second thread. It looks whether `/dev` holds exactly one name with the text `ring_mic`, and that this name is `ring_mic`. If so it runs `ros2 launch xf_mic_asr_offline startup_test.launch.py` and waits for its end. What that launch file starts is on [voice programs](voice-programs.md).
2. In the main thread, make the node and the two publishers, then wait 100 s. Nothing is received or tested.
3. Send the beep: `freq` 1900, `on_time` 0.2, `off_time` 0.01, `repeat` 1.
4. Send the first line: `index` 1, `text` `SSID:` directly followed by the [hotspot name](#the-hotspot-name), without a space.
5. Wait 0.2 s.
6. Send the second line: `index` 2, `text` `IP:` directly followed by the [address](#the-address), without a space.
7. End at once, without a pause after the last message and without closing the node. The second thread does not end with the main one, so with a voice module the process stays in the list of processes for as long as voice control runs.

If the board driver is not there, the messages go nowhere and nobody is told. A message sent just before the end of a program can get lost too. Whether the original ever loses its line with the address this way is not recorded. In your copy wait 0.2 s after the last message and then close the node; nothing else can notice the difference.

### The hotspot name

The first line on the display names the robot's hotspot. The name comes from the computer's serial number:

1. Read the first line of `/proc/device-tree/serial-number`. It ends with a zero byte.
2. Take the nine characters before that byte, or fewer if the text is shorter.
3. Fill up on the right with the digit 0, and keep the first eight.
4. The name is `WN-` and these eight characters, in the letter case of the file.

If the file is missing, the program ends at this point: after the beep, but before it writes a line.

### The address

The second line shows the robot's address in the wireless network. The rule has two surprises: it can show an IPv6 address, and the last matching interface wins.

1. Ask the Python library psutil for all network interfaces (`net_if_addrs`), and go through those whose name contains `wlan0`.
2. Of each interface take the first entry that has a network mask of any kind.
3. If no interface matches, or the last one that matches has no such entry, the text is `0.0.0.0`.

psutil lists IPv4 before IPv6 and the hardware address last, and the hardware address has no mask. So an interface that has only an IPv6 address shows that one, with its ending such as `%wlan0`. If several interfaces match, the last one decides also when it has no address: then the text is `0.0.0.0` although an earlier one had one.

### Another program writes the same two lines

`oled_show`, which `controller.launch.py` starts, sends the same two lines earlier, on the same topic with the same queue of 1 and the same 0.2 s between them, and ends in the same abrupt way. Its node is `oled_show`. It differs in three points:

- It waits without a time limit until the service `controller_manager/init_finish` (`std_srvs/srv/Trigger`) of the servo program exists, and does not call it.
- It does not beep.
- It accepts every interface whose name contains `wl`.

On a computer with more than one such interface the two programs can therefore show different addresses. In Hiwonder's public code `startup_check` also accepts every interface with `wl`, and it waits 50 s, not 100 s.

How this is known: `startup_check.py` and `oled_show.py` read on the robot; the rules for the name and the address were also tried off the robot with made-up numbers and interfaces.

## The network and button units

Beside the path to the start pose run four units that the robot's programs do not need. They are `wifi.service`, `button_scan.service`, `find_device.service` and `remote.service`, and they start the programs of `/home/ubuntu/wifi_manager`. A robot without them walks. But it opens no hotspot, has no working buttons on the expansion board, and is not found by the maker's phone app.

All four start after `NetworkManager.service` and throw their output away. `wifi.service` is not restarted; the other three always are, 5 s after they end. In your copy enable all four for `multi-user.target`, as `install.sh` does ([helper scripts](helper-scripts.md#installer-of-the-network-and-button-units)). A program that a unit starts directly must have the right to be run.

Their commands, and what is lost without each, are on [systemd services](../software/systemd-services.md). What the programs do, as far as this spec describes it, stands in four places. Read them in this order:

1. [How the robot gets its network](../software/network.md#how-the-robot-gets-its-network): the steps of `wifi.py`, with its tries and waits.
2. [What the network light shows](../software/network.md#what-the-network-light-shows): the four light patterns, from the first one at the program's start.
3. [Buttons and lights](../hardware/expansion-board.md#buttons-and-lights) of the expansion board: the pins, and what each button does.
4. The notes on [what each script does](../software/scripts.md#what-each-script-does): how long a button must be held, and what happens on a failure.

### How far they can be written again

These programs belong together, and most of what joins them is the exchange with the maker's phone app, which is outside what the spec describes. So `find_device.py` and `remote.py` cannot be written again from it.

`wifi.py` and `button_scan.py` can be written only as programs of your own that do the same for a person at the robot: a hotspot or your network, the light, and the two buttons. Write those two as a pair, with a settings file of your own form, and do not mix them with the maker's. The same holds for the settings that this page does not give, in the units as well as in the programs: choose them for your own programs. Setting up a network and halting the computer need administrator rights. If you want only a network, NetworkManager alone can hold a stored connection.

How this is known: the unit files read on the robot.

## The first start of a new memory card

One more unit runs only once in the life of a memory card. `expand_rootfs.service` makes the system partition fill the card, switches itself off and restarts the computer. It is enabled only in a freshly written image. If you write your card with a partition of the right size, you need neither the unit nor its script.

HAZARD: On this first start the robot's programs start too. `start_app_node.service` begins at the same moment, and nothing makes it wait. With a large card the forced restart comes before the launch. When all 20 rounds of the script run, it comes about when the legs and the arm take the start pose, and cuts it off (inferred). Do the first start of a new card with the servos without power or the robot on a stand, or enable `start_app_node.service` only afterwards.

The unit, its script `/home/ubuntu/software/.expand_rootfs.sh` step by step, their second hazard and the tests are on [the first start of a memory card](start-up-chain-first-start.md).

How this is known: the maker's code, not tried. When the restart meets the start pose is inferred from the times on this page.

## The screen script

The last helper belongs to the desktop, and the robot moves without it. When no screen is connected, `/home/ubuntu/.display.sh` gives the desktop a picture of 1920 x 1080. The desktop starts it when a session opens, through the ordinary autostart entry `/home/ubuntu/.config/autostart/bash.desktop`:

| Key | Value |
|---|---|
| Type | `Application` |
| Name, Comment | `display`, `set screen fb`; for the language `en_HK` the original adds `display` and `set fb display` |
| Exec | `/bin/bash /home/ubuntu/.display.sh` |
| Switches | `Hidden=false`, `NoDisplay=false`, `X-GNOME-Autostart-enabled=true` |

The entry belongs to `ubuntu` and has mode 664, because the desktop only reads it. Beside it lies `bash.desktop.NK7RD3`, a copy with the same content. The desktop does not read it, because its name does not end in `.desktop`; leave it out.

The script most likely does this (inferred):

1. Ask `xrandr --listactivemonitors` for the number behind the word `Monitors`.
2. Wait 2 s.
3. If the number is 0, run `xrandr --fb 1920x1080`. Otherwise do nothing.

How this is known: the entry was read on the robot. Of the script only the name, the size of 152 bytes, the owner `ubuntu` and the mode 775 are recorded; the steps are those of a file with the same name and size in the maker's [public code for the JetRover](../overview/references.md#maker-jetrover-code-ros1).

## Waits and constants

These numbers, gathered from the sections above, decide the timing of the original. A copy may wait for the real condition instead, if the order stays the same.

| Constant | Value | Where |
|---|---|---|
| Wait before Docker is restarted | 5 s | `start_node.sh` |
| Wait before the launch | 10 s | `start_node.sh` |
| Restart delay of the start unit | 30 s, not in effect | `start_app_node.service` |
| Restart delay of three network and button units | 5 s | their units |
| Wait before the beep | 100 s | `startup_check` |
| Pause between the display lines | 0.2 s | `startup_check`, `oled_show` |
| Beep | 1900 Hz, 0.2 s on, 0.01 s off, once | `startup_check` |
| Tries, pause, limit of the partition script | 20, 2 s, 29 GiB | [`.expand_rootfs.sh`](start-up-chain-first-start.md#the-script-expand_rootfssh) |

The second row is the first to replace: if the container is not up after those 10 s, no robot program runs.

How this is known: the files read on the robot.

## Check your copy

You can test a copy without the original. For the files of the package `bringup` you can also compare with the original byte for byte, because [sizes](../evidence/2026-12-29-computer-and-container/workspace-file-sizes.txt) and [SHA-256 sums](../evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt) of the workspace's files are published. A file written anew will differ and still be right.

### The whole chain

Test the settings first, then a start. The first two rows only read. From the third row on, have the robot on a stand and its arm supported, because the joints move.

| Test | Expected result |
|---|---|
| `systemctl show start_app_node.service -p Type,Restart,KillMode` | `Type=simple`, `Restart=no`, `KillMode=mixed`, one on each line, in systemd's own order |
| `docker inspect -f '{{.HostConfig.RestartPolicy.Name}} {{.Config.Tty}} {{.Config.OpenStdin}} {{.Config.Hostname}}' rospider` | `always true true ubuntu` |
| Switch on, then compare start times with `ps -eo lstart,args` | the script runs about 10 s after the kernel; Docker is about 6 s younger than the script; the `docker exec` command is about 21 s younger than the script |
| The same on a copy with the two [`ExecStartPre` lines](#the-right-to-restart-docker) | the script runs about 21 s after the kernel, Docker is about 5 s older than the script, and `docker exec` is 10 s younger than the script (inferred) |
| `docker top rospider` four minutes after power-on, without a voice module | the container's own `/bin/zsh` and no second one, because the shell of `docker exec` gives its place to the launch; one `ros2 launch bringup bringup.launch.py`, one `ros2 launch rosbridge_server ...`, and their programs; no `startup_check`, no `oled_show` |
| `ros2 node list` in the container | about forty names, among them `/ros_robot_controller`, `/controller_manager`, `/controller` and `/init_pose` |
| End one harmless program, for example `web_video_server` | it stays ended, and the others run on |

Do not look for the missing `startup_check` too early. It starts about 58 s after the kernel and waits 100 s, so it is still there until about 160 s.

### The program startup_check

The rules for the name and the address can be tested on any computer, with made-up input. Only the last row needs ROS 2, and no robot.

| Test | Expected result |
|---|---|
| Feed your name function the text `1234567890123` and a zero byte | `SSID:WN-56789012` |
| Feed it `ABC` and a zero byte | `SSID:WN-ABC00000` |
| Feed your address function `wlan0` with `192.168.149.1` (with mask), an IPv6 address and a hardware address (without mask) | `IP:192.168.149.1` |
| The same `wlan0` without the IPv4 entry | `IP:` and the IPv6 address |
| The first `wlan0`, then a second interface `p2p-wlan0-0` with only a hardware address | `IP:0.0.0.0` |
| Only `wlan1`, with the address `192.168.149.1` and a mask | `IP:0.0.0.0` from `startup_check`, `IP:192.168.149.1` from `oled_show` |
| `startup_check` with a listener on both topics and no `/dev/ring_mic` | after 100 s one buzzer message, then lines 1 and 2, 0.2 s apart; then the program ends |

How this is known: the times are those of the start of 2026-12-29; the results for names and addresses are those of the original's two functions, run off the robot.

## What a rebuild should not copy, and what it must

A copy that passes these tests may still be better than the original. Leave these out:

- The blind waits. Wait until `docker inspect` reports the container as running, and end with an error message if it does not.
- The thrown-away output. Send it to the journal, because a failed start of the original leaves no trace on the computer.
- The beep as a sign of health; see [the beep at the start is only a timer](../software/startup.md#the-beep-at-the-start-is-only-a-timer).
- The left-over units of another robot ([list](../software/systemd-services.md#services-left-over-and-not-used)). They start nothing here.

Keep these, because other original parts rely on them:

- The unit name `start_app_node.service`, which the maker's manual and the maker's [settings program](desktop-tools.md#settings-program) use.
- The container name `rospider`, the account number 1000 on both systems, and the paths under `/home/ubuntu`.
- `Restart=no`, or a stop by hand would be undone. The stop script relies on it.
- The letters `ros` in the command line of every program that the stop script must end.

**Next:** [ROS 2 set-up](ros-setup.md) for the shell files that this chain reads and the settings that they give to every program. The programs that the chain starts are on [the launch tree](launch-tree.md).

## Open questions

The chain can be written from this page. What is missing is mostly how the original behaves when something fails, which a rebuild need not imitate.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The start script:** with the robot on a stand, run `sudo systemctl stop start_app_node.service` and then `docker top rospider`; note whether the robot's programs are still there. Then start the unit again, run the stop script, and note what `systemctl show start_app_node.service -p ActiveState,Result,ExecMainStatus` prints.
- TODO(robot-on): **Sound needs an open desktop session:** with a session of the desktop open and the robot on a stand, start the container again and note whether `pactl info` works in it.
- TODO(robot-on): **The screen script:** print `/home/ubuntu/.display.sh` and compare it with the steps given here.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
- [WonderEcho Pro command words](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#Command%20Word%20Broadcast%20Protocol%20English%20Template.xlsx) ([details](../overview/references.md#maker-wonderecho-pro-command-words))
- [JetRover code, ROS 1](https://github.com/Hiwonder/JetRover/tree/Jetson_nano_ros1) ([details](../overview/references.md#maker-jetrover-code-ros1))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
