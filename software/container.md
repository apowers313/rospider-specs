<!--
title: The container
description: "The Docker container in which ROS 2 and all of the robot's programs run -- how to get a shell in it, how it is set up, what the maker added to the official ROS image, and what is lost when it is made again."
part: software
status: draft
order: 6
group: From power-on to the last program
-->
# The container

The container holds the software that moves the robot. It is a closed-off second Linux system on the robot's computer, run by the program Docker.
In it are ROS 2, the system through which the robot's programs exchange messages, and every program that walks, moves the arm or reads the sensors.
Around it lies the computer's own Ubuntu, where you arrive when you log in and where ROS 2 does not exist. So type every ROS command inside the
container. Above all, never remove the container. The image, the template it was made from, does not hold the ROSpider's own programs, because
the maker added those later.

This page rests on Docker's records, the package lists and the folders of the examined robot, read on 2026-12-29. Removing the container, copying it and
making it again were not tried, so what is said about that is inferred.

In the drawing, the container is the tall box inside Docker. It has an Ubuntu of its own but no kernel, the part of Linux that runs the hardware, and one of its
programs reaches out of it to the control board. A thick border marks the maker's own software.

![The robot's software as nested boxes: start-up code, kernel and Ubuntu 18.04 on the computer, Docker with the container and ROS 2 inside it, and the control board with its own firmware beside it](../images/software-stack/layers.svg)

## How a command reaches ROS 2

Follow one command, `ros2 topic list`, which prints the topics, the named channels on which the robot's programs exchange messages. You log in to the
computer. There is no ROS 2 on it, so you hand the command to Docker with `docker exec`. Docker starts a shell, zsh, in the container, which has the
name `rospider`. The shell runs as the account `ubuntu` and reads the file `~/.zshrc`. That file puts ROS 2 and the maker's workspace, the folder with the
maker's programs, on the shell's search paths. Only now does the word `ros2` mean something. The command finds the topics of the running programs, and the
list comes back to your login.

The robot's programs come in by the same door. The container's own first program is only a shell that stays open. At power-on a script on the
computer starts the robot's programs in the container from outside ([start-up](startup.md)).

The container is closed off, but not from the hardware. It uses the computer's kernel, its network and its folder `/dev`, where the devices appear. That
is how the board driver (`/ros_robot_controller`), a program in the container, opens the serial port `/dev/rrc` of the control board.

The files are the container's own, except in a few shared folders. They come from two places. The first is the image. The second is everything that the maker,
the running programs and you have written since the container was made, and Docker keeps that with the container, not in the image.

This has three consequences:

- A command typed on the computer's own system finds no ROS 2, and a shell in the container finds none until it has read `~/.zshrc`.
- Leaving your shell stops nothing, because the robot's programs were not started from it.
- What was written later is lost with the container. The ROSpider's own programs are part of it.

How this is known: measured on 2026-12-29, except the loss, which is inferred ([what survives](#what-survives)).

## Getting a shell with ROS ready

To take the same way yourself, open a shell in the container. You need it, or the one-line form below it, for every ROS command on the other pages. The robot must be on and the
container running; opening the shell moves nothing. First log in to the computer ([how](network.md#connect-to-the-robot)). In that login, type this (no run of
this form on the examined robot is recorded):

```sh
docker exec -it -u ubuntu -w /home/ubuntu rospider /bin/zsh
```

You are in the right place when `echo $ROS_DISTRO` prints `humble`. Leave with `exit`; the robot's programs keep running. If Docker says that the
container is not running, see [recover from a fault](operations.md#recover-from-a-fault).

For one command without a shell that stays open, use the second form. The ROS readings in this spec were taken with it on the examined robot:

```sh
docker exec -u ubuntu -w /home/ubuntu rospider /bin/zsh -c 'source ~/.zshrc; ros2 topic list'
```

It prints [nine lines of the file `~/.zshrc`](../api/ros2-basics.md#get-a-shell) first, then the topics, one on each line.

If you change these lines, keep three parts of them:

- `-u ubuntu -w /home/ubuntu` names the account and the folder. Without them Docker starts the command as root, in the folder `/`, and root may get
  [other Python packages](#python-packages).
- `zsh` must be the shell, because in bash nothing sets up ROS.
- `source ~/.zshrc` belongs in the second form. A shell that stays open reads the file by itself, a single command does not.

How this is known: measured, with the second form; what root gets is inferred.

## Folders shared with the computer

A shell is of little use without your files, and the container does not see the computer's folders, except five. These are the same on both sides, so a
file placed in one is visible in the other. To hand over a program or a file of your own, use the exchange folder in the first row.

| On the computer | In the container | What it is for |
|---|---|---|
| `/home/ubuntu/docker/tmp` | `/home/ubuntu/share/tmp` | exchange of files; use this one |
| `/home/ubuntu/software` | the same path | the maker's [scripts](scripts.md) and window programs, used from both sides |
| `/dev` | the same path | the devices, such as serial ports; also the memory that programs share, `/dev/shm` |
| `/tmp/.X11-unix` | the same path | windows of the container's programs on the computer's desktop |
| `/run/user/1000/pulse` | the same path | sound of the container's programs, through the desktop session |

The first two folders lie on the computer, so what you save there outlives the container (inferred). What you save elsewhere in the container does not.

How this is known: measured, from Docker's record. What the last two are for is inferred from the variables `DISPLAY` and `PULSE_SERVER`, which are set with them.

## Set-up

The shared folders are one of the settings that were given when the container was made and that Docker keeps with it. Four others decide when the container
runs and what of the computer it can reach:

<!-- BEGIN GENERATED table file=data/software/containers.yaml columns=restart_policy,network_mode,privileged,command notes=no -->
| Restarts | Network | Privileged | Command |
|---|---|---|---|
| always | host | yes | /bin/zsh |
<!-- END GENERATED -->

- "Restarts: always" means that Docker starts the container again by itself, also at power-on.
- "Network: host" means that the container shares the computer's network: a port opened by a
  program in the container is open on the computer.
- "Privileged: yes" means that programs in the container can reach every device of the computer.
- The command `/bin/zsh` is the shell that stays open. It starts none of the robot's programs.

So the container needs no help to come back after a power-on, but the robot's programs do: the [start script](startup.md) has to start them each time.

One setting in Docker's record misleads. It names 64 MB of shared memory, the memory through which programs hand each other large data. But the computer's whole
`/dev` is shared, and its `/dev/shm` with it, so programs on both sides use the computer's own shared memory and the 64 MB have no effect (inferred).

To make such a container on another computer, take the [`docker run` command on the start-up chain](../rebuild/start-up-chain.md#the-containers-own-start) (not
tried on the robot). It leads to these settings but is not the maker's own command, which is not known. All other settings are under [Reference](#reference).

How this is known: measured, from Docker's record on 2026-12-29.

## What the container costs

You may wonder whether a program of your own would run faster outside the container. For computing it hardly would. The same small test program was run 15 times on the computer itself and 15 times in the
container, while the maker's programs ran. "Best" compares the fastest run of each side, "median" the middle one:

| What was timed | On the computer, best | In the container, best | Slower by, best | Slower by, median |
|---|---|---|---|---|
| computing with fractional numbers | 376 ms | 386 ms | 3 percent | 6 percent |
| one call of the kernel | 0.56 us | 0.56 us | 0 percent | 3 percent |
| copying 32 MiB of memory | 16.9 ms | 17.4 ms | 3 percent | 5 percent |
| first use of a memory page of 4 KiB | 1.9 us | 2.7 us | 41 percent | 45 percent |
| a message of 1 KB to another process and back | 33 us | 40 us | 22 percent | 34 percent |

Two things cost more: taking fresh memory from the system, and passing messages between programs. But even the message lost only about 12 millionths of a second by the median. That is about 0.1 percent of the time of a
program that works 100 times a second. So leave your program in the container, where ROS 2 is. If a program handles large data many times a second, let it take its memory once and use it again. Why these two are
slower was not looked into.

Docker itself is small. Its four processes held 117 MB of memory and used about 0.05 percent of one core. What fills the computer are
[the maker's programs](operations.md#what-the-programs-use-of-the-computer), and they would do so outside a container too (inferred).

How this is known: [measured on 2026-12-29](../evidence/2026-12-29-system-load-and-graphics/README.md) on one robot that did not move, with its servos without power. The message went over local sockets; messages of ROS 2 were not timed.

## What survives

The settings of the container can be given again, but its files cannot. A restart does them no harm, and the robot itself restarts the container at every power-on. Removing the
container does. The drawing shows why: the image was finished before the ROSpider's programs were added, and those were written into the container only.

```mermaid
flowchart TB
  official[Official ROS image] -->|"maker's work for another robot"| image["The maker's image<br>14.7 GB"]
  image -->|"made in April 2024"| box["Container rospider"]
  added["ROSpider programs,<br>camera driver and more<br>4.95 GB"] -->|"written only here"| box
  image -.->|"removed and made again"| empty["Container without the<br>ROSpider's programs"]
```

| What you do | What happens to files in the container |
|---|---|
| Leave the shell, stop or restart the container, switch the robot off | All files are kept |
| Remove the container and make a new one from the image | **The ROSpider's own programs are gone.** Everything outside the shared folders goes back to the state of the image, which was made for another robot |

HAZARD: Do not remove the container (`docker rm`, or a tool that "recreates" it) without a tested copy of it. The image on
the robot does not hold the robot's programs.

### What is only in the container

What would be lost is the work of almost two years. The maker went on changing the container itself after it was made and never put the changes into the image. With
everything else that was written since, they came to 4.95 GB on 2026-12-29:

- in `/home/ubuntu/ros2_ws`, the maker's workspace: the packages `bringup`, `rospider_description`, `arm_kinematics`, `arm_kinematics_msgs`, `large_models`,
  `large_models_msgs` and `large_models_examples`, the ROSpider versions of all the others, and the
  settings file `.typerc` in its present form;
- in `/home/ubuntu/third_party_ros2`: the depth camera's driver (`aurora_ws`), `orbbec_ws`, `yolo`, `data`, and the package `rf2o_laser_odometry`;
- the folder `/home/ubuntu/large_models`, and Python packages such as `openai`, `dashscope`, `speech`, `ultralytics` and `openvino`;
- 39 Ubuntu and ROS packages, among them rosbridge, the bridge for web clients that the phone app needs;
- everything you put into the container yourself, outside the shared folders.

### Making a copy

Because all this exists only once, make a copy before any large change in the container. Docker has three commands that sound alike, and the last one does not help.
None was tried on the robot, and neither was the way back from such a copy.

| Command, on the computer | What it gives | What to know |
|---|---|---|
| `docker export` | One file with all files of the container | Up to 20 GB, so write it to another drive |
| `docker commit` | A new image of the container | Needs about 5 GB on the memory card, nearly all that was free |
| `docker save` of the present image | The image as it is | **Does not hold the changes** |

Until you have a tested copy, keep your own files in a shared folder. What else a backup of the robot must hold is on [backup](operations.md#back-up).

### Files that pile up

Not everything that survives a restart is worth keeping. Each start of a ROS launch file, the kind of file that starts the robot's programs, adds small files
`launch_params_...` to `/tmp` in the container, which held 27883 of them on 2026-12-29. Each start also adds a new folder under `/home/ubuntu/.ros/log`. Nothing was found
that removes them, so they go on taking room on a [memory card that was nearly full](storage-and-boot.md#free-space-on-the-card). There is no tested way to clear them yet.

How this is known, for all of "What survives": measured on 2026-12-29, from Docker's sizes and Docker's comparison of the container with its image; that comparison is
not published. What happens when the container is removed is inferred from this and was not tried.

## What the maker added

You cannot download a replacement either. The image has the name `ros:humble`, which is that of the public [official ROS image](../overview/references.md#docker-hub-ros-image), but
it only began as that one and now holds four times as many packages. The next sections tell what was added, for when you install something or make the container again.

### How it came about

The maker built the image for another robot and turned this container into the ROSpider's later. The rows to know are the third and the last: the image was finished in
April 2024, and the ROSpider's programs came more than a year later.

| Date | What happened |
|---|---|
| 2024-02-16 | The official image `ros:humble` was built: Ubuntu 22.04 with 566 packages, 187 of them ROS |
| 2024-02-29 to 2024-04-15 | The maker installed desktop programs, navigation, arm planning, simulation and Python packages by hand, for another robot: the image held a model of the maker's JetRover, a wheeled robot |
| 2024-04-17 | The result was turned into one new image of 14.7 GB with a single step, under the official image's name |
| 2024-04-18 | The robot's container was made from that image |
| 2024-06-03 | Last general upgrade of the packages: ROS 2 is mostly at its state of May 2024 |
| 2025-09 to 2026-03 | The ROSpider's programs, camera driver, language model programs and object detection were added in the container |

The single step was an [import](../overview/references.md#docker-image-import-documentation) of a finished file system. An import drops the settings of the official
image, such as its start program and its variables. So Docker sets up nothing of ROS here, and a `docker exec` command finds no ROS until its shell reads `~/.zshrc`.

How this is known: measured, from the package manager's own log in the container and Docker's record of the image (2026-12-29). That the start was the official
image is inferred: the first installation steps are those of the [official recipe of that time](../overview/references.md#osrf-ros-humble-dockerfile-2024), while Docker's
record shows only the import.

### Packages

Because the image was made for another robot, the container also holds software for parts that this one does not have. It has 2352 Ubuntu and ROS packages. The maker added 1786 of them to the 566 of the official
image and removed none of those. Only 306 of the added ones are ROS packages, mostly for arm planning, navigation, windows and controllers. The simulator Gazebo brought 129
more, and over half are ordinary libraries and programs.

So do not conclude from an installed driver that the part is on the robot. Versions worth knowing are on
[software stack](software-stack.md#packages-in-the-container-worth-knowing).

<details>
<summary>The 1786 added packages in eleven groups</summary>

| Group | Added | Main contents |
|---|---|---|
| ROS: arm planning | 77 | MoveIt 2.5.5 |
| ROS: navigation | 54 | Nav2 1.1.14, slam_toolbox 2.6.8, robot_localization 3.5.3 |
| ROS: programs with windows | 52 | RViz, rqt |
| ROS: controllers | 45 | ros2_control |
| ROS: cameras, lidars, motion sensor, gamepad | 33 | imu_tools, laser drivers; also drivers of cameras and lidars that the robot does not have |
| ROS: mapping in three dimensions | 18 | RTAB-Map 0.22.1 |
| ROS: bridges and message libraries, and others | 27 | rosbridge 2.0.1, Cyclone DDS |
| Simulation | 129 | Gazebo Harmonic |
| Boost, Qt 5, OpenCV, PCL and VTK | 257 | Boost 97; Qt 5 81; OpenCV, PCL and VTK 79 |
| Python packages from Ubuntu | 134 | SciPy, Jupyter |
| Other libraries, header files and programs | 960 | zsh, vim, ffmpeg, Node.js, Java, LLVM |

</details>

How this is known: counted from the [package list](../evidence/2026-12-29-computer-and-container/container-packages.txt) and the package
manager's log; the borders between groups are approximate.

### Python packages

Here a careless installation can do harm. Beside Ubuntu's packages there are others installed with `pip`, Python's own installer
([list with versions](../evidence/2026-12-29-computer-and-container/container-python-added.txt)), so the same package can lie in more than one place. Python 3.10 looks first in ROS,
then in the folder of the account `ubuntu` (`~/.local`), then in `/usr/local`, then in Ubuntu's own. The first copy found wins. The table shows which copy that is for
NumPy, for work with arrays of numbers, and OpenCV, for work with pictures:

| Package | Account `ubuntu` gets | Also installed |
|---|---|---|
| NumPy | 1.24.4, from `~/.local` | 2.2.6 in `/usr/local`, 1.21.5 from Ubuntu |
| OpenCV (`cv2`) | 4.12.0, from `/usr/local` | A record of version 4.9.0.80 in `~/.local`, whose files are gone; `pip list` still names it |

Keep NumPy at 1.24.4. A `pip install` can upset the balance, because this OpenCV asks for NumPy 2
([its package record](../overview/references.md#opencv-contrib-python-package-record)) but loads with 1.24.4. Start your programs as `ubuntu`, not as root. Root does not see
`~/.local`, so it should get other versions and no PyTorch (inferred, not tried).

How this is known: measured, except what root gets.

### No graphics processor as shipped

PyTorch and OpenCV are among these Python packages, but in the container they cannot use the computer's graphics processor. They compute on the main processor, so
do not count on its help for a neural network of your own. Both report no CUDA device; CUDA is NVIDIA's way to compute on the graphics processor.

Three things are missing. The container has neither CUDA's tools nor TensorRT, NVIDIA's program for running neural networks, and the variable `CUDA_HOME` names a folder that does
not exist. [The computer's own system has both](software-stack.md#which-system-am-i-on), but the container does not see them. The libraries of NVIDIA's driver have their names in the container's folder
`/usr/lib/aarch64-linux-gnu/tegra`, but the files are empty, 0 bytes long, so `libcuda.so.1` does not load. And the account `ubuntu` is not in the group 44 (`video`) there, to which the devices of the graphics processor belong.

A program of your own that uses CUDA directly can get past the last two. The devices are visible in the container already, and Docker's ordinary runner, `runc`, is enough. These two lines, typed on the computer, were run on the examined robot with a small test program in the place of `<your program>`. The first
copies the computer's own driver libraries, 139 MB, into a [shared folder](#folders-shared-with-the-computer). The second starts the program with the right group:

```sh
mkdir ~/docker/tmp/gpu-check && cp -aL /usr/lib/aarch64-linux-gnu/tegra/*.so* ~/docker/tmp/gpu-check/
docker exec -i -u 1000:44 rospider sh -c "LD_LIBRARY_PATH=/home/ubuntu/share/tmp/gpu-check <your program>"
```

The test program compiled a small computation for the graphics processor, ran it and got every result right. Started as `ubuntu` without the group, it stopped with the error 100 at the first call, `cuInit`. To undo it, remove the folder `gpu-check`. The same test also passed in fresh containers of Ubuntu 24.04 and
26.04 on the maker's kernel. Those containers were started with the devices, the driver libraries and the option `--security-opt seccomp=unconfined`, which switches off Docker's filter for calls of the kernel; without that option it was not tried.

This does not help PyTorch and OpenCV. Both are built without CUDA in the container, so they stay on the main processor whatever libraries they find.

The maker's object detection on the robot fits this: it uses OpenVINO, another program for running neural networks, on the main processor. The detector in the maker's public code
[needs TensorRT and cannot run here](ros2-workspace.md#the-robots-copy-is-not-the-public-copy).

How this is known: [measured on 2026-12-29](../evidence/2026-12-29-system-load-and-graphics/README.md) on one robot; the needs of the public detector are from Hiwonder's code. Neither a neural network nor TensorRT was tried this way.

### Folders

Besides installing packages, the maker added folders to the home folder of the account `ubuntu`, where your shell begins. The one that matters is `ros2_ws`, with the robot's
own programs. Do not let the two marked "Not in use" mislead you when you search for code.

| Folder in `/home/ubuntu` | Size | What it is |
|---|---|---|
| `ros2_ws` | 989 MB | [The maker's workspace](ros2-workspace.md), detection models included |
| `third_party_ros2` | 1.8 GB | [Packages from others](ros2-workspace.md#third-party-packages-built-from-source), a text editor, detection models and training scripts |
| `.local` | 1.6 GB | Python packages of the account |
| `large_models` | 74 MB | Language, speech and picture model demonstrations without ROS |
| `noetic_ws` | 230 MB | The core of ROS 1, built from source. Not in use |
| `kinematics` | 11 MB | Arm code from another of the maker's robots. Not in use |
| `.ros` | 286 MB | Logs, and maps of RTAB-Map |

`/opt/ros`, the ready-made part of ROS 2, takes 603 MB. What the container shares with the computer is under [folders shared with the computer](#folders-shared-with-the-computer).

How this is known: measured
([`evidence/2026-12-29-computer-and-container/container-folder-sizes.txt`](../evidence/2026-12-29-computer-and-container/container-folder-sizes.txt)); "not in use" means that
the folder is on no search path of a shell.

## Limits and known problems

Three problems of the container are known. The first is the one you are most likely to meet: a ROS 2 command typed right after the login fails, because it runs on the wrong system.

<!-- BEGIN GENERATED problems page=software/container.md -->
### ROS 2 does not run on the computer's own system

- **Affects:** every ROS command
- **What you see:** Over SSH the computer is Ubuntu 18.04. It has ROS 1 Melodic installed under `/opt/ros/melodic`, which the robot's programs do not use, and no ROS 2.
- **Why:** The maker runs ROS 2 Humble inside a Docker container named `rospider`; only the container holds the workspace.
- **What to do:** Run every ROS command inside the container (software/container.md gives the exact command).
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-computer-and-container/operating-system.txt](../evidence/2026-12-29-computer-and-container/operating-system.txt) VERSION; [evidence/2026-12-29-computer-and-container/packages.txt](../evidence/2026-12-29-computer-and-container/packages.txt) the packages that begin with ros-melodic; none begins with ros-humble; [evidence/2026-12-29-computer-and-container/container-system.txt](../evidence/2026-12-29-computer-and-container/container-system.txt) VERSION

### Python in the container reports one OpenCV version and loads another

- **Affects:** OpenCV in the container
- **What you see:** `pip list` shows `opencv-contrib-python` version 4.9.0.80, but `cv2` loads as 4.12.0.
- **Why:** The files of version 4.9.0.80 in the folder of the account `ubuntu` were deleted, but its entry in the list of `pip` was left. Python therefore goes on to the next place, `/usr/local`, and loads 4.12.0 from there.
- **What to do:** Print `cv2.__version__` in your own program, and do not judge by `pip list`.
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-computer-and-container/container-python.txt](../evidence/2026-12-29-computer-and-container/container-python.txt) cv2 and opencv-contrib-python; [evidence/2026-12-29-computer-and-container/container-python-added.txt](../evidence/2026-12-29-computer-and-container/container-python-added.txt) opencv-contrib-python, twice; robot:docker diff rospider, on the computer

### As shipped, no program in the container can use the graphics processor

- **Affects:** CUDA in the container
- **What you see:** A program that loads `libcuda.so.1` stops with "cannot open shared object file", although files of NVIDIA's driver are in `/usr/lib/aarch64-linux-gnu/tegra`.
- **Why:** NVIDIA's driver libraries in that folder of the container are empty files of 0 bytes. The account `ubuntu` also lacks the group 44 (`video`) there, to which the devices of the graphics processor belong.
- **What to do:** Give the program the computer's own library files of the folder of the same name, and start it with group 44 (software/container.md, section "No graphics processor as shipped"). PyTorch and OpenCV in the container are built without CUDA and stay on the main processor.
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-system-load-and-graphics/graphics-processor-in-containers.txt](../evidence/2026-12-29-system-load-and-graphics/graphics-processor-in-containers.txt)
<!-- END GENERATED -->

## Reference

These tables are Docker's record of the container. Use them to compare another robot, or a copy, with the examined one. Begin with the image ID, because two robots with the same ID
carry the same image. The size written since tells nothing about the image: it is what was added to this one container.

<!-- BEGIN GENERATED table file=data/software/containers.yaml columns=image,image_id,image_created,image_size_gb,created_on,written_since_gb,packages_total notes=no -->
| Image | Image ID | Image made on | Image size (GB) | Container made on | Written since (GB) | Packages |
|---|---|---|---|---|---|---|
| `ros:humble` (the maker's own build under the official image's name) | 5b15648ab662 | 2024-04-17 | 14.7 | 2024-04-18 | 4.95 | 2352 |
<!-- END GENERATED -->

<details>
<summary>First program, runner and shared folders, with the unnamed volume</summary>

<!-- BEGIN GENERATED table file=data/software/containers.yaml columns=name,command,runtime,mounts,known_by -->
| Name | Command | Runtime | Mounts | Known by |
|---|---|---|---|---|
| rospider | /bin/zsh | runc | /dev:/dev; /home/ubuntu/docker/tmp:/home/ubuntu/share/tmp; /home/ubuntu/software:/home/ubuntu/software; /tmp/.X11-unix:/tmp/.X11-unix; /run/user/1000/pulse:/run/user/1000/pulse | measured |

- **rospider:** It is a shell that stays open; the robot's programs are started in it from outside. It also has one unnamed, empty storage volume, mounted at a folder named `:`; Docker lists 19 more such volumes that nothing uses. Nothing needs it: a sharing option of the creating command most likely held an empty variable twice, which leaves only the colon (inferred). It has no access to CUDA: PyTorch and OpenCV in it report no such device.
<!-- END GENERATED -->

</details>

<details>
<summary>Account, names, devices and variables given when it was made</summary>

No language is among the variables: `LANG` and `LC_ALL` do not exist in a shell of the container (measured). `XAUTHORITY` was given, but with an empty value.

<!-- BEGIN GENERATED table file=data/software/containers.yaml columns=name,first_account,host_name,terminal,devices,device_rule,environment notes=no -->
| Name | First program runs as | Host name | Terminal | Devices | Device rule | Variables |
|---|---|---|---|---|---|---|
| rospider | root, in the folder /; the image names no account, folder, entry point or variable | ubuntu | a terminal, and an input that stays open | /dev/snd | a *:* rmw | DISPLAY=:0; LIBGL_ALWAYS_SOFTWARE=1; PULSE_SERVER=unix:/run/user/1000/pulse/native; XAUTHORITY= (empty) |
<!-- END GENERATED -->

</details>

<details>
<summary>Time lost against the computer's own system, by the best and by the median of 15 runs</summary>

[What the container costs](#what-the-container-costs) tells what was timed and what follows from it.

<!-- BEGIN GENERATED table file=data/software/containers.yaml columns=name,cost,known_by notes=no -->
| Name | Slower than on the computer itself | Known by |
|---|---|---|
| rospider | computing 3 and 6 percent; calls of the kernel 0 and 3 percent; copying memory 3 and 5 percent; first use of a memory page 41 and 45 percent; a message of 1 KB to another process and back 22 and 34 percent (measured) | measured |
<!-- END GENERATED -->

</details>

<details>
<summary>Limits, and the settings left as Docker has them by itself</summary>

<!-- BEGIN GENERATED table file=data/software/containers.yaml columns=name,limits,other_settings,created_by notes=no -->
| Name | Limits | Other settings | Created by |
|---|---|---|---|
| rospider | None on memory and processors. Shared memory: Docker's record says 64 MB, but that has no effect here, because the shared folder /dev brings the computer's own /dev/shm with it. (inferred) | Log driver json-file without a size limit; private IPC; own process numbers; no health check, labels, extra groups, extra hosts, DNS servers, resource limits, added or removed capabilities. The record also has the entry label=disable, which Docker adds to every privileged container by itself. | unknown (ask Hiwonder) |
<!-- END GENERATED -->

</details>

### Off the shelf or custom

If you replace a part, this table tells which can be had elsewhere. [Docker](../overview/references.md#docker-engine-release-notes) is off the shelf. The image is
[the maker's own build](#what-the-maker-added), so a replacement has to be built, as [fill the container](../rebuild/commissioning-container.md) describes.

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,made_by,model,origin,public_design,known_by where=page:software/container.md -->
| Name | Made by | Model | Origin | Source or design public | Known by |
|---|---|---|---|---|---|
| Docker | Docker, packaged by Canonical | 20.10.21 | off the shelf | yes | measured |
| Docker container `rospider` | Hiwonder | image tagged `ros:humble`, created 2024-04-17 | custom (Hiwonder) | no | measured |

- **Docker container `rospider`:** The image carries the name of the official ROS image but is the maker's own build.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

**Next:** [scripts](scripts.md) shows what reaches into the container from the computer, and [the maker's workspace](ros2-workspace.md) what the programs in it are.

## Open questions

The gap that matters most is that nobody has tested a copy of the container, so treat the one on your robot as the only one. Whether every ROSpider carries the same
container is not known either.

<!-- BEGIN GENERATED unknowns files=data/software/containers.yaml -->
**Ask Hiwonder** (1)

- `data/software/containers.yaml` rospider, created by: Docker does not keep the command; the settings of this record are what it led to
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **What survives:** make a second container from the image under another name, without network and devices, list `/home/ubuntu/ros2_ws/src` in it and remove it again. It shows whether the image alone lacks the robot's programs, as inferred here.
- TODO(robot-on): **What survives:** save the container with `docker export` to a drive with 20 GB free, and enter the time, the size and the check.
- TODO(robot-on): **Python packages:** as root in the container, print the versions of `numpy` and `cv2`; expected are 2.2.6 and 4.12.0.
- TODO(robot-on): **Packages:** run RTAB-Map once with the owner watching and the robot on a stand with its feet clear, because its launch file moves legs and arm at once; copy the old map `/home/ubuntu/.ros/rtabmap.db` first, because mapping deletes it. Its message package is at 0.21.4 while the program is at 0.22.1; whether that causes faults is not known.
- TODO(ask-maker): **What the maker added:** whether every ROSpider carries the same image and container, and the command with which the container was made.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Ubuntu 22.04 release notes](https://documentation.ubuntu.com/release-notes/22.04/) ([details](../overview/references.md#canonical-ubuntu-22-04-release-notes))
- [Docker Engine 20.10 release notes](https://docs.docker.com/engine/release-notes/20.10/) ([details](../overview/references.md#docker-engine-release-notes))
- [Docker daemon manual](https://docs.docker.com/reference/cli/dockerd/) ([details](../overview/references.md#docker-daemon-documentation))
- [docker image import](https://docs.docker.com/reference/cli/docker/image/import/) ([details](../overview/references.md#docker-image-import-documentation))
- [Official ROS image](https://hub.docker.com/_/ros) ([details](../overview/references.md#docker-hub-ros-image))
- [Recipe of the official ROS image, 2024](https://github.com/osrf/docker_images/tree/27cc0b68263bbbb10bb58dd814efc0a6b0a01ec7/ros/humble/ubuntu/jammy) ([details](../overview/references.md#osrf-ros-humble-dockerfile-2024))
- [Docker Engine source](https://github.com/moby/moby/tree/v20.10.21) ([details](../overview/references.md#moby-docker-engine-source)): section "daemon/oci_linux.go, WithMounts"
- [ROS 2 Humble documentation](https://github.com/ros2/ros2_documentation/tree/humble) ([details](../overview/references.md#ros2-humble-documentation))
- [OpenCV package record](https://pypi.org/project/opencv-contrib-python/) ([details](../overview/references.md#opencv-contrib-python-package-record))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
