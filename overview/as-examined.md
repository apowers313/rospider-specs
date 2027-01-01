<!--
title: As examined
description: "Which robot this spec describes -- kit, computer, board revisions and software versions of the one examined unit -- and how to tell whether yours is the same."
part: overview
status: draft
order: 4
-->
# As examined

One robot stands behind every measured value in this spec: an Advanced kit with a Jetson Nano computer. The maker, Hiwonder,
sells four kits with several computers, and a value read on one unit is known for that unit only. So compare your robot with
the examined one before you rely on a value. Five short commands compare the computer and the maker's software, and they change
nothing. No command can compare the control board, which drives the servos, because it cannot report the version of its
firmware, the program inside it. The examined board probably runs another version than the one the maker publishes, so confirm
on your own robot whatever this spec says from the published one.

What this page rests on: readings of the examined robot under the maker's system on 2026-12-28 and 2026-12-29, and the maker's code,
firmware file and documents. Many readings on other pages were taken [under another system](#readings-under-another-system).
The printed text on the control board and on the board under the computer module has not been read yet, and no second robot was compared. Which value was measured and which was only read somewhere is marked beside each one; [conventions](conventions.md)
explains the marks.

## How a robot shows which one it is

The robot does not name its own kit. So you ask one part after another, "which version are you?". The drawing shows the way that
question takes from your login on the computer, and the two boards, drawn dashed, that give no answer you can trust.

```mermaid
flowchart LR
  you[Your login] -- commands --> host["Computer<br/>Jetson Nano,<br/>Ubuntu 18.04"]
  host -- "docker exec" --> box["Container<br/>ROS 2, maker's<br/>software V1.1.0"]
  host -- "USB" --> camera["Depth camera<br/>Aurora 930"]
  host -. "no such request" .-> board["Control board<br/>version not known"]
  host -. "no sure answer" .-> carrier["Carrier board<br/>maker not known"]
  classDef silent stroke-dasharray: 6 4,stroke-width:3px
  class board,carrier silent
```

The question starts at the [computer](../hardware/computer.md). Its module, a small board with processor and memory, gives its own type.
Its system, Ubuntu, gives three versions: its release, its kernel, and the release of L4T, NVIDIA's kernel and drivers for this module. The
module sits on a second board, the carrier board, which gives it its sockets. The system does name a carrier board, but only the
one that the software was built for. So that answer does not tell which board you have.

From the computer the question goes on into [the container](../software/container.md), a closed-off second Linux system. It holds
ROS 2, through which the robot's programs exchange messages, and the maker's programs. A settings file there, `.typerc`, holds the version of
the maker's software.

Two more parts hang on the computer's USB. The depth camera gives its name. The [control board](../hardware/control-board.md) talks to the
computer too, but nothing can ask it for a version, so there the question ends.

This has three consequences:

- The computer, the container and the camera can be compared by commands, without opening the robot.
- The container matters more than the image, the template it was made from. Most of what makes this robot a ROSpider was written into the
  container afterwards, so an equal image does not prove an equal robot.
- For the carrier board and the revision of the control board you need the text printed on them. For the control board's firmware no check is known.

How this is known: measured on 2026-12-29, except that the control board cannot be asked, which is from
[Hiwonder's code](references.md#maker-code). The [complete table](#reference) gives the mark of each answer.

## The examined robot

Asked in this way, the examined robot gave the answers below. Look for the part that your question depends on, and compare that row first.
The command for each row is in the [complete table](#reference).

<!-- BEGIN GENERATED table file=data/as-examined.yaml columns=item,value notes=no -->
| Item | Value |
|---|---|
| Kit | Advanced kit, Jetson Nano version |
| Computer module | NVIDIA Jetson Nano with 4 GB of memory and built-in storage, P3448-0002 (reports "NVIDIA Jetson Nano Developer Kit") |
| Carrier board under the computer module | unknown (photograph it during the teardown) |
| Operating system of the computer | Ubuntu 18.04.6 with NVIDIA L4T R32.7.6 |
| Kernel of the computer | 4.9.337-tegra, built 2024-06-11 |
| Docker | 20.10.21 |
| Image that the container was made from | tagged `ros:humble`, created 2024-04-17, 14.7 GB; ID begins with 5b15648ab662 |
| Container | `rospider`, created 2024-04-18; 4.95 GB written in it since |
| Operating system in the container | Ubuntu 22.04.4 |
| ROS distribution in the container | ROS 2 Humble, base package 0.10.0 built 2024-05-22 |
| Version of the maker's software | V1.1.0, App_ROS2_1.0, 2026-02-06 |
| Files of the maker's workspace compared with its public code | More than 600 equal, more than 100 different; some only in the public code, some only on the robot |
| Control board revision | unknown (photograph it during the teardown) |
| Control board firmware version | unknown (ask Hiwonder) |
| Depth camera | Aurora 930, firmware 2.0.8, USB 3251:1930 |
<!-- END GENERATED -->

Two rows matter most to a programmer. One is the version of the maker's software, because the names and settings in this spec were read from
that version. The other is the comparison of the maker's workspace, the folder with the source of its programs, with the code that the maker publishes. It says how
far you may read the public code in place of the robot's own. All files under `src/driver` and `src/interfaces` are equal, so the
programs that move the robot are the public ones. For everything else, read the file on the robot, because it may differ;
[the maker's workspace](../software/ros2-workspace.md) says where.

The examined unit is not in every point as shipped: its owner updated some packages, changed the container's package sources and switched
off some services.

How this is known: measured, except the kit, which is inferred from the order, the computer and the camera. The comparison of files is
by checksum; nine large files were compared by size only.

## Compare your robot

Five of these answers are quick to get from your own robot. Do this once before you use exact names or numbers from this spec, and again after you
update the maker's software.

The robot must be switched on, with its container running. If it is still off, read [start-up](../software/startup.md) first, because the joints
move by themselves during the start. Then log in to the computer over SSH ([how](../software/network.md#connect-to-the-robot)) and
type all five lines there. The last one looks into the running container from outside. The lines only read, so there is nothing to undo. These
exact lines are not recorded as run; the examined robot was asked for the same facts with somewhat different commands.

```sh
cat /proc/device-tree/model; echo
grep '^VERSION=' /etc/os-release
head -1 /etc/nv_tegra_release
uname -r
docker exec rospider grep VERSION /home/ubuntu/ros2_ws/.typerc
```

Compare the answers with these, line by line. The words around a value may look different; the value counts.

| Line | What it asks for | The examined robot has | If yours differs, treat as unconfirmed |
|---|---|---|---|
| 1 | Name of the computer | NVIDIA Jetson Nano Developer Kit | [computer](../hardware/computer.md) |
| 2 | Release of Ubuntu | 18.04.6 | [operating system](../software/operating-system.md) |
| 3 | Release of L4T | R32, revision 7.6 | [operating system](../software/operating-system.md) |
| 4 | Kernel | 4.9.337-tegra | [operating system](../software/operating-system.md) |
| 5 | Version of the maker's software | V1.1.0, App_ROS2_1.0, 2026-02-06 | [the maker's workspace](../software/ros2-workspace.md) and the [programming interfaces](../api/README.md) |

In line 5 compare the date as well as the number, because one number can stand for two dates. The settings file that the maker publishes for its
simulation computer says V1.1.0 too, but is dated 2025-11-25. If line 5 gives an error because the container is not running, see
[recover from a fault](../software/operations.md#recover-from-a-fault).

Five equal answers do not cover the whole robot. The depth camera has a command of its own in the [complete table](#reference), and the
carrier board and the control board stay open.

No difference in another unit has been recorded yet. If yours differs, [CONTRIBUTING](../CONTRIBUTING.md) says how to
report it.

How this is known: the answers are measured (2026-12-29); the date of the published settings file is from the maker's file.

## The control board's firmware cannot be compared

The five commands leave out the control board, because it cannot be asked for a version. The maker's driver on the computer has no
such command. The [firmware file](references.md#maker-control-board-firmware) that the maker publishes for this board has none either, and
it states no version. The program on the examined board was not read out.

The behavior of the examined board does give a clue: its program is probably not the published one (inferred). On 2026-12-28
the board answered a request for hobby servos, which are servos steered by pulse width, although the file has no code for that. It also
carries out move commands whose bytes the file would misread. The full comparison is in
[the published file and the examined board](../software/control-board-firmware.md#the-published-file-and-the-examined-board).

So what this spec says from the firmware file holds for the published file. Confirm it on your robot before you build on it.

If you study the published file yourself, you can check that you downloaded the one that was read for this spec. Run this on your own computer, not on the
robot, in the folder that holds the file:

```sh
sha256sum ROSpiderControllerM4.hex
```

The result should begin with d5cac1d133d9; the whole fingerprint is in the [file's entry](references.md#maker-control-board-firmware). An equal
result says that you hold the same file. It does not say that your board runs it.

How this is known: Hiwonder's code and Hiwonder's firmware file; the board's answers are measured, the conclusion is inferred.

## Kits and computers on sale

The commands above tell the computer and the software, but not the kit. If you do not know which kit you have, or have not bought one yet, look at what is
fitted: the kits differ in camera and voice hardware. All but the Starter have the depth camera, and only the Advanced and the Ultimate have a voice device.

| Kit | Camera | Voice hardware | Examined |
|---|---|---|---|
| Starter | single-lens color camera | none | no |
| Standard | Aurora930 Pro depth camera | none | no |
| Advanced | Aurora930 Pro depth camera | WonderEcho Pro voice box | yes |
| Ultimate | Aurora930 Pro depth camera | six-microphone array | no |

With a Starter kit, therefore, the page on the [depth camera](../hardware/depth-camera.md) does not describe your camera. What is in the box of each
kit is on [components](../hardware/components.md).

The computer is a separate choice. Every kit is offered with each of these:

| Computer | Memory | Examined |
|---|---|---|
| none (the robot without a computer) | does not apply | no |
| Raspberry Pi 5 | 8 GB | no |
| Jetson Nano | 4 GB | yes |
| Jetson Orin Nano Super | 8 GB | no |
| Jetson Orin NX Super | 8 GB or 16 GB | no |

With any other computer than the Jetson Nano, treat everything about the computer, its system and the software on it as unconfirmed.

How this is known: Hiwonder's document, for the kits the [manual, chapter 1](references.md#maker-manual-chapter-1) sections 1.1.1
and 1.1.2, for the computers the [product page](references.md#maker-product-page).

## State of the robot during readings

Even on the same kit, a value you read can differ from this spec because the robot was in another state. The examined robot was read from 2026-12-28 to
2026-12-31. The table gives the main readings of those days; each capture states its own conditions, which can differ. On the first day the
computer first ran alone, on a wall outlet and then on a power bank, on which its memories were copied; later the robot ran on its battery and walked. On the second its computer had a wall supply, the battery fed neither the control board nor the servos, and the robot did not
move. On the last two days the maker's system did not run at all.

| | 2026-12-28 | 2026-12-29 | 2026-12-30 and 2026-12-31 |
|---|---|---|---|
| Computer | at first on a supply of its own, also for the copy of its memories; then on the robot's battery | on its own wall supply | on the robot's battery, or on a wall supply |
| Control board | at first on USB power only; then on battery power | on USB power only; it reported 3.41 to 3.48 V, and from the evening on it sent [nothing at all](../hardware/power.md#with-the-power-switch-off-the-control-board-can-send-nothing-at-all) | on battery power; it sent nothing while it had only USB power |
| Servos | at first not fed by the battery; then powered | not fed by the battery | powered only while the robot ran on its battery |
| The maker's programs | running, except for the copy of the memories and the direct readings of the control board | running as started at power-on | not running; [another system](#readings-under-another-system) |
| What was read | servos, motion sensor, battery, camera, lidar, topic rates, and three walks | the computer's hardware and system, the container, and every ROS 2 node, topic, service and parameter | servos and joint ranges, control board, motion sensor, battery, camera, lidar, the computer's hardware, and walks on tiles and carpet |

Do not use the readings of the second day for the servo states, the motion sensor (it sent nothing) or the battery voltage. The 3.41 to 3.48 V are
not a battery voltage: they are what reached the board's supply line from the USB cable, the board's only supply that day. How they got there is inferred, on
[power](../hardware/power.md).

Only what was read on the robot itself is called "measured" in this spec. The rest comes from the maker's code, its firmware file, its schematic
and documents, and from the part makers' documents, all of which were read without the robot.

You can check much of this yourself, because the [evidence index](../evidence/README.md) lists every published capture by date. The data files behind the
tables point to the source of each fact: a pointer that begins with `robot:` names a file on the robot, and one that begins with `pending:` names a reading
that is not published yet. Serial numbers, network addresses and other values that identify the unit or its owner are left out of this spec on purpose.

How this is known: measured. The state of the robot is written in each published capture.

## Readings under another system

Most of the later readings say that the computer ran "another system than the maker's". It was a newer Linux, started from a second memory
card. None of the maker's programs ran under it. Where a reading needed the control board, another program than the maker's held the board's serial port.
Some readings of 2026-12-29 were taken in this way too, with the second card in a USB reader.

What you may conclude from such a reading depends on what the fact is about:

- **A part:** a joint's range, a battery voltage, a packet or the time the control board needs for an answer holds whichever system runs.
- **The maker's programs:** what they do is never taken from such a reading.
- **Part and program together:** how far a walk leads, how warm a servo gets or how fast the radio answers also depends on the program or driver in
  use. Such a value can be different under the maker's system.

The maker's card was taken out of its slot before the readings of 2026-12-30 and kept aside (reported by its owner; nothing has read the
card since). So this spec describes the maker's software as it was read on 2026-12-28 and 2026-12-29. Nobody has yet recorded a start from that card since. How to
use a second card yourself is on [storage and boot](../software/storage-and-boot.md#start-another-system-from-a-second-card).

How this is known: measured; the captures in the [evidence index](../evidence/README.md) name the system. The change of cards is in
[the reading of 2026-12-30](../evidence/2026-12-30-start-from-another-card/README.md).

## Reference

This is the complete record of the examined robot, with the command, label or document that shows each value on yours. Commands "on the
computer" are typed after the SSH login, commands "in the container" in
[a shell of the container](../software/container.md#getting-a-shell-with-ros-ready).

<details>
<summary>All 15 identifying facts, with how to check yours and how each is known</summary>

<!-- BEGIN GENERATED table file=data/as-examined.yaml columns=item,value,how_to_check,known_by -->
| Item | Value | How to check yours | Known by |
|---|---|---|---|
| Kit | Advanced kit, Jetson Nano version | Your order; the kits differ in voice hardware and camera. | inferred |
| Computer module | NVIDIA Jetson Nano with 4 GB of memory and built-in storage, P3448-0002 (reports "NVIDIA Jetson Nano Developer Kit") | `cat /proc/device-tree/model; echo; tr '\0' ' ' < /proc/device-tree/compatible` on the computer; look for p3448-0002 | measured |
| Carrier board under the computer module | unknown (photograph it during the teardown) | Read the printed text on the board. `lsblk` showing both mmcblk0 (built-in storage) and mmcblk1 (memory card) speaks against NVIDIA's own board. | unknown |
| Operating system of the computer | Ubuntu 18.04.6 with NVIDIA L4T R32.7.6 | `cat /etc/os-release; head -1 /etc/nv_tegra_release` on the computer | measured |
| Kernel of the computer | 4.9.337-tegra, built 2024-06-11 | `uname -a` on the computer | measured |
| Docker | 20.10.21 | `docker --version` on the computer | measured |
| Image that the container was made from | tagged `ros:humble`, created 2024-04-17, 14.7 GB; ID begins with 5b15648ab662 | `docker image inspect ros:humble --format "{{.Id}} {{.Created}} {{.Size}}"` on the computer | measured |
| Container | `rospider`, created 2024-04-18; 4.95 GB written in it since | `docker ps -a -s` and `docker inspect rospider --format "{{.Created}}"` on the computer | measured |
| Operating system in the container | Ubuntu 22.04.4 | `cat /etc/os-release` in the container | measured |
| ROS distribution in the container | ROS 2 Humble, base package 0.10.0 built 2024-05-22 | `dpkg -l ros-humble-ros-base` in the container | measured |
| Version of the maker's software | V1.1.0, App_ROS2_1.0, 2026-02-06 | `grep VERSION= ~/ros2_ws/.typerc` in the container | measured |
| Files of the maker's workspace compared with its public code | More than 600 equal, more than 100 different; some only in the public code, some only on the robot | In the container: `cd ~/ros2_ws/src && find . -type f -exec sha256sum {} +`, compared with the same list made in the folder src of the public code at the commit named in the references | measured |
| Control board revision | unknown (photograph it during the teardown) | Read the printed text on the board. | unknown |
| Control board firmware version | unknown (ask Hiwonder) | Not known. For comparison only: the file that the maker publishes, ROSpiderControllerM4.hex, has 295853 bytes and a sha256 that begins with d5cac1d133d9 (`sha256sum ROSpiderControllerM4.hex`). | unknown |
| Depth camera | Aurora 930, firmware 2.0.8, USB 3251:1930 | `lsusb -d 3251:1930 -v \| grep iProduct` on the computer; the camera program prints the firmware version when it starts | measured |

- **Kit:** The kit is the name under which the owner bought the robot; no photograph of the packing list is kept here. Reasoning: The robot itself does not name its kit. Its computer is a 4 GB Jetson Nano and it has the depth camera, which all kits but the Starter have; both fit what the owner bought.
- **Computer module:** The name that the system reports does not tell which carrier board is under the module.
- **Operating system of the computer:** The examined unit is not in every point as shipped: its owner updated some packages, changed the container's package sources and switched off some services.
- **Image that the container was made from:** The maker's own image, not the public one of the same name. The size in bytes is 14728055732.
- **Container:** Most of what makes this robot a ROSpider is in those 4.95 GB and not in the image. The number grows as the robot is used.
- **Version of the maker's software:** The settings file that the maker publishes for the simulation computer says V1.1.0 too, but is dated 2025-11-25.
- **Files of the maker's workspace compared with its public code:** All files under src/driver and src/interfaces are equal, so the programs that move the robot are the public ones. Large files were left out of the comparison by content: nine files that both sides have are known only to have the same size.
- **Control board firmware version:** The examined board probably runs another version than the published file: on 2026-12-28 it answered requests about hobby servos, for which that file has no code (inferred).
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

**Next:** [known problems](known-problems.md) tells what does not work as expected on a robot like this one;
[conventions](conventions.md) explains the words that say how far you may trust a value.

## Open questions

What is missing about the examined robot's identity concerns two boards, the carrier board and the control board. Until the carrier board's name is read, do not rely on NVIDIA's drawings of its own board. Until the control board's
revision and firmware are known, the maker's schematic and firmware file describe a board that may differ from yours.

<details>
<summary>What is not known about the carrier board and the control board</summary>

<!-- BEGIN GENERATED unknowns files=data/as-examined.yaml -->
**Photograph it during the teardown** (4)

- `data/as-examined.yaml` computer-carrier, control-board-revision: the whole record
- `data/as-examined.yaml` computer-carrier, value: printed name and revision; the system names NVIDIA's P3449-0000 revision B00, but that is only what the software was built for
- `data/as-examined.yaml` control-board-revision, value: the text printed on the board; the public schematic is V1.0

**Ask Hiwonder** (2)

- `data/as-examined.yaml` control-board-firmware: The examined board probably runs another version than the published file: on 2026-12-28 it answered requests about hobby servos, for which that file has no code (inferred).
- `data/as-examined.yaml` control-board-firmware, value: the program on the board was not read out; the maker's driver has no request for a version, and the published file holds no version text
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(saved-files): **State of the robot during readings:** clean and publish the rest of the reading of 2026-12-28, then replace the pointers that begin with `pending:`.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](references.md#maker-code)): src
- [Hiwonder's product page](https://www.hiwonder.com/products/rospider) ([details](references.md#maker-product-page))
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](references.md#maker-manual-chapter-1))
  - sections 1.1.1 and 1.1.2
  - section 1.1.2
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](references.md#maker-control-board-firmware))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
