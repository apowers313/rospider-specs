# ROSpider spec

The Hiwonder ROSpider is a walking robot with six legs, a depth camera on a jointed arm, and a lidar, a scanner that measures
distances all around. It is programmed in ROS 2, a widely used software system for robots, on the small computer that it carries.

This documentation, called "the spec" on its pages, is an independent technical reference for understanding, programming, repairing and rebuilding
the robot. It was written from one examined robot, an Advanced kit with a Jetson Nano computer;
[as examined](overview/as-examined.md) shows how to compare yours. Every fact says where the part comes from and how the fact is known, and
[what is not known](overview/open-questions.md) is listed openly. It is unofficial and comes without warranty ([notice](NOTICE.md)).

**Before you switch the robot on, read [hazards](overview/hazards.md).** Three hurt on the first day: the charger must be unplugged while
the robot is on, the robot drops to the floor when its servos lose power, and a walk by velocity does not end by itself, not even at
a velocity of zero.

The drawing shows the whole robot: one board takes the battery's power, drives the 24 servos (the motors in the joints) and feeds the
computer, and the computer runs the programs that see, walk and grip.

```mermaid
flowchart TB
  battery[Battery pack] == power ==> board[Control board]
  gamepad[Gamepad] -- radio receiver --> board
  board -- text --> display[Display]
  board == "power and commands" ==> servos[24 servos: 18 in the legs, 6 in the arm]
  board == "5 V, and data over USB" ==> computer[Computer: Jetson Nano, with ROS 2 in a container]
  computer -- "40-pin header" --- expansion[Expansion board]
  computer -- "USB, pictures" --- camera[Depth camera on the arm]
  expansion -- "serial, distances" --- lidar[Lidar]
  classDef custom stroke-width:4px
  class board,expansion custom
```

Thick lines carry power, some with data beside it; thin ones carry data. Between the control board and the computer, data go both ways. A thick border marks the two boards that the maker, Hiwonder, designed itself.

## Where to start

Find the row that fits you; each names the first page to read, and that page leads on.

| Your situation | Start with |
|---|---|
| You have the robot in front of you | [Quick start](overview/quick-start.md): from the switch to five steps across the floor |
| You want to understand it | [System overview](overview/system-overview.md), then [software stack](software/software-stack.md) |
| You want to write a program | [Control layers](api/control-layers.md) for which interface to use, then [walking](api/walking.md) or [sensor interfaces](api/sensor-interfaces.md) |
| You want to call the maker's code from Python, or look up one interface | [Python libraries](api/python-libraries.md) for which library fits which task, then the [Python call reference](api/python-call-reference.md) for each function with its arguments; for ROS 2 the lists of [nodes](api/ros2-nodes.md), [topics](api/ros2-topics.md), [services](api/ros2-services.md), [message types](api/ros2-message-types.md) and [parameters](api/ros2-parameters.md) |
| You want to know what starts and runs on its computer | [Start-up](software/startup.md), then [scripts](software/scripts.md) for every script in Ubuntu and in the container |
| You want to repair or rewire it | [Power](hardware/power.md) and [wiring](hardware/wiring.md), then the [teardown plan](teardown/teardown-plan.md) before you open it |
| You want to build one from scratch | [What a rebuild takes](rebuild/rebuild-overview.md): what to buy, make and write |
| An AI agent will do the work | [AGENTS](AGENTS.md): point the agent at this file first |
| You look for one name | [Index from A to Z](overview/index.md) |

## Contents

The parts stand in reading order, from the robot as a whole to building it again. Each page can also be read alone.

<!-- BEGIN GENERATED index form=short -->
**[Overview](overview/README.md)** -- The whole robot comes first here: what it is made of, how to take the first steps with it, and what can go wrong.

- [System overview](overview/system-overview.md) -- The whole robot on one page
- [Quick start](overview/quick-start.md) -- From switching the robot on to five steps across the floor
- [Hazards](overview/hazards.md) -- Every known way to hurt someone or damage the robot
- [As examined](overview/as-examined.md) -- Which robot this spec describes
- [Known problems](overview/known-problems.md) -- What is broken, surprising or wrongly documented

_For looking things up and contributing_

- [Conventions](overview/conventions.md) -- How to read a fact in this spec
- [Index](overview/index.md) -- Look up a name from A to Z
- [References](overview/references.md) -- Data sheets, manuals, the maker's material and source code
- [The maker's material](overview/maker-material.md) -- Where the maker's manuals, downloads and code are
- [Open questions](overview/open-questions.md) -- How much is not known yet
- [Open questions for the robot switched on](overview/open-questions-robot-on.md) -- What to read from the robot while it runs
- [Open questions for the teardown](overview/open-questions-teardown.md) -- What can only be found by opening the robot
- [Open questions answered by saved files](overview/open-questions-saved-files.md) -- What is known from saved files but not written up
- [Open questions to look up or ask](overview/open-questions-other.md) -- What to look up in documents or ask the maker

**[Hardware](hardware/README.md)** -- The battery feeds a control board of the maker's own design, and that board drives the 24 servos and supplies the computer.

_Whole robot_

- [Specifications](hardware/specifications.md) -- The robot's main figures on one page
- [Components](hardware/components.md) -- The complete list of the robot's hardware parts

_Power and wiring_

- [Power](hardware/power.md) -- Charging, switching on and off, and every supply
- [Supply of the computer](hardware/computer-supply.md) -- How to feed the computer and test its supply
- [Wiring](hardware/wiring.md) -- Every cable of the robot and where its two ends go

_Boards and buses_

- [Control board](hardware/control-board.md) -- The board that drives the servos
- [Control board microcontroller](hardware/control-board-microcontroller.md) -- Pins, built-in units and debug header of the control board's processor
- [Computer](hardware/computer.md) -- The Jetson Nano module and the carrier board under it
- [Computer under another system](hardware/computer-under-another-system.md) -- What a system of your own must set on the computer
- [Expansion board](hardware/expansion-board.md) -- The board on the computer's 40-pin header
- [Display, buzzer, lights, buttons and gamepad](hardware/display-and-controls.md) -- What the robot shows, how it beeps, and what each button and stick does
- [Buses and registers](hardware/buses-and-registers.md) -- Every address on every data bus, and the registers in use

_Servos and mechanics_

- [Servos](hardware/servos.md) -- The 24 serial bus servos
- [Servos at work](hardware/servos-at-work.md) -- How closely the servos follow their targets, and how warm they get
- [Mechanical](hardware/mechanical.md) -- The robot's body, legs and arm

_Sensors_

- [Sensors](hardware/sensors.md) -- Every sensor on the robot, also those inside other parts
- [Lidar](hardware/lidar.md) -- The scanner that measures distances all around the robot in one plane
- [Depth camera](hardware/depth-camera.md) -- The color and depth camera on the arm
- [IMU](hardware/imu.md) -- The inertial sensor that measures turning and acceleration
- [Sound](hardware/sound.md) -- The microphones and loudspeakers of the kits

**[API](api/README.md)** -- A program moves the robot by sending messages in ROS 2, and the maker's programs carry each one down to the servos.

_Use the robot_

- [Control layers](api/control-layers.md) -- The layers at which a program can command the robot
- [ROS 2 basics on this robot](api/ros2-basics.md) -- How to reach ROS 2 on this robot from the robot itself or another computer
- [Walking](api/walking.md) -- How to make the robot walk, turn, stop and take a stance
- [Servo control](api/servo-control.md) -- How to command and read servos through the maker's ROS 2 interface
- [Manipulator](api/manipulator.md) -- How to move the arm and its gripper from a program
- [Stored motions and stances](api/stored-motions.md) -- Which ready-made motions, poses and stances the robot can play by name
- [Sensor interfaces](api/sensor-interfaces.md) -- How to read the robot's sensors from a program
- [Display, buzzer, lights, buttons and gamepad from a program](api/using-display-and-controls.md) -- Write a text, beep, blink a light, read the buttons and the gamepad
- [Maker applications](api/maker-applications.md) -- Which ready-made programs the maker supplies
- [Python libraries](api/python-libraries.md) -- Which of the maker's Python libraries a program can import
- [Python call reference](api/python-call-reference.md) -- Every call of the maker's Python libraries, one entry each

_Serial protocols and network_

- [Control board serial protocol](api/control-board-serial-protocol.md) -- The packets between the computer and the control board
- [Control board reports](api/control-board-reports.md) -- What the control board tells the computer without being asked
- [Servo bus protocol](api/servo-bus-protocol.md) -- The packets between the control board and the serial bus servos
- [Lidar serial protocol](api/lidar-serial-protocol.md) -- The packets the lidar sends
- [Network services](api/network-services.md) -- How a program or a person uses what the robot offers over the network

_ROS 2 reference_

- [ROS 2 topics](api/ros2-topics.md) -- The ROS 2 topics of the robot
- [ROS 2 services and actions](api/ros2-services.md) -- Every service and action a program can call on the robot
- [ROS 2 message types](api/ros2-message-types.md) -- The message, service and action types the robot uses
- [ROS 2 nodes](api/ros2-nodes.md) -- Every ROS 2 node on the robot
- [ROS 2 parameters](api/ros2-parameters.md) -- The settings of the robot's ROS 2 nodes
- [ROS 2 launch files](api/ros2-launch-files.md) -- The launch files of the maker's workspace

**[Software](software/README.md)** -- The robot's computer runs two systems, one inside the other: its own Ubuntu, which starts everything, and a Docker container in which ROS 2 and the robot's programs run.

_From power-on to the last program_

- [Software stack](software/software-stack.md) -- All of the robot's software on one page
- [Storage and boot](software/storage-and-boot.md) -- The computer's memory devices and what is stored where
- [Operating system](software/operating-system.md) -- The computer's own operating system
- [Start-up](software/startup.md) -- What happens between switching the robot on and all of its programs running
- [Systemd services](software/systemd-services.md) -- The background services on the computer
- [The container](software/container.md) -- The Docker container in which ROS 2 and all of the robot's programs run
- [Scripts on the computer and in the container](software/scripts.md) -- The scripts that run on the computer (Ubuntu) and in the container
- [The maker's ROS 2 workspace](software/ros2-workspace.md) -- The maker's ROS 2 packages and those from others
- [The control board's firmware](software/control-board-firmware.md) -- The program inside the control board

_Run it and set it up_

- [Network](software/network.md) -- How to reach the robot over Wi-Fi or by cable
- [Operations](software/operations.md) -- How to stop, start, shut down, back up and restore the robot
- [Configuration](software/configuration.md) -- The files, switches and variables that set the robot up
- [Accounts and security](software/accounts-and-security.md) -- How to protect the robot

**[Rebuild](rebuild/README.md)** -- Most of a ROSpider can be bought or downloaded, and this part says how to make, write and set up the rest.

_Start here_

- [What a rebuild takes](rebuild/rebuild-overview.md) -- What you buy, make and write to build the robot again
- [Bill of materials](rebuild/bill-of-materials.md) -- Everything one robot needs, with type, number and what a replacement must keep
- [First movements: directions, travel and a program](rebuild/commissioning-joints.md) -- What each joint must do when it first moves
- [From parts to a walking robot](rebuild/commissioning.md) -- The first power-on of a robot made from parts, step by step
- [Fill the container](rebuild/commissioning-container.md) -- The order in which the container gets its content
- [Check a rebuilt robot against the original](rebuild/acceptance-tests.md) -- Tests that tell a faithful copy from a faulty one

_Hardware_

- [Frame and legs](rebuild/frame-and-legs.md) -- How to make body, legs, arm and gripper again
- [Frame: body parts](rebuild/frame-body-parts.md) -- Drawings and hole lists of every plate of the body
- [Frame: leg parts](rebuild/frame-leg-parts.md) -- Drawings and hole lists of the seven sheet parts of a leg
- [Frame: arm and gripper parts](rebuild/frame-arm-parts.md) -- Drawings and hole lists of every sheet part of the arm and the gripper
- [Frame: faces, bends and flat blanks](rebuild/frame-faces-and-blanks.md) -- Planes, bend radii and blank sizes of every sheet part
- [Frame: corrections, screws and pivots](rebuild/frame-screws-and-fits.md) -- What to change in the drawings before you cut, and how the parts are joined
- [Control board circuit](rebuild/control-board-circuit.md) -- How to make the control board again
- [Control board: nets and parts](rebuild/control-board-nets-and-parts.md) -- The complete lists behind the control board's circuit
- [Lidar and depth camera integration](rebuild/lidar-and-camera-integration.md) -- Which lidar and camera to buy, how to fit, wire and start them
- [Lidar driver: packets, turns and scans](rebuild/lidar-and-camera-lidar-driver.md) -- How to write the lidar's driver again
- [Camera driver: start, pictures and faults](rebuild/lidar-and-camera-camera-driver.md) -- How to write the depth camera's driver again
- [Servo set-up](rebuild/servo-setup.md) -- How to turn 24 new servos into the servos of this robot
- [Servo behavior and bus adapter](rebuild/servo-behavior-and-adapter.md) -- How a servo acts on commands, limits and faults, and how to reach it alone
- [Small devices](rebuild/small-devices-integration.md) -- Buy, make, mount and connect the small devices
- [Voice devices](rebuild/voice-devices.md) -- Buy or replace, mount and connect the voice box or the microphone array
- [Wiring harness](rebuild/wiring-harness.md) -- Make and lay every cable of the robot
- [Wiring harness: proofs and tests](rebuild/wiring-harness-tests.md) -- Prove each doubtful contact, then test the whole harness
- [Wiring harness: current limits](rebuild/wiring-harness-current-limits.md) -- What plugs, cables, fuse and battery can bear

_Control board firmware_

- [Control board firmware design](rebuild/control-board-firmware-design.md) -- Write the control board's program anew
- [Control board firmware: sensor, display and controls](rebuild/control-board-firmware-devices.md) -- How to write the firmware's jobs for the small devices

_The computer and its software base_

- [Computer system image](rebuild/computer-system-image.md) -- Turn NVIDIA's stock files into the robot's computer system
- [Computer system packages](rebuild/computer-system-packages.md) -- What is installed on the computer beyond NVIDIA's image
- [Computer system services and files](rebuild/computer-system-services-and-files.md) -- Services, device names and home folder of the computer
- [Start-up chain](rebuild/start-up-chain.md) -- Every unit and script between the kernel and a robot that stands ready
- [Start-up chain: first start of a memory card](rebuild/start-up-chain-first-start.md) -- Making the system partition fill a freshly written memory card
- [ROS 2 set-up](rebuild/ros-setup.md) -- The ROS 2 environment every program of the robot runs in
- [ROS 2 set-up: delivery settings](rebuild/ros-setup-delivery.md) -- How each message is delivered
- [ROS 2 set-up: processes and start order](rebuild/ros-setup-processes.md) -- Which program holds which nodes, and who waits for whom
- [Interface definitions](rebuild/interface-definitions.md) -- Every message and service type the maker defines
- [Third-party software](rebuild/third-party-software.md) -- Software of others that the maker built from source or changed
- [Third-party software: editor, picture marking, ROS 1](rebuild/third-party-software-tools.md) -- The rest of the source of others on the robot
- [Software without source](rebuild/software-without-source.md) -- Every part of the robot's software that exists only compiled or trained
- [Speech package](rebuild/speech-package.md) -- How to write the compiled Python package speech again
- [Depth camera library and USB protocol](rebuild/depth-camera-library.md) -- How to replace the compiled library of the depth camera
- [Helper scripts](rebuild/helper-scripts.md) -- How to write the maker's small scripts and set-up files again
- [Helper scripts: files the robot works without](rebuild/helper-scripts-spare-files.md) -- The maker's helper files that no program of the robot calls

_Settings, files and tools_

- [Settings and calibration](rebuild/settings-and-calibration.md) -- Every stored setting and every calibration of the robot
- [File formats](rebuild/file-formats.md) -- The form of every file that the robot's programs read or write
- [Camera calibrations](rebuild/camera-calibrations.md) -- The numbers that let programs see and grip
- [Desktop tools](rebuild/desktop-tools.md) -- How to write the maker's five window programs again
- [Desktop tools: color tool and picture collector](rebuild/desktop-tools-camera-programs.md) -- How to write the two window programs that show the camera again
- [Desktop tools: servo tool](rebuild/desktop-tools-servo-tool.md) -- How to write the window program that sets up one servo again
- [Settings of programs started by hand](rebuild/settings-and-calibration-programs-by-hand.md) -- What launch files hand to the programs outside the normal start
- [Settings and calibration: tests](rebuild/settings-and-calibration-tests.md) -- How to prove that your settings files equal the robot's

_The robot programs_

- [Launch tree](rebuild/launch-tree.md) -- Every launch file from power-on downwards
- [Board driver program](rebuild/board-driver-program.md) -- How to write the program that links ROS to the control board
- [Board driver library](rebuild/board-driver-library.md) -- How to write the Python library that speaks to the control board
- [Board driver: tests](rebuild/board-driver-tests.md) -- How to check a copy of the board driver without a robot
- [Servo program](rebuild/servo-program.md) -- How to write the program that moves all 24 servos
- [Servo program: trajectory actions](rebuild/servo-program-trajectory-actions.md) -- How the servo program plays a list of timed points
- [Walking program](rebuild/walking-program.md) -- How to write the program that makes the robot walk
- [Walking program: leg geometry](rebuild/walking-program-leg-geometry.md) -- How to write the leg calculation
- [Walking program: gaits](rebuild/walking-program-gaits.md) -- How to write the foot paths
- [Walking program: commands](rebuild/walking-program-commands.md) -- How to write what each message to the walking program does, step by step
- [Stored motion files](rebuild/stored-motion-files.md) -- How to write the stored motions and the program that plays them
- [Stored motion files: public copies and stairs](rebuild/stored-motion-files-public-and-described.md) -- How to get sixteen more of the stored motions
- [Manipulator kinematics program](rebuild/manipulator-kinematics-program.md) -- How to write the program that calculates arm positions
- [Manipulator kinematics program: tests](rebuild/manipulator-kinematics-program-tests.md) -- How to check a copy of the arm calculation
- [Gamepad and keyboard programs](rebuild/gamepad-and-keyboard-programs.md) -- How to write the two programs that drive the robot by hand
- [Robot description](rebuild/robot-description.md) -- How to write the robot's model file again
- [Launch tree: views on a screen](rebuild/launch-tree-views.md) -- How to write the launch files that show the robot on a screen
- [Mapping and navigation set-up](rebuild/mapping-and-navigation-setup.md) -- How to make the packages slam and navigation again
- [Mapping and navigation: maps and views](rebuild/mapping-and-navigation-maps-and-views.md) -- The files that mapping leaves behind and a person looks at
- [Mapping and navigation: repairs and tests](rebuild/mapping-and-navigation-tests.md) -- What a copy of the mapping and navigation files repairs, and how to test it
- [Maker's shared libraries](rebuild/maker-libraries.md) -- How to write the small Python modules that many of the robot's programs import
- [Maker's shared libraries: tests](rebuild/maker-libraries-tests.md) -- How to check a copy of the shared Python modules without a robot
- [Phone app and PC program](rebuild/phone-app-and-pc-program.md) -- How to replace the two programs that drive the robot from outside
- [App programs: package and launch files](rebuild/app-programs-launch-files.md) -- How the mode programs are packed and started
- [App programs: frame, lidar and balancing](rebuild/app-programs-lidar-line-tracking.md) -- How to write the frame of the app's modes, and the lidar and balancing modes
- [App programs: line following and object tracking](rebuild/app-programs-line-and-object.md) -- How to write the two modes that steer by a color in the camera picture
- [App programs: ball kicking and hand signs](rebuild/app-programs-kick-gestures-actions.md) -- How to write the app programs for ball kicking, hand signs and hand paths
- [App programs: ball kicking and hand signs, tests](rebuild/app-programs-kick-gestures-tests.md) -- How to check a copy of the kick and hand sign programs
- [App programs: dances](rebuild/app-programs-dances.md) -- How to write the program that plays the three dances
- [Picture helpers of the examples](rebuild/maker-libraries-picture-helpers.md) -- How to write the modules that single examples import
- [Voice helpers](rebuild/maker-libraries-voice-helpers.md) -- How to write the modules behind the voice programs

_Examples, voice and large models_

- [Example programs: the package, walking and posture](rebuild/example-programs-body-and-vision.md) -- How to write the package example and its walking and posture lessons
- [Example programs: camera pictures](rebuild/example-programs-camera-pictures.md) -- How to write the maker's examples for colors, printed tags and tracking
- [Example programs: camera pictures, tests](rebuild/example-programs-camera-pictures-tests.md) -- How to check a copy of the nine camera examples
- [Example programs: depth camera](rebuild/example-programs-depth-and-detection.md) -- How to write the examples that use the depth camera to walk or to grip
- [Example programs: shape sorting and volume](rebuild/example-programs-shapes-and-volume.md) -- How to write the examples that tell balls, boxes and cylinders apart in depth
- [Example programs: object detection](rebuild/example-programs-object-detection.md) -- How to write the programs that name things with a trained network
- [Example programs: hands, faces and bodies](rebuild/example-programs-hands-and-bodies.md) -- How to write the five MediaPipe examples
- [Example programs that carry objects](rebuild/example-programs-transport.md) -- How to write the examples that fetch and carry a block
- [Example programs that carry objects: picking a block](rebuild/example-programs-transport-picking.md) -- How the carrying examples see, approach, grip and put down a block
- [Example programs that carry objects: tests for picking a block](rebuild/example-programs-transport-picking-tests.md) -- How to check a copy of automatic_pick and intelligent_pick
- [Example programs that carry objects: what to repair](rebuild/example-programs-transport-repairs.md) -- Repairs for a copy of the carrying examples
- [Voice programs](rebuild/voice-programs.md) -- How to write the programs that walk on spoken orders
- [Voice programs: tests](rebuild/voice-programs-tests.md) -- How to check a copy of the voice programs without a voice unit or a robot
- [Large-model programs: speech and answers](rebuild/large-model-programs.md) -- How to write the three programs behind every spoken dialogue
- [Large-model programs: walking and seeing](rebuild/large-model-programs-walking-and-seeing.md) -- How to write the five spoken examples that walk, follow and look
- [Large-model programs: places and carrying](rebuild/large-model-programs-places-and-carrying.md) -- How to write the spoken programs that walk to places and carry things
- [Large-model programs: the pick-up program](rebuild/large-model-programs-the-pick-up-program.md) -- How to write automatic_pick
- [Large-model programs: function calling](rebuild/large-model-programs-functions-and-demonstrations.md) -- How to let a language model call the robot's functions one by one
- [Large-model programs: the small demonstrations](rebuild/large-model-demonstrations.md) -- How to write the 21 small programs that show the package speech

**[Teardown](teardown/README.md)** -- Some things about the robot can only be found by opening it, and the examined robot has not been opened yet.

- [Teardown plan](teardown/teardown-plan.md) -- How to take the robot apart and put it back working
- [Teardown photographs and measurements](teardown/teardown-photographs-and-measurements.md) -- How to photograph, measure and publish what a teardown shows
- [Teardown record](teardown/teardown-record.md) -- The log of a teardown, read backward to refit the robot _(outline)_
- [Refitting and first power-on](teardown/refitting-and-first-power-on.md) -- Layers 10 to 12 of the teardown
<!-- END GENERATED -->

To correct or add a fact, see [contributing](CONTRIBUTING.md); it also explains the folders [evidence](evidence/README.md),
[images](images/README.md), [examples](examples/README.md) and [upstream](upstream/README.md). To report a weakness of the robot, or something private in
these files, see [security](SECURITY.md). The [license](LICENSE.md) is CC BY 4.0 for text and data and MIT for scripts.
