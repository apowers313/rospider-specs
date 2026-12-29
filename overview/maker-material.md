<!--
title: The maker's material
description: "Where the maker's manuals, downloads and code are -- what each place holds, what this spec took from it, what is broken or misleading there, and what the maker does not publish."
part: overview
status: draft
order: 9
group: For looking things up and contributing
-->
# The maker's material

The maker's material teaches you to use the robot and shows you how it is built. Hiwonder, the maker, publishes a manual, a
folder of downloads and the source code of most of the robot's programs. The makers of the camera, the lidar and
the chips add documents of their own, and much of this spec rests on all of these. But the material lies in several places, some things are not public at all, and some of it was made for other boards
and robots of the maker. So before you load a file or wire by a drawing, make sure that it was made for the ROSpider.

What this page rests on: the places named here were opened and their files read on 2026-12-28 and 2026-12-29, except what is listed under
[Not fetched, and why](#not-fetched-and-why). None of the maker's programs was run for this page and no firmware was
written to a board. The maker can change everything at any time. Each link leads to an entry on [references](references.md),
which gives the address, the edition read and its terms.

Several of these places offer firmware, the program inside a board. One hazard therefore holds for the whole page:

<!-- BEGIN GENERATED hazards id=flashing-control-board form=short -->
- HAZARD: Do not write firmware to the control board, not even the file that the maker publishes for the ROSpider. ([full text](../hardware/control-board.md#firmware-start-up-mode-and-recovery))
<!-- END GENERATED -->

## How the places hang together

Most of the maker's material is reached from four places: the manual, GitHub, a folder about the servos and a forum. The drawing shows what each one leads to.
Look at the two dashed arrows. One link leads to lessons about another board, and the other is called "Source Code" but holds none.

```mermaid
flowchart LR
  maker["Hiwonder<br>publishes"] --> manual["Manual<br>on the web"]
  maker --> github["GitHub"]
  maker --> servo["Servo folder:<br>manuals, protocol,<br>3-D models"]
  maker --> forum["Forum:<br>answers"]
  manual -- "appendix" --> folder["Download<br>folder"]
  manual -- "appendix" --> circuit["Schematic of the<br>control board"]
  manual -- "appendix: ask by email" --> image["System image,<br>not public"]
  manual -. "chapter 11" .-> voice["Voice box firmware,<br>no source"]
  folder --> own["PDF manual, guides,<br>simulation, phone and<br>PC programs, firmware file"]
  folder -. "Basic Courses" .-> sister["Lessons on another<br>control board"]
  github --> code["Source of most of the<br>robot's programs"]
  github --> text["Text of the manual,<br>with history"]
```

Follow one search. You want to know how the control board works, which drives the servos, the motors in the robot's joints. You begin in
[Hiwonder's manual](references.md#maker-manual), which explains how to use the robot. Its appendix leads to the
[schematic](references.md#maker-schematic) of the board, the drawing of its circuits. It also leads to
[Hiwonder's download folder](references.md#maker-download-folder). There you find the board's
[firmware file](references.md#maker-control-board-firmware), but no source for it.

The same folder links to a large set of lessons with source code for a "ROS Robot Controller". They explain
such a board in detail, but it is not the one in your robot. You also want the other side, the robot's programs that talk to the board from the computer. They use
ROS 2, the software through which the robot's programs find and talk to each other ([ROS 2 basics](../api/ros2-basics.md)). Their source is in neither the manual nor the folder. It is in
[Hiwonder's code](references.md#maker-code) on GitHub.

What is in none of these places you can only ask for: the system image, a file with everything on the computer's memory card, by
email, and other things on the [forum](references.md#maker-forum).

This has three consequences:

- One question often needs two or three of the places, so start with the table below and not with the folder.
- A file that you reached through the ROSpider's folder is not for that reason a file for the ROSpider.
- The manual on the web has no fixed edition. To point at one exact text, use the
  [source of the manual](references.md#maker-manual-source), which keeps its history.

How this is known: the links were followed and the folders opened. That the image is sent on request is Hiwonder's document.

## Where to find what

Most questions do not need the whole search. If you know what you want, this table names the place that has it. For how to use the robot take the manual, for files the download folder.
Documents on the bought parts, such as the camera, are [further down](#from-the-makers-of-the-parts).

| You want | It is in |
|---|---|
| The manual, to read | [Hiwonder's manual](references.md#maker-manual): eleven chapters and an appendix on the web |
| The manual, to keep | The same chapters, except chapter 4, as PDF files in [Hiwonder's download folder](references.md#maker-download-folder), or as text files with their history in the [source of the manual](references.md#maker-manual-source) |
| The robot's ROS 2 programs | [Hiwonder's code](references.md#maker-code) on GitHub |
| The circuit of the control board | [Hiwonder's schematic](references.md#maker-schematic) |
| The program of the control board | [Hiwonder's firmware file](references.md#maker-control-board-firmware): a finished file without source, to read and not to load |
| How the control board and the computer are cabled and mounted | [Hiwonder's computer installation guide](references.md#maker-control-board-installation-guide) (page 3 for the Jetson Nano) and [Hiwonder's assembly videos](references.md#maker-assembly-videos), which show the version of the robot with another computer, a Jetson Orin |
| Outside measures of the robot | [Hiwonder's dimension drawing](references.md#maker-dimension-drawing) |
| A model of the robot for simulation | [Hiwonder's simulation package](references.md#maker-simulation-package) and its [settings file](references.md#maker-simulation-settings-file) |
| Servo manuals, servo protocol, servo 3-D models | [Hiwonder's servo folder](references.md#maker-servo-folder) |
| The phone program | [for Android](references.md#maker-android-app), [for the iPhone](references.md#maker-iphone-app) |
| The Windows program | [Hiwonder's PC program](references.md#maker-pc-program) |
| The system image of the robot | Not public. The manual's appendix says to ask the maker by email with your order number; [its notice](references.md#maker-system-image-notice) allows personal use only |
| Answers from the maker | [Hiwonder forum](references.md#maker-forum) |

The row on the system image matters before anything goes wrong. It is not in the download folder, so ask for it while the robot still
works; [storage and boot](../software/storage-and-boot.md#the-makers-system-image) says what the image replaces and what it leaves alone.

## Easy to get wrong

Finding a file is not enough, because some of the material looks as if it fits and does not. There are two kinds of trap. Some files are good, but were made for another
board, robot or servo. Others belong to the ROSpider, but a link or a setting in them is wrong.

### Made for something else

The first trap is the one that you met in the search above. The download folder links to a large [folder on a "ROS Robot Controller"](references.md#maker-rrc-tutorial-folder).
That is the maker's general-purpose control board, a relative of the ROSpider's board with other circuits. Learn from it, but never load
its firmware on a ROSpider, and check every pin against the [ROSpider's schematic](references.md#maker-schematic).
[The control board family](#the-control-board-family) below says what each part of it is good for.

The second is the code of another Hiwonder robot. You cannot exchange it for the ROSpider's, because the same command number means different things on different robots.
In the [ROSPug code](references.md#maker-rospug-source), for a robot with four legs, command 11 to the control board means walking. The ROSpider's firmware file
has no such command. So do not use another robot's board driver, the program that sends these commands, on yours.

The third is the [servo SDK on GitHub](references.md#maker-servo-sdk-source), a library for programs that move servos. It is for another servo, which speaks another protocol than the ROSpider's.
For the servos of this robot use the [servo folder](references.md#maker-servo-folder).

How this is known: the folder and the code of both robots were read, and the ROSpider's commands are from Hiwonder's firmware file.

### Links and settings that mislead

The ROSpider's own material misleads in three places too. The first is the camera course. Folder 4 of the
tutorials in the download folder holds only two Windows shortcuts, which do not open on another computer.
What they should open is public in [Hiwonder's camera course folder](references.md#maker-camera-course-folder).

The second is a link called "Source Code" in chapter 11 of the manual. It opens a
[folder with tools and firmware for the voice box](references.md#maker-wonderecho-pro-factory-firmware-folder), the device with which some kits hear spoken words. It holds no source code.
The source of the robot's programs is on [GitHub](#code-on-github).

The third is the settings file for simulation, which does not match the robot. ROS 2 programs see each other only if they use the same domain
number, the setting `ROS_DOMAIN_ID` ([explained here](../api/ros2-basics.md#settings-that-must-match)). The [published settings file](references.md#maker-simulation-settings-file) sets it to 12, but
the examined robot uses 14. So set the same number on both sides (inferred from what the setting does; not tried).

How this is known: the folders and files were opened, and the domain number 14 was read on the examined robot.

## Code on GitHub

When you want to read or change what the robot does, go to the maker's code on GitHub. It lies in several repositories, each a folder of code with its history. Start with the first row.
The others belong to other robots of the maker and help where the ROSpider's own repository leaves something out.

| Repository | Use for the ROSpider |
|---|---|
| [Hiwonder/ROSpider](references.md#maker-code) | The robot's ROS 2 workspace, the folder with all its programs, and the robot model |
| [Hiwonder/JetHexa](references.md#maker-jethexa-source) | The older six-legged robot from which the leg code comes. It is written for ROS 1 |
| [Hiwonder/ROSOrin-Pro](references.md#maker-rosorin-pro-source) | The newest edition of the control board's driver, partly for other hardware |

The programs on the examined robot differ in places from the ROSpider repository, and pages say so where it matters. So do not copy the public code over
the robot's. It would replace calibrations and bring programs that cannot start; [the ROS 2 workspace](../software/ros2-workspace.md) lists the packages that differ.

Owners have found three faults in that repository and reported them there. All three reports were open on 2026-12-29, and the repairs are not in
the code, so you have to make them yourself. Two of the faults are in the board driver (`/ros_robot_controller`), the program on the computer that talks to the control board:

- [Issue 1](references.md#maker-code-issue-1): the foot of the right middle leg is in the wrong place in the robot model
  ([what it does](../hardware/mechanical.md#the-foot-frame-of-the-right-middle-leg-is-misplaced-in-the-robot-model)).
- [Pull request 2](references.md#maker-code-pull-request-2): if the board is silent for too long early in start-up, the board driver stops receiving
  from it for good ([what it does](known-problems.md#reports-from-the-control-board-can-end-for-good-after-five-quiet-seconds)).
- [Pull request 3](references.md#maker-code-pull-request-3): a request for a servo's voltage or torque state stops the board driver, and with it
  the way to all 24 servos.

<!-- BEGIN GENERATED hazards id=servo-state-request-ends-driver form=short -->
- HAZARD: Asking through ROS for a servo's voltage or torque state ends the program that drives all 24 servos. ([full text](../api/servo-control.md#ask-a-servo-where-it-really-is))
<!-- END GENERATED -->

Other repositories of the maker that were compared are listed on [references](references.md#source-code) under source code.

How this is known: Hiwonder's code, read at the commits named in the references. The faults were reported by owners and found again in that code; none was provoked on the examined robot.
What the public code would do to the robot's copy is from the [workspace page](../software/ros2-workspace.md).

## The control board family

The code on GitHub covers only the computer's side of the talk with the control board. For the board's side the maker publishes no source, but it does publish
source for a relative of the board.

The maker sells two such relatives. One is a general-purpose board, the ROS Robot Controller (RRC), which this spec calls the sister board. The other is a smaller Lite
board. Neither is the ROSpider's board, but they share its command protocol and most of its program structure. For them the maker explains what it does
not explain for the ROSpider.

Pick a row by what you want to understand. Except for the two rows that say so, all of it is about the sister board.

| Material | What it is good for |
|---|---|
| [Serial protocol](references.md#maker-rrc-host-protocol) | The commands between computer and board, with sample packets. It leaves out the display command. |
| [Schematic, version 1.1](references.md#maker-rrc-schematic) | Comparing circuits. For version 1.2, whose motion sensor and crystal are like the ROSpider's, no drawing of its own was found. |
| [Lessons and source, version 1.1](references.md#maker-rrc-v1-1-lesson-sources) and [version 1.2](references.md#maker-rrc-v1-2-lesson-sources) | How lights, buzzer, buttons, voltage, motion sensor, servos and gamepad are programmed |
| [Firmware source, version 1.2](references.md#maker-rrc-v1-2-firmware-source) | The maker's own published source nearest to the ROSpider's firmware file |
| [Loading a program](references.md#maker-rrc-program-loading-lesson) | How firmware is written to the general board. Not tried on a ROSpider. |
| [3-D model](references.md#maker-rrc-3d-model) | Outline of the general board, not of the ROSpider's |
| [Lite board schematic](references.md#maker-rrc-lite-schematic) and [its explanation](references.md#maker-rrc-lite-schematic-explanation) | The Lite board: the drawing that resembles the ROSpider's board most closely |
| [Source of a closer relative](references.md#jacksonw1025-rrc-mini-firmware-source) | Another board of the maker's, published by someone else. It has the display task that the maker's lessons lack. |

Use this family to understand, never to load. The maker's nearest source shows why. The firmware for version 1.2 switches the servo bus, the line that all servos share, the opposite way to
the ROSpider's board. A statement about one of these boards is not yet a statement about yours;
[conventions](conventions.md#facts-from-the-control-board-family) says how this spec marks such facts, and
[control board firmware](../software/control-board-firmware.md#where-related-source-code-is) compares the sources.

How this is known: Hiwonder's documents and source code for those boards, compared with the ROSpider's schematic and firmware file.

## From the makers of the parts

The robot also holds parts that Hiwonder buys, and for their limits look at the part maker's document first. Hiwonder's page on the depth camera, for one, gives another size, range and frame rate than
the camera's manufacturer. This table names the documents for the sensors and the two processors.

| Part | Material |
|---|---|
| Depth camera | [Specification](references.md#deptrum-aurora-930-data-sheet), [driver source](references.md#deptrum-aurora-930-ros2-driver-source) and the [guide to its library](references.md#deptrum-aurora-900-sdk-guide). Hiwonder adds [an introduction](references.md#maker-aurora-930-introduction) and [a guide to the driver](references.md#maker-aurora-930-ros-guide). |
| Lidar | [Data sheet](references.md#ldrobot-ld19-data-sheet), [development manual](references.md#ldrobot-ld19-development-manual) and [driver source](references.md#ldrobot-ldlidar-ros2-source) |
| Microcontroller of the control board | [Data sheet](references.md#st-stm32f407-data-sheet) and [reference manual](references.md#st-stm32f407-reference-manual) |
| Motion sensor | [Data sheet](references.md#qst-qmi8658a-data-sheet) of the QMI8658A |
| Computer module | [Data sheet](references.md#nvidia-jetson-nano-module-data-sheet) and the [Jetson Linux developer guide](references.md#nvidia-jetson-linux-developer-guide) |

Two rows rest on a type that is not confirmed, so compare the marking on your part before you rely on its data sheet. That the lidar is an LD19 has not been checked on its label. For the motion sensor the
schematic says only QMI8658, and the exact type on the examined board has not been read. And a data sheet tells what a part can do, not how this robot sets it up.

Further chips are listed with their data sheets on the page of the board that carries them.

How this is known: the part makers' documents, except the two that Hiwonder adds for the camera; the motion sensor's name is from Hiwonder's schematic.

## Not published

Some things are in none of the places above. They were looked for and not found, though the files may exist at the maker. If you miss one of them, the second column names the
nearest thing that you can have.

| Missing | Nearest thing that is public |
|---|---|
| Design (CAD) files of the robot's body | The surface meshes in the robot model of [Hiwonder's code](references.md#maker-code) |
| Source of the control board's firmware | The [firmware file](references.md#maker-control-board-firmware) and the relatives named above |
| Board layout of the control board | Its [schematic](references.md#maker-schematic) |
| Schematic of the expansion board, the small board on the computer's pins | Photographs in [the manual of another Hiwonder product](references.md#maker-jetson-orin-nano-hardware-course) with the same kind of board |
| Source of the compiled leg and arm libraries | None; [the maker declined to release it](references.md#maker-forum-topic-542) |
| A drawing or data sheet of the robot's display | The [manual](references.md#maker-oled-module-manual) of a display module that the maker sells separately; whether it is the same part is not known |

The compiled libraries weigh most, because they calculate the joint angles of the legs and the arm, and the maker declines to give out builds for other processors. If you want to change that
part, or run it on another kind of processor, you have to write it again; [software without source](../rebuild/software-without-source.md) says how. For the body, this spec has
[drawings measured from the meshes](../rebuild/frame-and-legs.md#the-parts-and-their-drawings).

How this is known: the places above were searched; the answer on the compiled libraries is Hiwonder's document, on its forum.

## Reference

Two tables remain for looking things up: what lies in which sub-folder of the downloads, and what this spec did not read.

### The download folder, part by part

The folder is named "Jetson Nano Version". Its first sub-folder holds the lessons with their files. The other three hold programs, the terms of the system image
and the schematic. Find the file by its sub-folder; the last column tells what this spec took from it and where that stands. The robot is sold in several
[kits](as-examined.md#kits-and-computers-on-sale), which differ in voice device and camera; the table names two of them.

| Sub-folder | What it holds | What this spec took from it |
|---|---|---|
| 1. Tutorials: chapters 1 to 3 and 5 to 11 | One PDF for each of these [manual](references.md#maker-manual) chapters | Restated and cited by section or PDF page |
| 1. Tutorials, 1. ROSpider User Manual, Assembly | [Installation guide](references.md#maker-control-board-installation-guide) and a link to the [videos](references.md#maker-assembly-videos) | The guide's pictures were read; the videos were watched without sound. Both are used in [wiring](../hardware/wiring.md) |
| 1. Tutorials, 4. Monocular and Depth Camera Foundation Course | Two broken shortcuts, see [above](#links-and-settings-that-mislead) | The course was found elsewhere and read |
| 1. Tutorials, 9. Voice Control Course | For the voice box of the Advanced kit, the WonderEcho Pro: [introduction](references.md#maker-wonderecho-pro-introduction), guides to [writing](references.md#maker-wonderecho-pro-flashing-guide) and [making](references.md#maker-wonderecho-pro-firmware-guide) its firmware, an [English firmware](references.md#maker-wonderecho-pro-firmware) and its [command words](references.md#maker-wonderecho-pro-command-words) | Connection, settings and command words: [sound](../hardware/sound.md) |
| The same folder | For the Ultimate kit: a [lesson](references.md#maker-ring-microphone-lesson) and a [software package](references.md#maker-ring-microphone-package) for the six-microphone array | Connection, settings and command words: [sound](../hardware/sound.md) |
| 1. Tutorials, 10. Movelt & Gazebo Simulation | [Simulation package](references.md#maker-simulation-package), its [settings file](references.md#maker-simulation-settings-file), and a virtual machine for a PC | The robot model was measured: [mechanical](../hardware/mechanical.md) |
| 1. Tutorials, Basic Courses | General lessons on Linux, Python, OpenCV, ROS 1, ROS 2 and OpenClaw, and the link to the general-purpose control board | Nothing: the lessons looked through do not describe this robot |
| 2. Softwares, 1 and 6 | [Phone program](references.md#maker-android-app) and [PC program](references.md#maker-pc-program) | Which topics and services they use: [maker applications](../api/maker-applications.md) |
| 2. Softwares, 4. Firmware Download Tool | [Firmware file](references.md#maker-control-board-firmware) of the control board and a Windows program that writes it | The file was taken apart and read: [control board firmware](../software/control-board-firmware.md) |
| 2. Softwares, 2, 3 and 5 | Windows programs of other companies | Nothing |
| 3. System Image & Source Code | Only the [notice](references.md#maker-system-image-notice) on the terms of the image | Its terms |
| 4. Hardware Materials | [Schematic](references.md#maker-schematic) of the control board, and once more the files on the six-microphone array | The circuits: [control board](../hardware/control-board.md) |

Two rows need care. In spite of its name, sub-folder 3 holds neither an image nor source code. And the English voice box firmware knows other words than the robot's voice program
expects. With it, a spoken order would make the robot do something else than the words say (inferred; [the two lists of words](../hardware/sound.md#words-of-the-wonderecho-pro)).

The version of the robot with an Orin computer has [a manual](references.md#maker-orin-manual) and
[a download folder](references.md#maker-orin-download-folder) of its own. Both download folders give out the very same
firmware file, schematic and simulation package, so the maker offers one of each for both computers.

How this is known: the folders were opened and the files in them read, except those named in the next section.

### Not fetched, and why

Six parts of the material were left aside or read only in part. If you need one of them, do not take this spec's silence for an answer; open the original.

<details>
<summary>Six items not read, or read only in part, each with the reason</summary>

| Item | Why |
|---|---|
| Disk of the virtual machine | Large, and for a PC. Its description file was read; its ROS workspace was not looked at. |
| Windows programs of other companies, also the one that writes the firmware | Not the maker's, and not needed to describe the robot |
| Lessons on Python and OpenCV | General teaching; judged by their file names only |
| The sound of the assembly videos | The videos were watched without sound, and not every second of them: missing are 0:48 to 0:53 of video 1, all after 1:28 of video 2, and short gaps in video 3 |
| The iPhone program | Only its store entry can be read |
| Factory firmware of the voice box | Only the list of files was read |

</details>

**Next:** [open questions](open-questions.md), for what none of this material answers, or
[control board firmware](../software/control-board-firmware.md), for what was read out of the maker's firmware file. The address, edition and
terms of each document named here are on [references](references.md).

## Open questions

Two gaps can be closed by looking at published files again. The third needs the maker: until it answers, no document tells you which firmware your control board should hold or how the
expansion board is wired inside.

<details>
<summary>Still to be entered on this page</summary>

- TODO(part-document): **The download folder, part by part:** listen to the sound of the maker's wiring video, which was watched without it, and add what the speaker says about the cables to [wiring](../hardware/wiring.md).
- TODO(part-document): **Not fetched, and why:** look at the ROS workspace inside the virtual machine's disk, without starting it, and say whether its robot model differs from the public one.
- TODO(ask-maker): **Not published:** ask for the version and list of changes of the control board's firmware file, the drawing of the expansion board, and design files of the body.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>65 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](references.md#maker-code))
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position (time at bytes 1 and 2, number at byte 3, servos from byte 4)
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions get_bus_servo_state and get_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_read_position and bus_servo_read_and_unpack (and the two functions called that do not exist)
  - src/driver/ros_robot_controller_msgs/msg/BusServoState.msg
- [Hiwonder's manual](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/) ([details](references.md#maker-manual))
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](references.md#maker-schematic)): sheet 1, buttons BOOT and RST
- [Hiwonder forum](https://forum.hiwonder.com) ([details](references.md#maker-forum))
- [Source of Hiwonder's manual](https://github.com/Hiwonder-docs/ROSpider) ([details](references.md#maker-manual-source))
- [Hiwonder's download folder](https://drive.google.com/drive/folders/16146f_RCAapVrkL4OKF5-CwgUN1dSrgG?usp=sharing) ([details](references.md#maker-download-folder))
- [Issue 1 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/issues/1) ([details](references.md#maker-code-issue-1))
- [Pull request 2 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/2) ([details](references.md#maker-code-pull-request-2))
- [Pull request 3 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/3) ([details](references.md#maker-code-pull-request-3)): (open, not merged)
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](references.md#maker-control-board-firmware))
  - address 0x08008E18 (USART1)
  - address 0x080117DE (move command: time at bytes 2 and 3, number at byte 4, servos from byte 6)
- [Hiwonder's computer installation guide](https://drive.google.com/drive/folders/1HM3E9xxl7PZJHqrnvMKtVOu6GwA3-yYU#ROSpider%20Controller%20Installation%20Guide.pdf) ([details](references.md#maker-control-board-installation-guide)): page 3
- [Hiwonder's assembly videos](https://www.youtube.com/playlist?list=PLFbzd0m6AcmKRgvwlMZkxmDms8BGc_XYk) ([details](references.md#maker-assembly-videos))
- [Hiwonder's notice on the system image](https://drive.google.com/drive/folders/1QUbFZpGfYVjWeUPN7r8Nz1EgTxNAuO9s#Important%20Notice.pdf) ([details](references.md#maker-system-image-notice))
- [Hiwonder's phone program (Android)](https://drive.google.com/drive/folders/1SzHDghipgb-eiQit991knCaPnlXYtHrh#WonderNex-V1.1.3.apk) ([details](references.md#maker-android-app))
- [Hiwonder's phone program (iPhone)](https://apps.apple.com/us/app/wondernex/id6474991135) ([details](references.md#maker-iphone-app))
- [Hiwonder's PC program](https://drive.google.com/drive/folders/1bSe7b36dKtH4FgoWORtREqIzb5oGVoOl#RoSpider%20Terminal%20Setup%201.0.0.exe) ([details](references.md#maker-pc-program))
- [Hiwonder's simulation package](https://drive.google.com/drive/folders/14vpqxGBRmrJOEMnqXS1iwp8ipDndMqwE#simulations.zip) ([details](references.md#maker-simulation-package))
- [Hiwonder's published .typerc](https://drive.google.com/drive/folders/14vpqxGBRmrJOEMnqXS1iwp8ipDndMqwE#.typerc) ([details](references.md#maker-simulation-settings-file))
- [Hiwonder's six-microphone lesson](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#Voice%20Control%20Basic%20Lesson%20%28Ring%20Microphone%20Array%29.pdf) ([details](references.md#maker-ring-microphone-lesson))
- [Hiwonder's six-microphone package](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#xf_mic.zip) ([details](references.md#maker-ring-microphone-package))
- [WonderEcho Pro introduction](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#01%20Introduction%20to%20WonderEcho%20Pro.pdf) ([details](references.md#maker-wonderecho-pro-introduction))
- [WonderEcho Pro: writing its firmware](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#02%20Firmware%20Flashing.pdf) ([details](references.md#maker-wonderecho-pro-flashing-guide))
- [WonderEcho Pro: making its firmware](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#03%20Firmware%20Creation.pdf) ([details](references.md#maker-wonderecho-pro-firmware-guide))
- [WonderEcho Pro command words](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#Command%20Word%20Broadcast%20Protocol%20English%20Template.xlsx) ([details](references.md#maker-wonderecho-pro-command-words))
- [WonderEcho Pro firmware file](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#English%20firmware%20%28wake%20word%20hello%20hiwonder%29.bin) ([details](references.md#maker-wonderecho-pro-firmware))
- [WonderEcho Pro factory firmware folder](https://drive.google.com/drive/folders/1Na86By9er9Jj1_1YXz3sxAwePrIgSUcN) ([details](references.md#maker-wonderecho-pro-factory-firmware-folder))
- [Hiwonder's camera course folder](https://drive.google.com/drive/folders/170wPjYTfC_3B_QpXjIbL8LHh10Hh2qCQ) ([details](references.md#maker-camera-course-folder))
- [Hiwonder's manual for the Orin robot](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-orin-nano-version/) ([details](references.md#maker-orin-manual))
- [Hiwonder's download folder for the Orin robot](https://drive.google.com/drive/folders/1QyAc-yD6L8jeZ0Vc2YKaD2uVBy3EqQrz) ([details](references.md#maker-orin-download-folder))
- [Hiwonder's dimension drawing](https://cdn.shopify.com/s/files/1/0084/2799/5187/files/23_9e091d6f-2760-4c2a-b608-6fb70c047dba.jpg?v=1769676007) ([details](references.md#maker-dimension-drawing))
- [Hiwonder's servo folder](https://drive.google.com/drive/folders/1yaZ8iRYgWncdHPopioo7OYuHoGhrMxCi?usp=sharing) ([details](references.md#maker-servo-folder))
- [Hiwonder's servo SDK](https://github.com/Hiwonder/hiwonder-servo-sdk) ([details](references.md#maker-servo-sdk-source))
- [Hiwonder's page on the depth camera](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/1.Introduction_to_Depth_Camera.html) ([details](references.md#maker-aurora-930-introduction))
- [Hiwonder's guide to the camera driver](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/2.Configuration_and_Usage_in_ROS.html) ([details](references.md#maker-aurora-930-ros-guide))
- [Sister board: download folder](https://drive.google.com/drive/folders/1XBL2pdDXOVoiNNGgitFoBGrAt86nP8Ex) ([details](references.md#maker-rrc-tutorial-folder))
- [Sister board: schematic](https://drive.google.com/drive/folders/1TqwfYaTUUbAR0qwMXtI8T3rz0LooR8t5#Ros%20Robot%20ControllerV1.1.pdf) ([details](references.md#maker-rrc-schematic))
- [Sister board: serial protocol](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t#Lesson%2014%20RRC%20Communication%20Protocol%20with%20the%20Host%20Computer%20Analysis.pdf) ([details](references.md#maker-rrc-host-protocol))
- [Sister board: loading a program](https://drive.google.com/drive/folders/1UEWBc_WsQfAEktpN9uxKva2REhd_cugR#Lesson%203%20Project%20Compilation%20and%20Download.pdf) ([details](references.md#maker-rrc-program-loading-lesson))
- [Sister board v1.1: lessons and source](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t) ([details](references.md#maker-rrc-v1-1-lesson-sources))
- [Sister board v1.2: lessons and source](https://drive.google.com/drive/folders/18fUX7Z_yzEXgcqC1sU9rbgQgTdsgZqLz) ([details](references.md#maker-rrc-v1-2-lesson-sources))
- [Sister board v1.2: firmware source](https://drive.google.com/drive/folders/1aiteOKENV2LRGudNa0ktd-nDvCHS4nhR#RosRobotControllerM4-armclang.rar) ([details](references.md#maker-rrc-v1-2-firmware-source))
- [Sister board: 3-D model](https://drive.google.com/drive/folders/1g5qMTyI8g89oh4g0G07QECDzxdjJ-Bx-#STM32.stp) ([details](references.md#maker-rrc-3d-model))
- [Lite board: schematic](https://github.com/OPEN-SOURCE-UPIITA/C-ROS-Automodel_Car/blob/main/documentacion/RRCLite%20Schematic.pdf) ([details](references.md#maker-rrc-lite-schematic))
- [Lite board: circuits explained](https://github.com/OPEN-SOURCE-UPIITA/C-ROS-Automodel_Car/blob/main/documentacion/RRCLite%20Schematic%20Explanation.pdf) ([details](references.md#maker-rrc-lite-schematic-explanation))
- [Hiwonder's display module manual](https://wiki.hiwonder.com/projects/OLED-Display-Module/en/latest/docs/1_OLED_Display_Module_Manual.html) ([details](references.md#maker-oled-module-manual))
- [Hiwonder's expansion board course](https://github.com/Hiwonder-docs/Jetson-Orin-Nano/blob/Offical-Version/source/docs/5_Hardware_Control_Course.md) ([details](references.md#maker-jetson-orin-nano-hardware-course))
- [JetHexa code](https://github.com/Hiwonder/JetHexa) ([details](references.md#maker-jethexa-source))
- [ROSOrin Pro code](https://github.com/Hiwonder/ROSOrin-Pro/tree/orin-nano) ([details](references.md#maker-rosorin-pro-source))
- [ROSPug code](https://github.com/Hiwonder/ROSpug) ([details](references.md#maker-rospug-source))
- [Forum topic 542: closed libraries](https://forum.hiwonder.com/t/rospider-ros2-ultimate-kit-request-for-source-code-x86-64-builds-of-precompiled-modules/542) ([details](references.md#maker-forum-topic-542))
- [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([details](references.md#nvidia-jetson-nano-module-data-sheet))
- [STM32F407 data sheet](https://www.st.com/resource/en/datasheet/stm32f407vg.pdf) ([details](references.md#st-stm32f407-data-sheet))
- [STM32F407 reference manual](https://www.st.com/resource/en/reference_manual/dm00031020-stm32f405-415-stm32f407-417-stm32f427-437-and-stm32f429-439-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf) ([details](references.md#st-stm32f407-reference-manual))
- [STM32 boot mode note (AN2606)](https://www.st.com/resource/en/application_note/cd00167594-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf) ([details](references.md#st-stm32-boot-mode-application-note))
- [QMI8658A data sheet](https://www.qstcorp.com/upload/pdf/202512/13-52-25%20QMI8658A%20Datasheet%20Rev%20D.pdf) ([details](references.md#qst-qmi8658a-data-sheet))
- [LD19 development manual](https://elecrow.com/download/product/SLD06360F/LD19_Development%20Manual_V2.3.pdf) ([details](references.md#ldrobot-ld19-development-manual))
- [LD19 data sheet](https://ws.dfrobot.com.cn/Fi2C_5ICX6v1yCkN1mJls6WYbLvt) ([details](references.md#ldrobot-ld19-data-sheet))
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](references.md#ldrobot-ldlidar-ros2-source))
- [Aurora 930 specification](https://www.deptrum.com/uploads/website/2026/10/d5ca0db15257d5bbcfced93d8b3a7d96.pdf) ([details](references.md#deptrum-aurora-930-data-sheet))
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](references.md#deptrum-aurora-930-ros2-driver-source))
- [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([details](references.md#deptrum-aurora-900-sdk-guide))
- [Jetson Linux developer guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/index.html) ([details](references.md#nvidia-jetson-linux-developer-guide))
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](references.md#ros2-rclpy-source)): rclpy/rclpy/executors.py, class SingleThreadedExecutor (an error in a service's program is raised again and ends the node)
- [Community copy of the maker's Mini firmware](https://github.com/JacksonW1025/JetAuto_RCM) ([details](references.md#jacksonw1025-rrc-mini-firmware-source))
- [Reading and writing the Lite board from Linux](https://github.com/hmarthens1/rpi5-ros2-rrclite/blob/4991dc22cedf46aa15f900b19e5c4e4ce6d7d5d1/Lab_02/index.md) ([details](references.md#hmarthens1-rrc-lite-firmware-lab)): (reading protection; written for a related board)

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
