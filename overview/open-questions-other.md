<!--
title: Open questions to look up or ask
description: "What to look up in documents or ask the maker -- also what cannot be found without special equipment."
part: overview
status: draft
order: 14
group: For looking things up and contributing
-->
# Open questions to look up or ask

Some gaps in what is known about the robot can be closed at a desk, with a document or with an answer from Hiwonder, the maker. Three of
them matter most to an owner: how much load a servo carries for long, how much current the control board may pass on to the servos and to added
parts, and which firmware, the program inside that board, belongs in it. Do not guess the answers. A wrong load or current can overload a part, and the
wrong firmware can leave the robot without control of its servos. A few other questions will probably stay open, because their answers lie
inside sealed parts or compiled programs. All other gaps are on the lists that [open questions](open-questions.md) leads to.

The three lists on this page are collected by the build script of this documentation, `tools/build.py`, from the values marked unknown in the data
files and the open points noted on the pages. A line says that the answer is missing here, not that no answer exists anywhere.

## How a question leaves its list

A question leaves its list when somebody enters the answer with its evidence; [open questions](open-questions.md#how-a-gap-gets-closed) draws
and tells that way in full. Here the answer comes from a document or from a reply. Take the load that the HTS-20H, one of the robot's three
servo models, may carry for long. No document states it. So the [Hiwonder list](#what-only-hiwonder-can-answer) has a line that names the
data file `data/hardware/servo-models.yaml`, the entry `hts-20h` and the field for the rated torque, the load for lasting work. After these the
line says what is known so far. Once Hiwonder's answer stands in that field, the
[table of the servo models](../hardware/servos.md#more-about-each-model) shows it and the line is gone.

Other lines begin with a page. They come from a note at the end of that page, and bold words name the section that waits for the answer.
Delete such a note by hand once the answer is on the page, because the build script cannot tell when it is answered.

One thing follows for anybody who asks. An answer needs evidence that a reader can open, so a public reply in the
[Hiwonder forum](references.md#maker-forum) serves better than a private letter. Contributing explains
[how to enter a value](../CONTRIBUTING.md#adding-a-fact) and
[how to cite the document or reply behind it](../CONTRIBUTING.md#adding-and-citing-a-reference).

## What to look up in documents

Of the two ways, try the documents first, because there you need not wait for a reply. The questions are of two kinds. Many ask for a document
that was not found or could not be opened, such as the data sheets of single chips on the boards. NVIDIA, which makes the computer module, asks
for a login before it hands out several of its guides, so copies that open without one are wanted. The other questions ask you to go
through material that is already known, for example to listen to the sound of the maker's wiring video.

One question matters before you attach a part of your own to the computer, the Jetson Nano. Its [40-pin header](../hardware/computer.md#the-40-pin-header), a double row of pins,
has pins that carry 3.3 V and 5 V. How much current they may give was not found, so do not count on them to supply the part.

The list names data files first and pages after them. To work on one part of the robot, look for the page about it.

<details>
<summary>All questions for documents, about 40, by data file and page</summary>

<!-- BEGIN GENERATED unknowns files=all todos=all how=part-document -->
**Look it up in the part maker's documents** (41)

- `data/api/parameters.yaml` imu-filter-mag-bias-x, imu-filter-mag-bias-y, imu-filter-mag-bias-z, unit: the unit of the magnetic field messages that the filter takes
- `data/components.yaml` memory-card, references
- `data/hardware/bus-devices.yaml` computer-power-management, computer-power-monitor, address set by
- `data/hardware/buses.yaml` computer-i2c-2, computer-i2c-3, computer-i2c-4, computer-i2c-5, computer-i2c-6, controller port: the processor's reference manual
- `data/hardware/buses.yaml` computer-serial-console, computer-serial-ttyths2, computer-spi-0, computer-spi-1, controller port
- `data/hardware/chips.yaml` control-board-buzzer-transistor, control-board-boot-transistor, control-board-reset-transistor, control-board-5v-converter-diode, control-board-crystal, references
- `data/software/settings.yaml` nvpmodel-conf, value if missing
- [api/lidar-serial-protocol.md](../api/lidar-serial-protocol.md): if the possible models differ in their packets, enter each difference with the model it applies to.
- [hardware/computer.md](../hardware/computer.md): **The 40-pin header:** find how much current the 3.3 V and 5 V pins may give to added parts. NVIDIA's carrier board specification, which could not be opened, may say it for its own board.
- [hardware/computer.md](../hardware/computer.md): **Limits and known problems:** enter the newest system release that the module's manufacturer offers for it.
- [hardware/sound.md](../hardware/sound.md): **Specified performance:** look for the document of the microphones themselves and enter frequency range, sensitivity and noise.
- [overview/maker-material.md](maker-material.md): **The download folder, part by part:** listen to the sound of the maker's wiring video, which was watched without it, and add what the speaker says about the cables to wiring.
- [overview/maker-material.md](maker-material.md): **Not fetched, and why:** look at the ROS workspace inside the virtual machine's disk, without starting it, and say whether its robot model differs from the public one.
- [overview/references.md](references.md): **Computer:** find copies that open without a login: NVIDIA's product design guide (DG_09502), thermal design guide, reference carrier board schematics, pin table and Tegra X1 reference manual (DP-07225), and version 1.2 of the module's data sheet.
- [overview/references.md](references.md): **Computer:** find the Cortex-A57 reference manual (DDI 0488) and the data sheets of the MAX77620, RTL8822CE, RTL8119I and RTS5411. Of the RTS5411, only a distributor's copy for the T variant turned up.
- [overview/references.md](references.md): **Control board:** open the QMI8658C data sheet at QST once more, read the marking on the chip, and keep the sheet that fits (A or C).
- [overview/references.md](references.md): **Control board:** find data sheets for the 74HC126D (Nexperia), the SMBJ3.3A, the power switch SK22F12/G5, and the generic SS54, S8050 and S8550.
- [overview/references.md](references.md): **Lidar and camera:** find the manufacturers' own copies of the LD19 and STL-19P documents, and a public source of the Aurora 930 driver.
- [overview/references.md](references.md): **Sound and gamepad:** open Hiwonder's shop pages for the six-microphone array and the wireless handle, and look for a hardware manual of the array.
- [overview/references.md](references.md): **Code:** settle where these come from and enter them: apriltag, Cyclone DDS and the OpenAI client for Python. The origins of async_web_server_cpp and apriltag_ros are settled; the ROS 2 version of imu_calib has no public home.
- [overview/references.md](references.md): **Code:** find out which edition of NoMachine is installed, then enter its license.
- [overview/references.md](references.md): **Forum and servo bus:** read forum topics 263 (wake word), 344 (battery) and 879 (use of the manual's graphics), the older LewanSoul edition of the servo protocol, and the library PyLX-16A.
- [software/operating-system.md](../software/operating-system.md): **Kernel and device support:** say which topic of NVIDIA's developer guide holds the build instructions for this kernel.
- [software/operations.md](../software/operations.md): **Recover from a fault:** how the start-up code in the computer's built-in memory is written again, from NVIDIA's developer guide.
- [software/storage-and-boot.md](../software/storage-and-boot.md): **What starts from where:** link the computer manufacturer's description of each stage and of its recovery mode.
- [teardown/teardown-plan.md](../teardown/teardown-plan.md): **Do not start until:** watch the maker's three assembly videos, above all the one about the wiring, and compare each cable's two ends with layer 6.
- [teardown/teardown-plan.md](../teardown/teardown-plan.md): enter one public battery-safety document in `data/references.yaml` and link the limits of layer 2 to it.
<!-- END GENERATED -->

</details>

## What only Hiwonder can answer

Where no document helps, the maker has to. Many of these questions fall under six subjects. If you write to Hiwonder only once, choose
from this table; the second column says what hangs on the answer.

| Ask about | Why it matters | What is known so far |
|---|---|---|
| Servos: the load for long use, and what a blocked servo does | A blocked or overloaded servo reports nothing, so a program sees only that the position does not change. | [models](../hardware/servos.md#models), [what makes a servo let go](../hardware/servos.md#what-makes-a-servo-let-go) |
| Control board: the highest current of the power switch, the servo sockets and the supply output | Without it nobody can say how much an added part may draw. | [limits of the control board](../hardware/control-board.md#known-limits) |
| Firmware: which version the robots are delivered with, and whether the published file fits | An owner without a copy of the board's program has no safe file to restore it from. | [the published file and the examined board](../software/control-board-firmware.md#the-published-file-and-the-examined-board) |
| Other kits and computers: which parts, programs and settings differ | One robot was examined, so owners of another kit cannot tell which values hold for theirs. | [as examined](as-examined.md) |
| Licenses: whether the MIT license of the public code covers the compiled libraries and trained models in it | The MIT license allows use, change and sale if its text goes with the files. The answer decides whether a rebuild may use these files on the same terms. | [the maker's code](../rebuild/rebuild-overview.md#the-makers-code-may-be-used-as-it-is) |
| Drawings: the frame, the expansion board and the layout of the control board | Without them a rebuild has to start from the nearest public things, such as the shapes in the maker's robot model. | [not published](maker-material.md#not-published) |

For the servo row you have something to go by before a reply comes. The robot has three
[servo models](../hardware/servos.md#which-model-sits-where). For two of them, the HX-35H and the HTS-20H, the maker's manuals advise a load of one fifth to one third of the stall torque, the
torque at which the shaft stops turning. Keep to that until the lasting load is known. The manual of the third model, the HX-12H, gives no such advice.

One request has already been refused. The programs that calculate the joint angles of the legs and the arm come as compiled libraries, without their source.
A user of the forum asked for the source, or for builds for other processors, and
[the maker's staff declined](references.md#maker-forum-topic-542). Read that reply before you ask again. Whether the
license covers the compiled files is a separate question and still open.

The firmware row needs care, because an answer may come as a file. Before you do anything with one, read this:

<!-- BEGIN GENERATED hazards id=flashing-control-board form=short -->
- HAZARD: Do not write firmware to the control board, not even the file that the maker publishes for the ROSpider. ([full text](../hardware/control-board.md#firmware-start-up-mode-and-recovery))
<!-- END GENERATED -->

<details>
<summary>All questions for Hiwonder, about 100, by data file and page</summary>

<!-- BEGIN GENERATED unknowns files=all todos=all how=ask-maker -->
**Ask Hiwonder** (100)

- `data/api/parameters.yaml` controller-manager-leg-controller-joint-trajectory-action-node-constraints-goal-time, controller-manager-leg-controller-joint-trajectory-action-node-min-velocity, controller-manager-arm-controller-joint-trajectory-action-node-constraints-goal-time, controller-manager-arm-controller-joint-trajectory-action-node-min-velocity, controller-manager-gripper-controller-joint-trajectory-action-node-constraints-goal-time, controller-manager-gripper-controller-joint-trajectory-action-node-min-velocity, unit: the code never uses the value and the settings file names no unit
- `data/api/parameters.yaml` aurora-threshold-size, unit: neither the driver's document nor the guide of the camera's library names a unit
- `data/as-examined.yaml` control-board-firmware: The examined board probably runs another version than the published file: on 2026-12-28 it answered requests about hobby servos, for which that file has no code (inferred).
- `data/as-examined.yaml` control-board-firmware, value: the program on the board was not read out; the maker's driver has no request for a version, and the published file holds no version text
- `data/components.yaml` usb-camera, made by
- `data/components.yaml` usb-camera, model: the maker's sheet covers three lens angles, 70, 130 and 170 degrees, and does not say which the kit has
- `data/components.yaml` control-board-firmware, model: the board cannot be asked for a version; the published file is ROSpiderControllerM4.hex, which states none
- `data/hardware/part-dimensions.yaml` hx-35h, hts-20h, hx-12h, material: of the housing; the gears are metal
- `data/hardware/part-dimensions.yaml` arm-link-1, arm-link-2, arm-link-3, arm-link-4, gripper-base, microphone-array-housing, material
- `data/hardware/part-dimensions.yaml` microphone-ring-board, usb-camera, microphone-array-housing, microphone-ring, mass g
- `data/hardware/part-dimensions.yaml` usb-camera, mounting holes
- `data/hardware/sensor-specifications.yaml` servo-temperature-accuracy, servo-voltage-accuracy: the whole record
- `data/hardware/sensor-specifications.yaml` servo-temperature-accuracy, servo-voltage-accuracy, typical: no document of the servos states it
- `data/hardware/servo-models.yaml` hx-35h, rated torque nm: no document states it; the manual (page 6) advises a load of one fifth to one third of the stall torque, which is 0.69 to 1.14 N m
- `data/hardware/servo-models.yaml` hts-20h, rated torque nm: no document states it; the manual (pages 6 and 7) advises a load of one fifth to one third of the stall torque, which is 0.39 to 0.65 N m
- `data/hardware/servo-models.yaml` hx-12h, rated torque nm: no document states it, and this manual gives no advice on the load
- `data/software/containers.yaml` rospider, created by: Docker does not keep the command; the settings of this record are what it led to
- `data/software/ros-packages.yaml` ascamera-listener, changed from public: no publication by the camera's maker was found to compare it with
- [api/control-board-serial-protocol.md](../api/control-board-serial-protocol.md): **Which commands do something on this robot:** ask which firmware version the robots are delivered with, how a program can tell, whether its source is available, and whether the published file fits the robot's own library.
- [api/maker-applications.md](../api/maker-applications.md): which programs differ in the kits with another computer.
- [api/manipulator.md](../api/manipulator.md): the rated load of the arm and the intended rest pose for transport.
- [api/network-services.md](../api/network-services.md): ask whether the services differ on kits with another computer.
- [api/python-libraries.md](../api/python-libraries.md): the source or a description of the compiled motion libraries, and the terms under which they may be used.
- [api/ros2-launch-files.md](../api/ros2-launch-files.md): which launch files are meant for owners to use and which are left over from other robots of the maker.
- [api/ros2-launch-files.md](../api/ros2-launch-files.md): whether the launch files differ on robots sold with another computer.
- [api/ros2-message-types.md](../api/ros2-message-types.md): whether the types change between software versions, and whether a list of changes exists.
- [api/ros2-nodes.md](../api/ros2-nodes.md): which nodes differ on robots sold with another computer.
- [api/ros2-parameters.md](../api/ros2-parameters.md): which shipped values differ on robots sold with another computer, lidar or camera.
- [api/servo-bus-protocol.md](../api/servo-bus-protocol.md): **When something goes wrong:** ask whether a blocked servo lowers its force or switches off by itself, and after what time.
- [api/servo-bus-protocol.md](../api/servo-bus-protocol.md): ask whether the servo models fitted have commands that the published list lacks, and whether their firmware versions differ.
- [api/using-display-and-controls.md](../api/using-display-and-controls.md): **Display:** the type of the display, and whether every kit has one.
- [hardware/buses-and-registers.md](../hardware/buses-and-registers.md): **Register settings:** which version of the motion sensor is fitted (A or C) and which data rate it is meant to have.
- [hardware/components.md](../hardware/components.md): **All hardware parts:** for each part that looks like the maker's own, whether it is sold separately and under which name.
- [hardware/components.md](../hardware/components.md): **Kits:** whether parts were changed between production runs of the same kit, and how an owner can tell.
- [hardware/computer.md](../hardware/computer.md): **Limits and known problems:** ask how the hardware differs in the kits sold with other computers.
- [hardware/computer.md](../hardware/computer.md): ask who makes the carrier board and whether its schematic is public.
- [hardware/control-board.md](../hardware/control-board.md): **Known limits:** ask for the highest current of the power switch, the servo sockets and the supply output, together and each.
- [hardware/control-board.md](../hardware/control-board.md): ask whether the board layout or an updated schematic can be had, and whether the schematic may be republished.
- [hardware/control-board.md](../hardware/control-board.md): ask which board revisions have been shipped and how they differ.
- [hardware/depth-camera.md](../hardware/depth-camera.md): ask whether the model that the product page names differs from the model name that the camera reports.
- [hardware/expansion-board.md](../hardware/expansion-board.md): ask for the board's schematic, and how much current its supply pins may give.
- [hardware/mechanical.md](../hardware/mechanical.md): **The maker's robot model:** whether the STEP files or drawings of the robot's plates are available. The model was exported from them, but they are not published.
- [hardware/power.md](../hardware/power.md): the battery pack's data sheet, cell type and protection circuit.
- [hardware/sensors.md](../hardware/sensors.md): **All sensors:** ask which sensors differ between the kits and between the computer versions.
- [hardware/servos.md](../hardware/servos.md): **What makes a servo let go:** what each model does when its shaft is blocked, and after how long.
- [hardware/servos.md](../hardware/servos.md): **Limits stored in each servo:** whether 70 degrees C is the HX-12H's own value or was set for this arm.
- [hardware/servos.md](../hardware/servos.md): **Models:** the torque for lasting load, the working temperature and the current for holding still, for each model.
- [hardware/sound.md](../hardware/sound.md): **Sound in and out:** ask, for a device with several microphones, whether the plain sound of each one can be recorded.
- [hardware/specifications.md](../hardware/specifications.md): **Size and mass:** the heaviest load the body and the arm may carry. The maker states none.
- [overview/maker-material.md](maker-material.md): **Not published:** ask for the version and list of changes of the control board's firmware file, the drawing of the expansion board, and design files of the body.
- [rebuild/app-programs-line-and-object.md](../rebuild/app-programs-line-and-object.md): **The line in one picture:** ask why the wanted column is the width divided by 1.8.
- [rebuild/bill-of-materials.md](../rebuild/bill-of-materials.md): **What to order first:** which of the control board, expansion board, frame, camera bracket and battery pack the maker sells alone.
- [rebuild/commissioning.md](../rebuild/commissioning.md): **6. Assemble the robot:** the maker's own order of assembly for body, legs and boards; its guide begins at the top plate.
- [rebuild/control-board-circuit.md](../rebuild/control-board-circuit.md): **Outline, holes and places:** ask for the board outline, the list of parts and the layer count of the board V1.0.
- [rebuild/depth-camera-library.md](../rebuild/depth-camera-library.md): **What you need:** whether Deptrum gives out the protocol, or library 1.1.22, or a library for processors other than 64-bit ARM and x86-64.
- [rebuild/example-programs-object-detection.md](../rebuild/example-programs-object-detection.md): **Detection models:** ask for the training pictures, or the `.pt` files, of `best_garbage_26`, `best_garbage_11`, `best_traffic_26` and `best_traffic_11`, for print files of the waste cards and signs, and for the size and material of the block under a waste card.
- [rebuild/interface-definitions.md](../rebuild/interface-definitions.md): **Every type, field by field:** what the movement numbers of `kinematics_msgs/srv/SimpleMoving` were meant to be, and whether any version of the software used the unused types.
- [rebuild/lidar-and-camera-integration.md](../rebuild/lidar-and-camera-integration.md): ask for the drawing of the lidar cable and for the camera driver package 0.2.11.
- [rebuild/rebuild-overview.md](../rebuild/rebuild-overview.md): **The maker's code may be used as it is:** whether the MIT license covers the three compiled motion libraries and the trained models in the public repository.
- [rebuild/rebuild-overview.md](../rebuild/rebuild-overview.md): **What is bought, what is made, what is written:** whether the maker sells the control board, the expansion board and the frame as single parts.
- [rebuild/servo-behavior-and-adapter.md](../rebuild/servo-behavior-and-adapter.md): **How a servo behaves:** what each model does when its shaft is blocked: whether it lowers its force or switches off, after how long, and how it recovers.
- [rebuild/servo-setup.md](../rebuild/servo-setup.md): **What you need:** the article number of the horns with eight holes on the leg joints.
- [rebuild/servo-setup.md](../rebuild/servo-setup.md): **Set up one servo:** how long a servo needs to store a setting before its supply may go.
- [rebuild/settings-and-calibration.md](../rebuild/settings-and-calibration.md): whether `imu_calib.yaml` is made for each robot before delivery or is the same in all.
- [rebuild/software-without-source.md](../rebuild/software-without-source.md): **Detection models:** whether the pictures used for training, or the printed cards as a file, can be had.
- [rebuild/software-without-source.md](../rebuild/software-without-source.md): **What to do with each file:** whether the MIT license of the public repository covers the compiled files in it.
- [rebuild/stored-motion-files-public-and-described.md](../rebuild/stored-motion-files-public-and-described.md): **Motions described only by what they do:** ask Hiwonder to put the folder `ActionGroups` of the ROSpider into its public code, as it did for the JetHexa.
- [rebuild/voice-devices.md](../rebuild/voice-devices.md): **What you need:** the order number of the WonderEcho Pro, and which words the firmware of a delivered box holds.
- [rebuild/wiring-harness.md](../rebuild/wiring-harness.md): **Battery and its lead:** which pack belongs to which kit, 3500 mAh or 6000 mAh; kind of its plug; rating of the switch `S1`.
- [software/accounts-and-security.md](../software/accounts-and-security.md): whether the default logins are the same in the other kits and in the editions with another computer.
- [software/configuration.md](../software/configuration.md): which switches differ in the other kits and in the editions with another computer.
- [software/container.md](../software/container.md): **What the maker added:** whether every ROSpider carries the same image and container, and the command with which the container was made.
- [software/control-board-firmware.md](../software/control-board-firmware.md): **The published file and the examined board:** the version and date of the file, a list of changes, and which version the robots are delivered with; the examined board answers requests for hobby servos and takes the move commands of the maker's library, the file does neither.
- [software/control-board-firmware.md](../software/control-board-firmware.md): **Writing the firmware to the board:** the maker's own procedure for the ROSpider, and whether it is needed after an exchange of the board.
- [software/control-board-firmware.md](../software/control-board-firmware.md): **Where related source code is:** whether the source will be published, and under which license.
- [software/network.md](../software/network.md): whether the network set-up is the same in the editions with another computer.
- [software/operations.md](../software/operations.md): whether the maker offers an update that keeps an owner's settings.
- [software/ros2-workspace.md](../software/ros2-workspace.md): **The maker's packages:** which license holds for the files that exist only on the robot or differ there; the maker's notice on the system image forbids passing them on.
- [software/ros2-workspace.md](../software/ros2-workspace.md): **Compiled libraries without source:** whether source or builds for other processor types will be released, and the maker's exact public statement on it.
- [software/ros2-workspace.md](../software/ros2-workspace.md): how the workspace differs in the editions of the robot with another computer.
- [software/software-stack.md](../software/software-stack.md): which license covers those of the maker's programs on the robot, if any, that are not in its public repository.
- [software/software-stack.md](../software/software-stack.md): how the software of the other computer versions of the robot differs from this one.
- [software/storage-and-boot.md](../software/storage-and-boot.md): whether the start-up code on the computer is the computer manufacturer's own or was changed.
<!-- END GENERATED -->

</details>

How this is known: the load advice is Hiwonder's document ([HX-35H manual](references.md#maker-hx-35h-user-manual) page 6,
[HTS-20H manual](references.md#maker-hts-20h-user-manual) pages 6 and 7). The refusal is a staff reply in the forum. That a blocked servo reports nothing follows from
the maker's [servo bus protocol](references.md#maker-servo-bus-protocol), which has no question for a fault. That the published firmware file probably does not fit the examined board is inferred; the page linked in the table gives the reasoning.

## What will probably stay open

Some questions are on neither of those two lists, because the answer is shut inside a part or a program. The servos, the lidar (the sensor that measures distances all around) and the
depth camera are not opened, since opening one would likely spoil it. The motion libraries are compiled, so only their inputs and results can be recorded.

Three lines are of another kind. They ask what happens when a start-up file of the computer, or the memory card's partitions with start-up code, are lost. Nobody tried it. Do not
try it on a robot that you need: without a correct `extlinux` file, which names the system kernel to start, the computer may not start.

The list is short, so it stands open. Look here before you plan to open a sealed part.

<!-- BEGIN GENERATED unknowns files=all todos=all how=not-findable -->
**Cannot be found without special equipment** (8)

- `data/software/settings.yaml` extlinux, value if missing: a wrong or missing file can keep the computer from starting; not tried
- `data/software/settings.yaml` fstab, value if missing: not tried
- `data/software/storage.yaml` card-start-up-partitions, if lost: expected to change nothing on this module; it was not tried
- [api/python-libraries.md](../api/python-libraries.md): the exact method inside the compiled motion libraries; only their inputs and results can be recorded.
- [hardware/components.md](../hardware/components.md): **All hardware parts:** what is inside the servos, the lidar and the depth camera; they are not opened, because opening one would likely spoil it.
- [hardware/depth-camera.md](../hardware/depth-camera.md): name the chips inside the sealed housing; opening it would likely spoil the camera.
- [hardware/lidar.md](../hardware/lidar.md): name the chips inside the sealed housing; opening it would likely spoil the lidar.
- [hardware/sound.md](../hardware/sound.md): describe how any processing inside each device changes the sound, if no document or recording settles it.
<!-- END GENERATED -->

What is inside a sealed part or a compiled library matters most to someone who wants to replace it with a design of their own. Such a design has to start
from what can be seen from outside: for the libraries, their inputs and results.

**Next:** [the maker's material](maker-material.md), to see what Hiwonder has already published before you search or ask.

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>11 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](references.md#maker-code)): src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position (time at bytes 1 and 2, number at byte 3, servos from byte 4)
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](references.md#maker-schematic)): sheet 1, buttons BOOT and RST
- [Hiwonder forum](https://forum.hiwonder.com) ([details](references.md#maker-forum))
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](references.md#maker-control-board-firmware))
  - address 0x08008E18 (USART1)
  - address 0x080117DE (move command: time at bytes 2 and 3, number at byte 4, servos from byte 6)
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](references.md#maker-servo-bus-protocol))
- [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([details](references.md#maker-hx-35h-user-manual)): page 6
- [HTS-20H manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view) ([details](references.md#maker-hts-20h-user-manual)): pages 6 and 7
- [Sister board v1.1: lessons and source](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t) ([details](references.md#maker-rrc-v1-1-lesson-sources))
- [Forum topic 542: closed libraries](https://forum.hiwonder.com/t/rospider-ros2-ultimate-kit-request-for-source-code-x86-64-builds-of-precompiled-modules/542) ([details](references.md#maker-forum-topic-542))
- [STM32 boot mode note (AN2606)](https://www.st.com/resource/en/application_note/cd00167594-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf) ([details](references.md#st-stm32-boot-mode-application-note))
- [Reading and writing the Lite board from Linux](https://github.com/hmarthens1/rpi5-ros2-rrclite/blob/4991dc22cedf46aa15f900b19e5c4e4ce6d7d5d1/Lab_02/index.md) ([details](references.md#hmarthens1-rrc-lite-firmware-lab)): (reading protection; written for a related board)

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
