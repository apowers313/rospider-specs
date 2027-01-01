<!--
title: System overview
description: "The whole robot on one page -- which parts there are, what talks to what, and which parts are off the shelf and which are the maker's own."
part: overview
status: draft
order: 1
-->
# System overview

The ROSpider walks on six legs, carries a depth camera on a jointed arm, and is run by programs in its own
computer, a Jetson Nano. The computer decides, but it moves nothing itself. Every motion passes through a second
board, the control board, which drives the 24 servos of legs and arm: motors that turn to a commanded position and hold
it. One battery pack feeds them all. Whatever you want to program, wire or repair, start from this division of
work, because all the other pages build on it. Remember one thing above all: no part on the way to the legs checks a motion for balance or obstacles, and
when the servos lose power, the robot drops.

The links between the parts come from the maker's manual, schematic and code; what the computer itself could list was
also read on the examined robot. That robot has not been opened, so no cable inside it has been
followed by eye.

## What talks to what

The drawing shows the computer and the control board in the middle, joined by one USB cable. The lidar and the depth camera report to
the computer, while the servos, the display and the gamepad hang on the control board. Thick arrows
carry power, thin ones data. A thick border marks a part that the maker designed for its own robots.

```mermaid
flowchart TB
  lidar[Lidar] -- serial --> expansion["Expansion board:<br/>2 buttons, 1 light, sockets"]
  expansion -- "40-pin header" --> computer
  camera[Depth camera] -- USB --> computer
  voice["Voice box or<br/>microphones, by kit"] -- USB --> computer
  subgraph computer [Computer: Jetson Nano, Ubuntu 18.04]
    box["Container: ROS 2 Humble<br/>and the maker's programs"]
  end
  box <-- "USB serial" --> board["Control board: microcontroller,<br/>motion sensor, buzzer"]
  battery[Battery pack] ==> board
  gamepad[Gamepad] -- radio --> receiver[Gamepad receiver] -- USB --> board
  board == "battery power" ==> servos["24 bus servos:<br/>18 leg, 6 arm"]
  board -- "servo bus" --> servos
  board -- I2C --> display["Display:<br/>3 lines of text"]
  board == "5 V" ==> computer
  classDef custom stroke-width:4px
  class board,box,expansion custom
```

The computer holds two systems, one inside the other. Its own Ubuntu 18.04 starts the machine and the network. The robot's programs run in a
[Docker container](../software/container.md) named `rospider`, a closed-off second system. It holds ROS 2 Humble, the
messaging system through which these programs talk to each other. So a ROS command works only
inside the container. How the two start one after the other is on [start-up](../software/startup.md).

How this is known: the two systems, the camera's link and the one between the computer and the control board were measured on the examined robot. The
other links rest on the maker's manual, schematic, code and firmware file; the source of each stands in a [table below](#reference).

## How a walking command reaches the feet

Now follow one command through these parts. Your program, running in the container, sends the message
"walk five steps" on a topic, a named channel of ROS 2. The walking program (`/controller`) receives it and
works out, about 45 times a second, where the 18 leg joints must be.

Each set of positions goes to the servo program (`/controller_manager`). It turns angles into counts, the unit in which a servo
is told its position, and it limits each one to 0 to 1000. The board driver (`/ros_robot_controller`) packs the counts
into bytes and sends them over the USB cable, which the computer sees as a serial port. The control board passes them on over
the servo bus, one data wire that all servos share. Each servo follows only the
commands with its own ID, and so each leg moves.

Little comes back by itself on this way: the battery voltage, the readings of the control board's motion sensor (IMU), its buttons and the
gamepad. No servo reports that it has arrived. The lidar and the depth camera bypass the control board.

This has three consequences:

- **Reported joint positions are not measurements.** The servo program publishes what it commanded, also when a servo did not
  get there ([known problem](known-problems.md#joint-and-servo-state-topics-report-commands-not-measurements)).
- **Safety is your program's task.** The programs on the way check the reach of a leg and the range of a servo, but not balance, floor or
  obstacles. If the robot's programs end, the servos keep their last position. If only your own program ends, a walk that it
  started without a number of steps [goes on](../api/control-layers.md#stopping-layer-by-layer) (not tried on the robot).
- **The gamepad takes the long way round.** Its receiver sits on the control board, but by the published firmware file
  that board does not turn a moved stick into a servo command. A moved stick is reported to the computer and comes back
  as a command to walk or to move the arm. The gamepad therefore moves nothing while the robot's programs are stopped, but it is live [whenever they run](../api/using-display-and-controls.md#gamepad).

How this is known: the programs and topics were measured on the examined robot; what each program does is
[Hiwonder's code](references.md#maker-code); what the control board does is the maker's published
[firmware file](references.md#maker-control-board-firmware). That the servos keep their position was also measured on 2026-12-28. The full path is on
[control layers](../api/control-layers.md#how-a-command-reaches-the-servos).

## Where the parts sit

The path of a command does not tell you where to find these parts on the robot. The drawing shows them from the right side and from above. The
electronics are stacked over the rear of the body, with the control board below the computer. The battery lies in the front half,
under the arm. The lidar and the display are at the front end.

![The robot from the right side and from above, with computer, expansion board, control board, battery, lidar, display, arm, camera, power switch, charger socket and the six legs labeled](../images/system-overview/where-the-parts-sit.svg)

The place of a sensor decides what it can see. The camera sits on the arm, so its view changes with every arm motion. The
lidar is fixed to the body and looks all around, but its driver leaves out the third of the circle behind the robot. So the
[lidar](../hardware/lidar.md) cannot warn your program of an obstacle when the robot walks backward.

How this is known: Hiwonder's code (the maker's robot model) and the maker's pictures; not checked on the examined robot. The blank sector behind the
robot is measured.

## Where the power comes from

Everything built into the robot runs from the one battery in the body. Its current goes through the power switch on
the control board and divides there. The servos get the battery's own voltage, over the same plugs as the servo bus. The computer
gets 5 V, which the control board makes from the battery and sends through a separate supply cable.

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

So the power switch is no harmless off button: support the body and the arm before you use it, because it takes the force out of every joint.

The switch also does not always make the control board dead. If the computer runs from a supply of its own, for example on a workbench, the
USB cable between the two carries 5 V back into the board.

<!-- BEGIN GENERATED hazards id=usb-cable-keeps-board-live form=short -->
- HAZARD: While the computer has its own supply, the USB cable keeps the control board and its servo sockets under voltage. ([full text](../hardware/power.md#what-the-data-cable-keeps-alive))
<!-- END GENERATED -->

So before you work on the wiring, switch off, unplug the battery and pull that cable too. How to charge the robot and switch it on and off
is on [power](../hardware/power.md).

How this is known: Hiwonder's schematic and Hiwonder's document; the fall and the live board are inferred.

## How legs and arm are numbered

Commands and power both end at the 24 joints. Every joint is one servo, and a command reaches it by its ID, so to move or replace
the right one you need its number. Each leg has three joints: the hip swings the leg forward and back, the upper leg lifts it, and the
lower leg moves the foot in and out. The arm has six, from the turntable up to the gripper. The IDs follow a pattern:

- The front legs have IDs 1 to 6, the middle legs 7 to 12 and the rear legs 13 to 18. Odd is left, even is right.
- Within a leg the ID rises from the lower leg to the hip. The left front leg has 1 at the lower leg, 3 at the upper leg and 5 at the hip.
- The arm has 19 to 24, counted from the body to the gripper.

A position is given in counts, 0 to 1000 over 240 degrees, with 500 in the middle. The drawing shows the robot from above with every servo at
count 500. Each circle is a joint with the ID of its servo. The red words and arrows tell which way a part moves when its count
rises; compare a left leg with a right one. The maker also numbers the legs, 1 to 6, from the left front leg down the left side and round
the back.

![The robot from above with the name of each leg, the ID of each of the 24 servos, the body axes, and the way each joint moves when its count rises](../images/servos/robot-from-above-with-servo-ids.svg)

Because the two sides are mirrored, a rising count moves a left and a right leg in opposite directions. So never copy a leg position from one
side to the other without converting it. The limits, models and standing positions of all servos are on
[servos](../hardware/servos.md); the lengths of the legs are on [mechanical](../hardware/mechanical.md#legs).

How this is known: the IDs are measured; which joint each one drives is Hiwonder's code; the directions are Hiwonder's document.

## Where your own program can join in

Knowing the path and the numbers, you can choose where your program puts its commands. There are three layers, listed here from the top
down. Take the highest one that can do the job, because each step down skips the checks of the programs above it.

| Layer | What you send | When to use it | Page |
|---|---|---|---|
| 1. ROS 2, whole body | A walk, a posture or a stored motion, to the walking program | The normal way for the legs | [walking](../api/walking.md) |
| 2. ROS 2, single servos | Positions of single joints, to the servo program | The arm, the gripper or one joint | [servo control](../api/servo-control.md) |
| 3. Control board serial protocol | Packets from the computer to the control board, without ROS 2 | Only with the maker's programs stopped, the button program included | [control board serial protocol](../api/control-board-serial-protocol.md) |

Most programs need only the first two, the topics and services of the maker's programs inside the container. What each layer checks is on
[control layers](../api/control-layers.md#what-each-layer-does-and-checks). Below the third lies the [servo bus protocol](../api/servo-bus-protocol.md), the packets between the
control board and the servos. The computer cannot reach that bus directly.

The third layer has a trap. After a normal start two programs hold the control board's serial port. One is the board driver
(`/ros_robot_controller`), which reads and writes. The other is the button program, `button_scan.py`, on the computer itself, outside the container.
It watches the buttons of the expansion board and keeps the port open only to sound the buzzer. The
[stop script](../software/operations.md#stop-the-robots-programs) for the robot's programs does not end it. So also stop its service,
[`button_scan.service`](../software/systemd-services.md#the-makers-services), before a program of yours opens the port.

<!-- BEGIN GENERATED hazards id=serial-port-reset-lines form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](../api/control-board-serial-protocol.md#link-settings))
<!-- END GENERATED -->

How this is known: Hiwonder's code; that `button_scan.py` runs was measured on 2026-12-29, that it only writes was read from its code.

## Small parts that are easy to mix up

Whether you program the robot or press its buttons, two mix-ups are easy: one part is not joined to the board you would expect, and
some share their name with another.

The display belongs to the control board, not to the computer. A program therefore reaches it through the board driver's topic
`/ros_robot_controller/set_oled` and not through the computer's I2C, the two-wire bus for small devices. The computer sends the first two
of its three lines, normally the name of the robot's own hotspot and its network address. The control board writes the third, the
battery voltage. Cover the first two lines before you publish a photograph, because they identify your robot.

Two boards have buttons and lights with nearly the same names. `KEY1`, `KEY2` and a light `LED1` are on the expansion board; `K1`,
`K2` and another `LED1` are on the control board. The difference matters: `KEY2`, when held, halts the computer, while `K2`, when held, made
the legs of the examined robot [move by themselves](../software/control-board-firmware.md#what-the-board-does-by-itself). So do not
hold `K2`, and hold `KEY2` only when you want to shut the computer down.
All of them are on [display and controls](../hardware/display-and-controls.md).

How this is known: Hiwonder's code (`src/driver/controller/controller/oled_show.py` in [Hiwonder's code](references.md#maker-code)
for the first two lines, `button_scan.py` for `KEY2`); Hiwonder's firmware file for the third line (the text `BAT:` in the
[firmware file](references.md#maker-control-board-firmware), address 0x080198AB). The display was not looked at on the examined
robot; `K2` was held there once, on 2026-12-30.

## Which parts are the maker's own

When a part breaks, it matters whether you can buy it without the robot. The computer module, the servos, the lidar and the depth camera are
off the shelf: they are sold as products of their own. The servos are Hiwonder's too, but are sold separately, so they count as off the shelf.
For the battery, the display, the gamepad and the board under the computer module the origin is not established.

Custom (Hiwonder) means designed by the maker for its own robots and not sold as a product of its own. That holds for the control board,
the expansion board (inferred), the body and the arm. In the software it holds for the container and the maker's programs in it, while Ubuntu and
ROS 2 are public.

The control board matters most here, because all motion and all power pass through it. Do not take the maker's general-purpose control
board for a spare: it is a relative, but its documents and programs do not hold for this one. Whether the maker sells the ROSpider's board
alone has not been asked. If you cannot get one, the way left is to make a [copy of its circuit](../rebuild/control-board-circuit.md).

How this is known: the maker's product page, manual and schematic; the software was read on the examined robot. Each part's own source is on [components](../hardware/components.md).

## Reference

The parts that everything else depends on, with their models and the page that describes each. The Origin column says which of them you
could get without buying the robot.

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,model,role,origin,page where=headline:yes notes=no -->
| Name | Model | Role | Origin | Page |
|---|---|---|---|---|
| Control board | ROSpider Controller, schematic revision V1.0 | Drives the 24 bus servos, holds the IMU, measures the battery, and makes the 5 V supply for the computer. | custom (Hiwonder) | [hardware/control-board.md](../hardware/control-board.md) |
| Computer module | Jetson Nano, P3448-0002, 4 GB memory, 16 GB built-in storage | Runs the operating system, the container and all ROS 2 programs. | off the shelf | [hardware/computer.md](../hardware/computer.md) |
| Serial bus servos (24) | HX-35H, HTS-20H and HX-12H (Hiwonder's document) | Move the 18 leg joints and the 6 joints of the arm; report position, temperature and voltage. | off the shelf | [hardware/servos.md](../hardware/servos.md) |
| Battery pack | 11.1 V, 6000 mAh (Hiwonder's document) | Powers the servos directly and everything else through the control board. | unknown | [hardware/power.md](../hardware/power.md) |
| Lidar (2-D, 360 degrees) | unknown (photograph it during the teardown) | Measures distances all around in one plane. | off the shelf | [hardware/lidar.md](../hardware/lidar.md) |
| Depth camera | Aurora 930 | Gives color, depth and infrared pictures; it is mounted on the arm. | off the shelf | [hardware/depth-camera.md](../hardware/depth-camera.md) |
| Operating system of the computer | Ubuntu 18.04.6 with NVIDIA L4T R32.7.6 | Starts the computer, the network and Docker. ROS 2 does not run here. | off the shelf | [software/operating-system.md](../software/operating-system.md) |
| ROS 2 Humble | Humble | The messaging and tooling that the robot's programs are built on. | off the shelf | [software/ros2-workspace.md](../software/ros2-workspace.md) |
<!-- END GENERATED -->

Two rows need care before you order a spare. The maker's own sources name two lidar models, and
[which one is fitted](../hardware/lidar.md#which-lidar-it-is) is not settled. They also show two sizes of
[battery](../hardware/power.md#battery-and-charger), so read the label of yours first.

Every other part, with maker, model, documents and notes, is on [components](../hardware/components.md) for the hardware and on
[software stack](../software/software-stack.md) for the programs, with their versions. Sizes, speeds and other figures are on
[specifications](../hardware/specifications.md).

<details>
<summary>All 11 links between the parts, with device names and how each is known</summary>

| From | To | Link | Known by |
|---|---|---|---|
| Container (ROS 2 programs) | [Control board](../hardware/control-board.md) | USB serial, device `/dev/rrc` | measured |
| Button program on the computer itself | Control board | the same serial port, only to sound the buzzer | Hiwonder's code |
| Control board | [24 bus servos](../hardware/servos.md) | one shared servo bus; the same plugs carry the battery's power | Hiwonder's schematic |
| Control board | [Display](../hardware/display-and-controls.md#display) | I2C, on the same two lines as the motion sensor | Hiwonder's firmware file |
| [Expansion board](../hardware/expansion-board.md) | [Computer](../hardware/computer.md) | 40-pin header: serial port, two buttons, one light | Hiwonder's document |
| [Lidar](../hardware/lidar.md) | Expansion board | serial, which arrives at the computer's port `ttyTHS1`, device `/dev/lidar` | Hiwonder's document; the port is measured |
| [Depth camera](../hardware/depth-camera.md) | Computer | USB | measured |
| [Voice box or microphones](../hardware/sound.md) | Computer | USB; none was plugged into the examined robot when it was read | Hiwonder's document |
| [Gamepad and its receiver](../hardware/display-and-controls.md#gamepad) | Control board | radio to the receiver, which is plugged into a USB socket of the control board, not of the computer | Hiwonder's document |
| [Battery](../hardware/power.md) | Control board | battery lead through the power switch | Hiwonder's schematic |
| Control board | Computer | 5 V supply cable | Hiwonder's document |

The devices were listed on 2026-12-29: [USB devices](../evidence/2026-12-29-computer-and-container/usb-devices.txt) and
[serial ports](../evidence/2026-12-29-computer-and-container/hardware-inventory.txt). The servo bus and the battery
lead are on [Hiwonder's schematic](references.md#maker-schematic) sheet 2. The maker's block diagram with the display,
the lidar's socket and the voice device is in [Hiwonder's manual, chapter 1](references.md#maker-manual-chapter-1) section 1.8.1; the
receiver and the 5 V output are in section 1.2.2.4. The two lines of the display are set by the
[firmware file](references.md#maker-control-board-firmware) (addresses 0x08007F0C and 0x080081B4) and are named SCL and SDA for the
motion sensor on the schematic.

</details>

**Next:** the [quick start](quick-start.md), to see the path of a command at work on your own robot, or [software stack](../software/software-stack.md), to look
inside the computer.

## Open questions

Every link has a source, but nobody has yet followed the cables inside the examined robot. If a cable of yours runs differently from the
drawing, trust the robot.

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **What talks to what:** photograph both ends of every cable, above all the display's plug on the control board, and correct the drawing where it differs.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>30 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](references.md#maker-code)): src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
- [Hiwonder's manual](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/) ([details](references.md#maker-manual)): section 1.8.2.4
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](references.md#maker-schematic))
  - sheet 2
  - sheet 1, UART socket (diode D3)
  - sheet 2, voltage sensing (R26, R27) and servo sockets (both on net VIN)
  - sheet 1, serial download circuit and buttons
  - title block
- [Hiwonder's product page](https://www.hiwonder.com/products/rospider) ([details](references.md#maker-product-page)): section "Specifications"
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](references.md#maker-manual-chapter-1))
  - section 1.8.1
  - section 1.8.2.7
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](references.md#maker-control-board-firmware))
- [Hiwonder's computer installation guide](https://drive.google.com/drive/folders/1HM3E9xxl7PZJHqrnvMKtVOu6GwA3-yYU#ROSpider%20Controller%20Installation%20Guide.pdf) ([details](references.md#maker-control-board-installation-guide))
- [Hiwonder's depth camera introduction](https://drive.google.com/drive/folders/1bd7zg2JFq-uzFDHSLXaKPBB5euOoWMF-#1%20Introduction%20to%20Deptrum%20Depth%20Camera.pdf) ([details](references.md#maker-depth-camera-introduction))
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](references.md#maker-servo-bus-protocol))
- [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([details](references.md#maker-hx-35h-user-manual))
- [HTS-20H manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view) ([details](references.md#maker-hts-20h-user-manual))
- [HX-12H manual](https://drive.google.com/file/d/1r_L8-aj1H0S94IMv0RAg3v7i0OkexT0r/view) ([details](references.md#maker-hx-12h-user-manual))
- [Hiwonder's servo folder](https://drive.google.com/drive/folders/1yaZ8iRYgWncdHPopioo7OYuHoGhrMxCi?usp=sharing) ([details](references.md#maker-servo-folder))
- [Hiwonder's page on the depth camera](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/1.Introduction_to_Depth_Camera.html) ([details](references.md#maker-aurora-930-introduction))
- [Forum topic 348: battery ratings](https://forum.hiwonder.com/t/rospider-jetson-orin-nx-recommended-bench-power-supply-for-development/348) ([details](references.md#maker-forum-topic-348))
- [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([details](references.md#nvidia-jetson-nano-module-data-sheet))
- [Jetson product lifecycle](https://developer.nvidia.com/embedded/lifecycle) ([details](references.md#nvidia-jetson-product-lifecycle))
- [STM32F407 data sheet](https://www.st.com/resource/en/datasheet/stm32f407vg.pdf) ([details](references.md#st-stm32f407-data-sheet))
- [LD19 development manual](https://elecrow.com/download/product/SLD06360F/LD19_Development%20Manual_V2.3.pdf) ([details](references.md#ldrobot-ld19-development-manual))
- [LD19 data sheet](https://ws.dfrobot.com.cn/Fi2C_5ICX6v1yCkN1mJls6WYbLvt) ([details](references.md#ldrobot-ld19-data-sheet))
- [STL-19P data sheet](https://files.waveshare.com/wiki/D500-LiDAR-Kit/LDROBOT_STL-19P_Datasheet_EN_v1.0%281%29.pdf) ([details](references.md#ldrobot-stl-19p-data-sheet)): section 4.1
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](references.md#ldrobot-ldlidar-ros2-source))
- [Aurora 930 specification](https://www.deptrum.com/uploads/website/2026/10/d5ca0db15257d5bbcfced93d8b3a7d96.pdf) ([details](references.md#deptrum-aurora-930-data-sheet))
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](references.md#deptrum-aurora-930-ros2-driver-source))
- [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([details](references.md#deptrum-aurora-900-sdk-guide))
- [Ubuntu 18.04 release notes](https://documentation.ubuntu.com/release-notes/18.04/) ([details](references.md#canonical-ubuntu-18-04-release-notes))
- [Jetson Linux R32.7.6 release notes](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/pdf/Jetson_Linux_Release_Notes_R32.7.6_GA.pdf) ([details](references.md#nvidia-jetson-linux-release-notes))
- [Jetson Linux developer guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/index.html) ([details](references.md#nvidia-jetson-linux-developer-guide))
- [ROS 2 Humble documentation](https://github.com/ros2/ros2_documentation/tree/humble) ([details](references.md#ros2-humble-documentation))
- [REP 2000, ROS 2 releases](https://github.com/ros-infrastructure/rep/blob/master/rep-2000.rst) ([details](references.md#ros-rep-2000-standard))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
