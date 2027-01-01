# Rebuild

Most of a ROSpider can be bought or downloaded, and this part says how to make, write and set up the rest. The other parts of the
documentation say what the robot is and how to use it. This one describes how its custom pieces work inside, so that an engineer
who has never seen the maker's code or drawings can make them anew: the frame, the control board with its program, the small expansion board, and the
programs. The maker publishes most of the programs under a license that lets you use them as they are; three libraries exist only
in compiled form.

The parts meet at a few fixed points, such as the packets on the serial line and the numbers of the servos. As long as each piece keeps these points, the
pieces can be made side by side, by different people, and tested alone. The work therefore runs from single parts on a bench to a robot on a stand, and only then to the
floor, as the drawing shows. The pages below follow the robot from the metal inward: hardware, the control board's program, the computer and its software base, settings and files, the robot's programs, and last
the examples with the spoken programs. Nobody has built a robot from this description yet.

```mermaid
flowchart TB
  buy[Buy servos, computer, sensors, battery] --> bench[Test each part alone on a bench]
  make[Make frame, boards, cables] --> bench
  write[Write or download firmware, container, programs] --> bench
  bench --> servos[Set up the 24 servos one at a time]
  servos --> join[Assemble]
  join --> stand[Start on a stand and compare]
  stand --> floor[Walk on the floor]
```

- To see what a whole robot takes and in which order, read [what a rebuild takes](rebuild-overview.md).
- To order parts, use the [bill of materials](bill-of-materials.md).
- To replace one piece of an existing robot, go to its page under "Hardware", "The computer and its software base" or "The robot programs".
- To write the robot's programs, read their group in its order. It begins with the [launch files](launch-tree.md) that start them all, follows a movement up from the [board driver](board-driver-program.md) to the walking program, and ends with the modes of the phone app. The maker's lessons and the spoken programs, without which the robot also walks, begin at [the package of the examples](example-programs-body-and-vision.md).
- To bring a robot made from parts to its first steps, follow [from parts to a walking robot](commissioning.md).
- To check a copy, run the [tests against the original](acceptance-tests.md).

<!-- BEGIN GENERATED index part=rebuild -->
## Start here

- [What a rebuild takes](rebuild-overview.md) -- What you buy, make and write to build the robot again -- which code may be used as it is, the order of the work, what each part must keep so that the others work with it, and what this spec cannot tell.
- [Bill of materials](bill-of-materials.md) -- Everything one robot needs, with type, number and what a replacement must keep -- boards, servos, sensors, power, metal parts, cables, screws, accessories and programs, and what is not known about each.
- [First movements: directions, travel and a program](commissioning-joints.md) -- What each joint must do when it first moves -- direction and standing count of every servo, how far a joint may go, a posture in which the robot can be switched off, and a program that moves one joint and reads the state of all 24 servos.
- [From parts to a walking robot](commissioning.md) -- The first power-on of a robot made from parts, step by step -- control board, firmware, servo set-up, horns at count 500, assembly, computer, programs, first start on a stand, first steps.
- [Fill the container](commissioning-container.md) -- The order in which the container gets its content -- base system, account, ROS and Python packages, three workspaces, shell files, the command that makes it, and the list of files that must be there before the robot's first start.
- [Check a rebuilt robot against the original](acceptance-tests.md) -- Tests that tell a faithful copy from a faulty one -- for each what to do, what the examined robot gave or its code promises, and the limit within which a copy passes, from supplies and servos to a measured walk.

## Hardware

- [Frame and legs](frame-and-legs.md) -- How to make body, legs, arm and gripper again -- parts list, joint tree with every fixed place, room for battery and boards, what is screwed to what, order of assembly, measures to check.
- [Frame: body parts](frame-body-parts.md) -- Drawings and hole lists of every plate of the body -- bottom plate, deck, panels, arm tower, turntable with its bearing, back wall and top plate, each with outline, bends and what screws into what.
- [Frame: leg parts](frame-leg-parts.md) -- Drawings and hole lists of the seven sheet parts of a leg -- hip bracket, upper leg, lower leg and foot, with outline, bends, fork widths and the place of every servo hole.
- [Frame: arm and gripper parts](frame-arm-parts.md) -- Drawings and hole lists of every sheet part of the arm and the gripper -- shoulder, arm boxes, forks, wrist, gripper plate, gear links and jaws, with gear data, pivot places and how the gripper moves.
- [Frame: faces, bends and flat blanks](frame-faces-and-blanks.md) -- Planes, bend radii and blank sizes of every sheet part -- on which side of each face the metal lies, how to work out a flat blank, and how to check it before you cut.
- [Frame: corrections, screws and pivots](frame-screws-and-fits.md) -- What to change in the drawings before you cut, and how the parts are joined -- corrected holes and widths, screw lengths, where the thread goes, the turntable on the bench, and the pins of the gripper.
- [Control board circuit](control-board-circuit.md) -- How to make the control board again -- its circuits and what to watch in each, supplies, reset and loader, servo bus, outline and sockets, copper, and bench tests with expected values.
- [Control board: nets and parts](control-board-nets-and-parts.md) -- The complete lists behind the control board's circuit -- every net with its contacts, every resistor, capacitor and coil, pin names of the chips, places, sizes and voltage ratings of parts.
- [Lidar and depth camera integration](lidar-and-camera-integration.md) -- Which lidar and camera to buy, how to fit, wire and start them -- hole patterns, bracket, cables, drivers, launch files, the true geometry of the depth picture, tests with expected results.
- [Lidar driver: packets, turns and scans](lidar-and-camera-lidar-driver.md) -- How to write the lidar's driver again -- from bytes to packets, from packets to a turn, the cleaning, the scan message with every rounding, what happens on errors, and tests with expected results that need no lidar.
- [Camera driver: start, pictures and faults](lidar-and-camera-camera-driver.md) -- How to write the depth camera's driver again -- its steps at the start, what it publishes for each set of pictures, the layout of the points, what each fault does, and tests with expected results.
- [Servo set-up](servo-setup.md) -- How to turn 24 new servos into the servos of this robot -- shafts and horns, stored settings with every packet, a set-up program, mounting, trimming, and tests of the result.
- [Servo behavior and bus adapter](servo-behavior-and-adapter.md) -- How a servo acts on commands, limits and faults, and how to reach it alone -- rules of behavior, delays and errors for a simulation, two adapter circuits without the control board, tests of a packet library.
- [Small devices](small-devices-integration.md) -- Buy, make, mount and connect the small devices -- display, motion sensor, buzzer, lights, buttons, gamepad and the expansion board, with their data formats and tests.
- [Voice devices](voice-devices.md) -- Buy or replace, mount and connect the voice box or the microphone array -- the port name, every message byte by byte, the box's own firmware, sound, holes and tests.
- [Wiring harness](wiring-harness.md) -- Make and lay every cable of the robot -- battery pack and its lead, supply of the computer, servo chains, sensor cables, USB tree, wire thickness, places of the sockets.
- [Wiring harness: proofs and tests](wiring-harness-tests.md) -- Prove each doubtful contact, then test the whole harness -- eleven measurements before a cable is joined and nine steps after it, with the value that each must show.
- [Wiring harness: current limits](wiring-harness-current-limits.md) -- What plugs, cables, fuse and battery can bear -- the weakest plugs, a second feed for the arm, the load on the computer's cable, how the fuse and the pack's own protection share the work.

## Control board firmware

- [Control board firmware design](control-board-firmware-design.md) -- Write the control board's program anew -- start-up, clocks, pins, tasks, serial link, servo bus with every subcommand, hobby servo replies and failures, step by step, with tests.
- [Control board firmware: sensor, display and controls](control-board-firmware-devices.md) -- How to write the firmware's jobs for the small devices -- motion sensor, battery, light, buzzer, buttons, display and gamepad, step by step with every register, byte and time, and tests.

## The computer and its software base

- [Computer system image](computer-system-image.md) -- Turn NVIDIA's stock files into the robot's computer system -- built-in memory, card slot, card image, packages, account, sound, swap, Docker, home folder, with tests for a copy.
- [Computer system packages](computer-system-packages.md) -- What is installed on the computer beyond NVIDIA's image -- how the two package lists differ, what the robot needs of it, which archive each package came from, and what to leave out.
- [Computer system services and files](computer-system-services-and-files.md) -- Services, device names and home folder of the computer -- what to switch off, which device rules to write, what lies in /home/ubuntu, and who makes the network.
- [Start-up chain](start-up-chain.md) -- Every unit and script between the kernel and a robot that stands ready -- exact settings, waits, order, failures and stop, written so that you can make them again, with tests for a copy.
- [Start-up chain: first start of a memory card](start-up-chain-first-start.md) -- Making the system partition fill a freshly written memory card -- the unit and the script, each step, what can go wrong, a simpler way, and tests on a file instead of a card.
- [ROS 2 set-up](ros-setup.md) -- The ROS 2 environment every program of the robot runs in -- versions, set-up files, messaging library, delivery settings, names, processes, and the complete graph at power-on.
- [ROS 2 set-up: delivery settings](ros-setup-delivery.md) -- How each message is delivered -- which ends repeat a lost message, how many wait, what ROS 2 sets by itself, the public programs, and more shared memory for the pictures.
- [ROS 2 set-up: processes and start order](ros-setup-processes.md) -- Which program holds which nodes, and who waits for whom -- threads, helper nodes that never answer, the services each program waits for at the start, and what the programs log.
- [Interface definitions](interface-definitions.md) -- Every message and service type the maker defines -- each field with its place, exact data type and unit, how to build the seven packages, and bytes to check a copy against.
- [Third-party software](third-party-software.md) -- Software of others that the maker built from source or changed -- each project with its exact commit, every edit with a command that repeats it, how each workspace was built, and how to prove a copy by checksums.
- [Third-party software: editor, picture marking, ROS 1](third-party-software-tools.md) -- The rest of the source of others on the robot -- the text editor and its add-ons, the program for marking training pictures with its two edits, the shell's look and the unused ROS 1 folder, each with its commit.
- [Software without source](software-without-source.md) -- Every part of the robot's software that exists only compiled or trained -- what to buy, fetch, train or write instead, with interfaces, model classes and tensor shapes, the wrapper for spoken commands, and tests with expected results.
- [Speech package](speech-package.md) -- How to write the compiled Python package speech again -- every call with its arguments and defaults, what goes to each service, how long listening lasts, which microphone and loudspeaker are used, and tests with expected results.
- [Depth camera library and USB protocol](depth-camera-library.md) -- How to replace the compiled library of the depth camera -- the calls its driver makes, the packets on the USB cable byte by byte, the picture message, the calibration block, and the steps from raw pictures to what the driver publishes.
- [Helper scripts](helper-scripts.md) -- How to write the maker's small scripts and set-up files again -- the call into the container, the stop script, the SLAM and Navigation starters, tool starters, device rules and desktop icons, each step by step.
- [Helper scripts: files the robot works without](helper-scripts-spare-files.md) -- The maker's helper files that no program of the robot calls -- the USB sound script, the list of commands, the starters for a robot without a container, and two scripts not to run.

## Settings, files and tools

- [Settings and calibration](settings-and-calibration.md) -- Every stored setting and every calibration of the robot -- where each one lives, its form, who reads it and when, the values of the examined robot as an example, how to measure your own, and tests.
- [File formats](file-formats.md) -- The form of every file that the robot's programs read or write -- which program writes it, keys, types, units, an example of each, what a reader insists on, and how to prove a copy.
- [Camera calibrations](camera-calibrations.md) -- The numbers that let programs see and grip -- color limits, distances to the ground, grip places, picture regions, lenses and the corrections inside programs, with examples, how to measure yours, and tests.
- [Desktop tools](desktop-tools.md) -- How to write the maker's five window programs again -- what they share, the way to the servos, then the settings program and the motion editor with each control, step, wait, message and file, and tests.
- [Desktop tools: color tool and picture collector](desktop-tools-camera-programs.md) -- How to write the two window programs that show the camera again -- tuning the color limits and saving training pictures, each step, control, message and file, a library clash, and tests.
- [Desktop tools: servo tool](desktop-tools-servo-tool.md) -- How to write the window program that sets up one servo again -- its controls, what Read, Setting and Default do step by step, every message, the packets in their order, and tests.
- [Settings of programs started by hand](settings-and-calibration-programs-by-hand.md) -- What launch files hand to the programs outside the normal start -- the parameters of the examples, the voice and language model programs and mapping in one place, the node name of each, and a way to check yours.
- [Settings and calibration: tests](settings-and-calibration-tests.md) -- How to prove that your settings files equal the robot's -- hashes for the files that programs write, value sums for the others, a test of the motion sensor's calculation, and checks on the robot.

## The robot programs

- [Launch tree](launch-tree.md) -- Every launch file from power-on downwards -- its arguments, what it hands on, each program it starts with name, settings, renamed topics and conditions, the position filter's settings, and tests for a copy.
- [Board driver program](board-driver-program.md) -- How to write the program that links ROS to the control board -- its library, threads, queues, start, every message turned into bytes and back, stop and failures.
- [Board driver library](board-driver-library.md) -- How to write the Python library that speaks to the control board -- opening the port, receive thread, packet reader, decoding of reports, sending commands, servo reads, and all constants.
- [Board driver: tests](board-driver-tests.md) -- How to check a copy of the board driver without a robot -- the exact packet for each message, the result of each report and servo read, values it must refuse, and ten tests of the running node.
- [Servo program](servo-program.md) -- How to write the program that moves all 24 servos -- its nodes, settings, start, angle conversion, limits, reported states, launch file, and tests with expected results.
- [Servo program: trajectory actions](servo-program-trajectory-actions.md) -- How the servo program plays a list of timed points -- the checks before a goal moves anything, the timing of each point, results, several goals, canceling, and tests with expected results.
- [Walking program](walking-program.md) -- How to write the program that makes the robot walk -- its nodes, interfaces, start, working loop, joining of walks, postures and stances, failures, and tests with expected results.
- [Walking program: leg geometry](walking-program-leg-geometry.md) -- How to write the leg calculation -- hip places, link lengths, foot place to joint angles to servo counts, shifting and tilting the body, and the eight stances, with worked results to test a copy.
- [Walking program: gaits](walking-program-gaits.md) -- How to write the foot paths -- the order of the feet, the path of each sixth of a counted step, turning, and walking at a velocity, with every constant and worked results to test a copy.
- [Walking program: commands](walking-program-commands.md) -- How to write what each message to the walking program does, step by step -- walks, velocities, stances, body posture, single legs, stored motions, the Python classes, and tests with expected results.
- [Stored motion files](stored-motion-files.md) -- How to write the stored motions and the program that plays them -- file format, player, start pose, stop, how the motions are built up, and how to check a file made again.
- [Stored motion files: public copies and stairs](stored-motion-files-public-and-described.md) -- How to get sixteen more of the stored motions -- seven motions made exactly from the maker's openly licensed files, with the recipe, and the stair motions described by what they do.
- [Manipulator kinematics program](manipulator-kinematics-program.md) -- How to write the program that calculates arm positions -- its services, the arm's geometry, both directions of the calculation as formulas, the search for a pitch, counts and angles, and failures.
- [Manipulator kinematics program: tests](manipulator-kinematics-program-tests.md) -- How to check a copy of the arm calculation -- requests to its services, direct calls, the order of the pitch search and random positions, each with the result that must follow.
- [Gamepad and keyboard programs](gamepad-and-keyboard-programs.md) -- How to write the two programs that drive the robot by hand -- every stick, button and key with the messages it sends, speeds, repeat, stop, arm mode, start-up, faults, and tests with expected messages.
- [Robot description](robot-description.md) -- How to write the robot's model file again -- all 51 links and 50 joints with exact numbers, shapes, masses, the programs that turn joint angles into frames, the whole tree of frames, and tests with expected places.
- [Launch tree: views on a screen](launch-tree-views.md) -- How to write the launch files that show the robot on a screen -- the model with sliders, the lidar's scan, the tilt of the motion sensor, the program that turns the tilt into a frame, and the three view files.
- [Mapping and navigation set-up](mapping-and-navigation-setup.md) -- How to make the packages slam and navigation again -- every launch file step by step, every setting of slam_toolbox, Nav2, RTAB-Map and the lidar odometry, and what goes wrong in the original.
- [Mapping and navigation: maps and views](mapping-and-navigation-maps-and-views.md) -- The files that mapping leaves behind and a person looks at -- form and place of the maps, a first map by hand, the program map_save, and the eight view files of RViz with every display.
- [Mapping and navigation: repairs and tests](mapping-and-navigation-tests.md) -- What a copy of the mapping and navigation files repairs, and how to test it -- the list of repairs, two small programs that the original lacks, and tests with expected results.
- [Maker's shared libraries](maker-libraries.md) -- How to write the small Python modules that many of the robot's programs import -- every module and where it is described, and the shared helpers sdk and app.common function by function.
- [Maker's shared libraries: tests](maker-libraries-tests.md) -- How to check a copy of the shared Python modules without a robot -- calls with the exact results that must follow, and a table of the inputs for which a good copy differs from the original on purpose.
- [Phone app and PC program](phone-app-and-pc-program.md) -- How to replace the two programs that drive the robot from outside -- every message that the app WonderNex and the program RoSpider Terminal send, with ranges, first values, dangers and a test.
- [App programs: package and launch files](app-programs-launch-files.md) -- How the mode programs are packed and started -- the package app, one launch file for each mode, the argument debug, the file that starts them at power-on, and tests.
- [App programs: frame, lidar and balancing](app-programs-lidar-line-tracking.md) -- How to write the frame of the app's modes, and the lidar and balancing modes -- services, replies, start, heartbeat, debug mode, every rule and constant, and tests.
- [App programs: line following and object tracking](app-programs-line-and-object.md) -- How to write the two modes that steer by a color in the camera picture -- choosing a color, searching the picture step by step, the rules that turn a place into a velocity, and tests.
- [App programs: ball kicking and hand signs](app-programs-kick-gestures-actions.md) -- How to write the app programs for ball kicking, hand signs and hand paths -- every request and reply, the picture steps, rules, motions and times.
- [App programs: ball kicking and hand signs, tests](app-programs-kick-gestures-tests.md) -- How to check a copy of the kick and hand sign programs -- inputs with the exact messages that must follow, from finger angles to the three foot places.
- [App programs: dances](app-programs-dances.md) -- How to write the program that plays the three dances -- its messages, start and stop, every step, tilt, arm place and time of each dance, with tests.
- [Picture helpers of the examples](maker-libraries-picture-helpers.md) -- How to write the modules that single examples import -- keeping object names, drawing MediaPipe results, reading 3-D models, two object followers, and the unused hand finder -- with tests.
- [Voice helpers](maker-libraries-voice-helpers.md) -- How to write the modules behind the voice programs -- the wake word link of the two voice units byte by byte, the player of spoken answers, and the shared settings of the language model programs.

## Examples, voice and large models

- [Example programs: the package, walking and posture](example-programs-body-and-vision.md) -- How to write the package example and its walking and posture lessons -- package, launch files, 14 programs with every value they send, tests; leads to the camera examples.
- [Example programs: camera pictures](example-programs-camera-pictures.md) -- How to write the maker's examples for colors, printed tags and tracking -- nine programs, among them the color finder and the tag finder that other examples need, with interfaces, steps, constants, repairs.
- [Example programs: camera pictures, tests](example-programs-camera-pictures-tests.md) -- How to check a copy of the nine camera examples -- colored shapes, lines, printed tags, and the velocities and servo counts that must follow from them.
- [Example programs: depth camera](example-programs-depth-and-detection.md) -- How to write the examples that use the depth camera to walk or to grip -- what all five share, from a pixel to the arm, fall prevention, bridge crossing, follow and grab, with every constant and tests.
- [Example programs: shape sorting and volume](example-programs-shapes-and-volume.md) -- How to write the examples that tell balls, boxes and cylinders apart in depth -- finding shapes in the depth picture, sorting them with the arm, working out their volume, with every constant and tests.
- [Example programs: object detection](example-programs-object-detection.md) -- How to write the programs that name things with a trained network -- the detector yolo_node, the demonstration for your own model, and waste sorting, with topics, constants, set-up mode and tests.
- [Example programs: hands, faces and bodies](example-programs-hands-and-bodies.md) -- How to write the five MediaPipe examples -- hand joints, finger drawing, hand signs that start motions, the arm that follows a face, the front legs that copy a person -- with rules, constants and tests.
- [Example programs that carry objects](example-programs-transport.md) -- How to write the examples that fetch and carry a block -- automatic_pick, navigation_transport, intelligent_pick and intelligent_transport: files, launch files, services, states and the walk between places.
- [Example programs that carry objects: picking a block](example-programs-transport-picking.md) -- How the carrying examples see, approach, grip and put down a block -- the state of automatic_pick and intelligent_pick, picture search, walking law, place formulas, arm poses, constants, tests.
- [Example programs that carry objects: tests for picking a block](example-programs-transport-picking-tests.md) -- How to check a copy of automatic_pick and intelligent_pick -- pictures, speeds, turning, counts and servo positions with the results that must follow.
- [Example programs that carry objects: what to repair](example-programs-transport-repairs.md) -- Repairs for a copy of the carrying examples -- time limits, refused and overlapping requests, a failed grip, the looking pose, lost pictures, the stop at the end, second goals.
- [Voice programs](voice-programs.md) -- How to write the programs that walk on spoken orders -- the two voice units, wake word, recognition, every text and beep, what each order makes the robot do, launch files.
- [Voice programs: tests](voice-programs-tests.md) -- How to check a copy of the voice programs without a voice unit or a robot -- bytes and texts, angles, replies of the recognizer, and which walk each order must send.
- [Large-model programs: speech and answers](large-model-programs.md) -- How to write the three programs behind every spoken dialogue -- listening, asking a language model, speaking -- with topics, services, models, sounds, launch files and the course of one dialogue.
- [Large-model programs: walking and seeing](large-model-programs-walking-and-seeing.md) -- How to write the five spoken examples that walk, follow and look -- what each tells the model, the form of the answer, every walking value, the box from the model, and tests.
- [Large-model programs: places and carrying](large-model-programs-places-and-carrying.md) -- How to write the spoken programs that walk to places and carry things -- the plan, the tables of places, the helper navigation_controller, the box from the model, launch files, tests.
- [Large-model programs: the pick-up program](large-model-programs-the-pick-up-program.md) -- How to write automatic_pick -- finding a color, the walking rule, geometry, arm poses, learning the pixels, the basket version automatic_transport, and tests.
- [Large-model programs: function calling](large-model-programs-functions-and-demonstrations.md) -- How to let a language model call the robot's functions one by one -- the exchange, the eleven functions with their arguments, places, gripping, launch files, faults, and tests.
- [Large-model programs: the small demonstrations](large-model-demonstrations.md) -- How to write the 21 small programs that show the package speech -- models, services, pictures, sounds, the two dialogues, and tests.
<!-- END GENERATED -->
