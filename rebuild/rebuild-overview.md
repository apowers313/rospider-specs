<!--
title: What a rebuild takes
description: "What you buy, make and write to build the robot again -- which code may be used as it is, the order of the work, what each part must keep so that the others work with it, and what this spec cannot tell."
part: rebuild
status: draft
order: 1
group: Start here
-->
# What a rebuild takes

A rebuild joins bought servos, a bought computer and bought sensors with a metal frame and two circuit boards that you make, and brings them to life with
programs that you mostly download. The programs run on the computer in a container, a closed-off second system. The program of the control board, the board that
drives the servos, you write yourself. Three libraries exist only in compiled form, so a computer of another kind needs new ones. Remember one rule: the
parts meet at a few fixed points, such as the packets on the serial line. A part that keeps its points may be different inside, so different people
can make the parts side by side.

This page rests on the maker's code, schematic and documents and on readings of one robot. **Nobody has built a robot from it yet.** What the spec
still cannot tell stands under [what you will have to decide yourself](#what-you-will-have-to-decide-yourself).

Read first: [system overview](../overview/system-overview.md), for what the parts are and do.

The drawing shows the parts and the points at which they meet. A thick border marks what you make or write, unless you use the maker's own part or file.

```mermaid
flowchart TB
  subgraph computer ["Computer, with NVIDIA's system"]
    subgraph container ["Container with ROS 2"]
      closed["Three closed<br/>libraries"] -- "joint angles" --> programs["Robot programs"]
    end
  end
  camera[Depth camera] -- USB --> computer
  lidar[Lidar] -- serial --> small["Expansion board"]
  small -- "40-pin header" --> computer
  programs <-- "packets,<br/>USB serial" --> firmware
  subgraph board ["Control board"]
    firmware["Its program"]
  end
  battery[Battery] -- "battery voltage" --> board
  board -- "5 V" --> computer
  firmware -- "text, I2C" --> display[Display]
  firmware -- "servo bus" --> servos[24 servos]
  servos -- "horns at<br/>count 500" --> frame["Body, legs, arm"]
  classDef own stroke-width:4px
  class frame,board,small,firmware,closed own
```

## How the parts fit together

A walking command passes the programs, the control board, a servo and the frame, so it shows where they meet. Your program publishes a message on `/controller/traveling`, a
topic, that is a named channel of ROS 2, the messaging system of the robot's programs. The walking program (`/controller`) turns the message into 18 joint
angles about every 22 ms. It sends them on `/servo_controller` as counts, the servo's unit of position: 1000 counts are 240 degrees.

The servo program (`/controller_manager`) limits each count to 0 to 1000 and passes it on. The board driver (`/ros_robot_controller`) packs
all of them into one packet on the serial line `/dev/rrc`. The control board's own program, its firmware, unpacks the packet. Over the servo bus, one wire that all servos share, it tells each
servo the count and the time.

A servo obeys only the commands that carry its own number, its ID. It turns its horn, the disc on its shaft, and the bracket on the horn moves the leg. The leg's
angle is right only if the horn was mounted while the servo stood at count 500, the middle of its travel.

This has three consequences for a rebuild:

- **Test each meeting point before you add the next part.** A wrong byte, a wrong ID and a horn that sits one tooth off all show as the same symptom, a leg in the wrong place.
- **Whoever builds one part needs only the meeting points of that part,** not the inside of its neighbors.
- **Both sides must be built to the same description.** The table names it for each meeting point. Find the rows with your part in the first column:

| Where parts meet | What both sides must keep | Exact description |
|---|---|---|
| your program and the walking program | names, types, units and gait numbers (the codes for ways of walking and for stances) of the topics | [walking](../api/walking.md), [interface definitions](interface-definitions.md) |
| walking, arm and servo programs | servo ID, 0 to 1000 counts for 240 degrees, time in seconds | [servo control](../api/servo-control.md) |
| computer and control board: data | packets, checksum, 1000000 baud, reset lines (RTS and DTR) off | [serial protocol](../api/control-board-serial-protocol.md) |
| control board and computer: supply | 5 V, plug and polarity | [power](../hardware/power.md) |
| control board and servos | half-duplex bus (one wire for both directions) at 115200 baud | [servo bus protocol](../api/servo-bus-protocol.md) |
| servo and frame | horn mounted at count 500, direction of each joint | [commissioning](commissioning.md#5-put-the-horns-on-at-count-500) |
| motion sensor and body | x to the right, y ahead, z up | [IMU](../hardware/imu.md#mounting-and-axes) |
| computer and devices | the names `/dev/rrc` and `/dev/lidar`, USB numbers | [configuration](../software/configuration.md#stable-device-names) |
| computer and container | shared folders, device access, account `ubuntu` | [container](../software/container.md#set-up) |

How this is known: the maker's code, read along this path; the 22 ms and the walk itself were measured on 2026-12-28.

## What is bought, what is made, what is written

Each part between these points comes to you in one of three ways: you buy it, you make it, or you write or download it. The table says which, and where to read on. Exact types and versions stand on the pages in the last column.

| Part | How you get it | Told on |
|---|---|---|
| Servos, computer, sensors, battery, plugs | buy; the [bill of materials](bill-of-materials.md) names type and rating | the pages under [hardware](../hardware/README.md) |
| Body, legs, arm | make, or buy a kit without a computer | [frame and legs](frame-and-legs.md) |
| Control board | make | [its circuit](control-board-circuit.md) |
| Expansion board and other small devices | make a board with two buttons, a light and a socket for the lidar, or buy the maker's | [small devices](small-devices-integration.md) |
| Cables | make or buy | [wiring harness](wiring-harness.md) |
| Program of the control board | write | [its design](control-board-firmware-design.md) |
| System of the computer | download NVIDIA's, then set it up | [computer system image](computer-system-image.md), [its services and files](computer-system-services-and-files.md), [start-up chain](start-up-chain.md), [helper scripts](helper-scripts.md) |
| Container | build from Ubuntu 22.04 and package archives that still hold the versions of a given day | [fill the container](commissioning-container.md), [the container](../software/container.md), [ROS set-up](ros-setup.md), [third-party software](third-party-software.md) |
| Robot programs | use the maker's public code, or write them | the [program pages](#the-programs-one-by-one) |
| The three closed libraries, for the legs and the arm | use the maker's compiled files, or write them | [walking program](walking-program.md), [manipulator kinematics](manipulator-kinematics-program.md), [software without source](software-without-source.md) |

The kit is the shortcut past the hard rows: it is the maker's assembled robot without a computer, so frame, control board and servos come with it. Whether the maker sells the control board, the expansion board or the frame alone is not known.

How this is known: the parts from [components](../hardware/components.md); what is public from the maker's code repository and download folder. The maker's staff
declined to publish the source of the libraries in [a forum reply](../overview/references.md#maker-forum-topic-542).

## The maker's code may be used as it is

The largest row of that table, the robot programs, is also the one that can cost you least: **you do not have to write them again.** The maker publishes most of them on GitHub
([Hiwonder's code](../overview/references.md#maker-code)) under the MIT license, which allows use, change and sale if the license text goes with it. The
packages that drive the control board, the servos, the gaits and the arm are there, and they are the same files as on the examined robot.

This part of the spec describes the programs all the same, for two uses: to write them anew without the maker's code, and to build what the
public code lacks. The table lists what it lacks and what to do about it:

| Missing in the public code | What to do |
|---|---|
| The program of the control board | Write it. The [file that the maker publishes](../software/control-board-firmware.md#the-published-file-and-the-examined-board) misreads the move commands of the maker's own programs, so do not load it. No other finished one was found |
| Source of the leg library `kinematics.so` and the arm libraries `forward_kinematics.so`, `inverse_kinematics.so` | The compiled files are in the repository, for a 64-bit ARM processor and Python 3.10 only. For another computer, write them, from [leg geometry](walking-program-leg-geometry.md) and [manipulator kinematics program](manipulator-kinematics-program.md) |
| Programs and services on the computer itself: start script, network choice, buttons, desktop tools | Write them; see [start-up chain](start-up-chain.md) and [desktop tools](desktop-tools.md) |
| The recipe of the container, and the versions in it | Use the [recipe of this spec](commissioning-container.md#steps-1-to-6-as-one-recipe), which nobody has run yet |
| Packages of others that the maker uses, a few of them changed | [Third-party software](third-party-software.md) |
| Stored motions, also `init`, the pose taken at every start | [Stored motion files](stored-motion-files.md) |
| The maker's changes for the Jetson Nano: object detection without a graphics processor, lighter navigation settings | [Detection examples](example-programs-object-detection.md), [mapping and navigation set-up](mapping-and-navigation-setup.md) |
| Calibration of your unit | Measure your own; see [settings and calibration](settings-and-calibration.md). The public code holds values, but they belong to another unit, so never copy them |

Plan the first row early, because without that program no servo can be set up, and it is a job for somebody who has written firmware before. The [design page](control-board-firmware-design.md) gives every task of it. It also links the maker's source for sister boards, for reading only, since no license was found for it.

The first row concerns finished robots too. If your control board came from the maker, leave the program in it alone:

<!-- BEGIN GENERATED hazards id=flashing-control-board form=short -->
- HAZARD: Do not write firmware to the control board, not even the file that the maker publishes for the ROSpider. ([full text](../hardware/control-board.md#firmware-start-up-mode-and-recovery))
<!-- END GENERATED -->

Before you take a file, check two things. The first is its license. Three packages state Apache-2.0 instead of MIT, and compiled voice libraries of other companies lie in the same repository
([notice](../NOTICE.md)). Whether the MIT license covers the three compiled motion libraries is an open question. The license file stands at the top of the repository and excepts nothing, but the manifests of the packages that hold them, `kinematics` and `arm_kinematics`, leave their own license field unfilled. The files on the robot that differ from the public ones are under no such license: they came with the system image, whose
[terms](../overview/references.md#maker-system-image-notice) forbid passing them on.

The second is whether it fits. The public code is a mix for several
computers, and more than 100 of its files differ from the robot's ([comparison](../software/ros2-workspace.md#the-robots-copy-is-not-the-public-copy)). So read
the page of a program before you take its public file.

How this is known: the license file and the files of the public repository, commit 0df6245, compared by checksum with the examined robot. This is a reading of the
terms, not legal advice.

## The order of the work

With every part assigned to buying, making or writing, the question is where to begin. The order below lets you test every part before the next one hides it. Nobody has carried it out.

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

1. **Order** the servos, the computer and the sensors first. Their real sizes decide holes and plugs, and you can compare them with the
   [bill of materials](bill-of-materials.md) before any metal is cut.
2. **Make** the control board and the frame, **write** the firmware, and **build** the container on any computer that can build for 64-bit ARM. These
   jobs can run side by side.
3. **Bring up on the bench**, each alone: the control board on a bench supply, then one servo on it, then lidar, camera and every cable. The lidar must be
   proved now, because its screws are out of reach once the body is closed. The computer with the container can follow at any time before step 6.
4. **Set up the servos** one at a time: ID, limits, count 500, horn.
5. **Assemble**, first the frame with its servos, then boards, sensors, cables, battery.
6. **Start** on a stand with the feet in the air, because a fault in a new program moves many strong servos at once. Compare with the original, and only then let the robot walk on the floor.

Steps 3 to 6 are told in detail on [from parts to a walking robot](commissioning.md), the comparison on
[check a rebuilt robot against the original](acceptance-tests.md).

If you already have a part of the robot, start further on:

- **A kit bought without a computer** needs the computer, its system, the container and the programs.
- **A complete kit whose memory card is lost** needs the same system, container and programs on a new card. Keep the computer module's built-in storage as it is, because the computer [starts from it](../software/storage-and-boot.md#what-starts-from-where).

How this is known: the order is this spec's advice, put together from the pages it links to. That the module starts from its built-in storage was measured on 2026-12-30.

## The programs, one by one

The programs have an order of their own. After a normal start 26 programs keep running ([start-up](../software/startup.md#the-steps-in-order)); two more, for the beep and the display text, end by themselves. But the legs need only
three of the 26: the board driver, the servo program and the walking program.

So write or install them in the order of the table, and test after each row. The first four rows build on each other. Of the later ones, take those whose function you want: the third column says what you lose without them.

| Order | Program | Without it | Page |
|---|---|---|---|
| 1 | message, service and action types (the forms of everything that ROS programs exchange) | nothing builds | [interface definitions](interface-definitions.md) |
| 2 | board driver | no servo, no motion sensor, no battery reading | [board driver](board-driver-program.md) |
| 3 | servo program | no joint moves by its name | [servo program](servo-program.md) |
| 4 | walking program with its leg library | no walk, no stance | [walking program](walking-program.md) |
| 5 | start pose and start-up | the robot does not stand up by itself | [stored motion files](stored-motion-files.md), [launch tree](launch-tree.md) |
| 6 | arm library | no gripping by position | [manipulator kinematics](manipulator-kinematics-program.md) |
| 7 | robot model, lidar, camera, motion sensor filters | no frames (the positions of the robot's parts to each other), no pictures, no scans | [robot description](robot-description.md), [lidar and camera](lidar-and-camera-integration.md) |
| 8 | gamepad and keyboard | no driving by hand | [gamepad and keyboard](gamepad-and-keyboard-programs.md) |
| 9 | the phone app's modes | no line following, no ball kicking | [lidar, line and tracking modes](app-programs-lidar-line-tracking.md), [kick, gestures and actions](app-programs-kick-gestures-actions.md) |
| 10 | mapping and navigation | no map | [mapping and navigation](mapping-and-navigation-setup.md) |
| 11 | examples | nothing else needs them | [the package, walking and posture](example-programs-body-and-vision.md), [depth camera](example-programs-depth-and-detection.md), [carrying objects](example-programs-transport.md) |
| 12 | voice and language models | no spoken orders | [voice](voice-programs.md), [large models](large-model-programs.md) |

Two more pages serve many rows: [maker libraries](maker-libraries.md) describes the Python modules that the maker's programs share, and [file formats](file-formats.md) the forms of all stored files.

How this is known: the launch files, which start the programs, and the imports of the maker's code; the count of running programs from the list of processes of 2026-12-29.

## How far this spec was tested

Whether the robot could be made again from this spec alone was tried on paper, not in metal. For each of 28 parts of the robot, an engineer
who was allowed to read nothing but this spec wrote or drew that part. An examiner who knew the original then held the result against it, piece by
piece, and corrected the spec wherever it had left the engineer guessing or led them wrong. This was done three times, each time with an engineer who
had never seen the part. Engineers and examiners were AI agents working under those rules; no person took part, and nothing was built or switched on.

The table gives the result for each part. The share is the engineer's own estimate of how much of the part the spec settled, in percent, in the
first trial and in the last. A piece is one thing that could be compared: a function, a message, a file, a table row, a connection, a constant.
The last column counts what the last examiner still listed as standing in the way.

| Part | Share settled, percent | Same as the original, last trial | Still in the way |
|---|---|---|---|
| The rebuild as a whole: parts list, bringing it to life, acceptance tests | 80, then 80 | 177 of 200 | opening the robot (1), tests on a running robot (1), documents nobody has (2), more writing (2), outside this spec (1) |
| Frame and legs | 80, then 85 | 84 of 92 | opening the robot (8) |
| Power and wiring harness | 68, then 80 | 46 of 58 | opening the robot (7), tests on a running robot (1), documents nobody has (2) |
| Control board as a circuit | 75, then 88 | 347 of 347 | opening the robot (6), tests on a running robot (1), documents nobody has (2) |
| Control board firmware | 88, then 92 | 36 of 46 | opening the robot (1), tests on a running robot (5) |
| Servos and servo bus | 90, then 93 | 172 of 175 | opening the robot (2), tests on a running robot (4), documents nobody has (2) |
| Lidar and depth camera | 85, then 90 | 17 of 24 | opening the robot (5), tests on a running robot (3), documents nobody has (1) |
| Motion sensor, display, sound, buttons, gamepad, expansion board | 82, then 86 | 24 of 34 | opening the robot (3), tests on a running robot (4), documents nobody has (1), outside this spec (1) |
| System image of the computer | 80, then 85 | 33 of 46 | opening the robot (1), tests on a running robot (3), documents nobody has (1), outside this spec (2) |
| Start-up chain, scripts and utilities | 75, then 83 | 36 of 56 | tests on a running robot (4), outside this spec (4) |
| Third-party software and software without source | 86, then 88 | 70 of 84 | tests on a running robot (7), documents nobody has (4), outside this spec (1) |
| ROS 2 set-up and interface definitions | 96, then 97 | 85 of 110 | tests on a running robot (2), more writing (1) |
| Board driver program | 96, then 97 | 66 of 75 | tests on a running robot (3) |
| The maker's shared libraries | 87, then 93 | 86 of 111 | tests on a running robot (2), more writing (2) |
| Servo program and stored motions | 88, then 92 | 73 of 95 | tests on a running robot (2), documents nobody has (1) |
| Arm kinematics program | 96, then 98 | 45 of 52 | tests on a running robot (3) |
| Walking program | 96, then 98 | 55 of 63 | tests on a running robot (3) |
| Launch tree, robot description, gamepad and keyboard programs | 94, then 97 | 137 of 149 | tests on a running robot (3) |
| App programs: lidar, line, tracking, balancing | 95, then 97 | 36 of 46 | tests on a running robot (3) |
| App programs: kicking, hand signs, performances | 95, then 95 | 31 of 46 | tests on a running robot (3), more writing (1) |
| Map making and navigation | 92, then 95 | 28 of 45 | tests on a running robot (6), documents nobody has (1) |
| Examples: body control and picture processing | 92, then 96 | 51 of 58 | tests on a running robot (5) |
| Examples: depth camera and detection | 93, then 92 | 46 of 62 | tests on a running robot (2), documents nobody has (2) |
| Examples: picking up and carrying | 93, then 94 | 39 of 52 | tests on a running robot (4) |
| Voice programs | 88, then 93 | 51 of 66 | tests on a running robot (5), more writing (1) |
| Large-model programs | 85, then 90 | 72 of 96 | tests on a running robot (2), more writing (1), outside this spec (1) |
| Desktop tools and file formats | 92, then 93 | 52 of 62 | tests on a running robot (2), more writing (1), outside this spec (1) |
| Settings and calibration | 93, then 95 | 103 of 112 | tests on a running robot (6), documents nobody has (1), outside this spec (1) |

Three things follow from the table.

- **The programs carry further than the hardware.** The walking program, the arm calculation, the board driver and the ROS 2 set-up reached
  97 to 98 percent. Frame, wiring and the boards stayed lower, because the examined robot has not been opened: screws, plugs, the battery pack and the
  layout of the control board are not known, and a rebuilder has to choose them.
- **A first build from the spec will not be right at once.** In the last trial 2098 of 2462 compared pieces equaled the original. Of the rest, 175
  behaved differently and 137 differed only in looks. 44 would not have worked, or would not have fitted the original's parts; the trial before had 44, the first 75.
  Of these 44, 15 cannot be settled without opening the robot or lie outside what this spec describes. The others were corrected in the spec after the trial,
  and no trial has yet confirmed those corrections.
- **The tests on the pages do their work.** The sections "Check your copy" gave the engineers 408 tests that they could run at a desk. 404 passed and 4
  failed; a failed test shows a fault in the copy or in the test, and each was then followed up. Another 101 need a robot or a ROS 2 installation and were not run.

So the answer today: the software can be written again from these pages, with care and with the tests beside it. The hardware can be built as a robot that works with
that software, but not as one whose parts swap with the maker's, until the [teardown](../teardown/teardown-plan.md) has been done.

How this is known: counted from the three trials of 2026-12-29. A trial judged text, drawings and code on a desk. No code was run under ROS 2 or on a robot, and the
engineers' estimates are judgments, not measurements.

## What you will have to decide yourself

Even with all these pages, some points of the original stay unknown, most of them because the examined robot has not been opened and the program in its control board was not read. The table gives a way around each one. The last column says
in what your robot will then differ.

| Not known of the original | What to do | Consequence |
|---|---|---|
| The program in its control board | Write one to the [serial protocol](../api/control-board-serial-protocol.md), in the layout of the maker's library | Behavior that no packet shows, such as beeps, follows the published file and may differ from the examined board |
| Which carrier board it has (the board with the sockets under the computer module) | Choose one with a card slot that your system supports | Other plug, jumpers and fan |
| Copper layout of its control board | Draw your own from the [net list](control-board-nets-and-parts.md), the list of what is joined to what; take hole and socket places from your own board | The two boards do not swap |
| Screws, standoffs, place of each board; how far the plates of the robot model are those of the real robot | Make the plates by the [drawings](frame-and-legs.md), the rest to fit your boards | Look, weight and cable paths differ |
| The thin horns of the leg joints | Turn them on a lathe, or use the horns sold with the servos and make the leg forks [as wide as these need](servo-setup.md#what-you-need) | Leg brackets do not swap |
| Which cable goes where, and how long it is | Any order works, since all servo sockets are one bus | Voltage loss along the chains differs |
| Plug, size and polarity of the battery pack | Choose your own and mark it | Packs are not interchangeable |
| Offsets of the 24 servos (the small stored correction of each zero) | Set your own; they belong to single servos | none |
| The exchange with the maker's phone app | It is outside what this spec describes | Do not count on the app with programs of your own |

Three rows matter if you mix your parts with the maker's: control board, leg brackets and battery pack will not fit from one robot to the other.

How this is known: the gaps are those of the linked pages. The ways around them are this spec's advice and were not tried.

## Check your copy

Now you can test the plan, before the first order goes out. It is complete when each line of these three lists has an owner and a page:

- every row of the [bill of materials](bill-of-materials.md);
- every row of the table of [meeting points](#how-the-parts-fit-together);
- every test of [the acceptance list](acceptance-tests.md), which later tells whether the finished robot equals the original.

## What a rebuild should not copy, and what it must

A faithful copy would also repeat the original's faults. **Do not copy** these:

- **No fuse between battery and board.** Put [one into the battery lead](wiring-harness.md#battery-and-its-lead), because a short circuit there [can start a fire](../hardware/power.md#what-is-protected-and-what-is-not).
- **Misleading names of the holding-force commands.** In the maker's library "enable" [releases the servo](../api/servo-control.md#holding-force). Keep the bytes, and give your own functions right names.
- **Requests that end the board driver,** such as [asking a servo for its voltage](../api/servo-control.md#ask-a-servo-where-it-really-is) through ROS.
- **A serial reader that never comes back** after [five quiet seconds](../overview/known-problems.md#reports-from-the-control-board-can-end-for-good-after-five-quiet-seconds).
- **A camera program whose shared memory is too small** for its pictures, so that they [stop after some minutes](../overview/known-problems.md#camera-pictures-stop-arriving-after-some-minutes).

Other things look like faults, but other programs rely on them. **Do copy** these oddities:

- the frame `base_footprint`, which lies [below the floor](../hardware/mechanical.md#axes-and-reference-point) in spite of its name;
- the label `mono16` of the [depth picture](../overview/known-problems.md#depth-pictures-are-labeled-mono16);
- names with spelling mistakes, such as `tibla` for the lower leg in the joint names;
- a height scale on `/controller/set_pose_euler` that is [130 in the standard stance](../api/walking.md#move-the-body-one-foot-or-everything).

One case is open to choice: the sign of the right middle hip, servo 12, in the servo program's settings. The original publishes this joint's angle [the wrong way round](../overview/known-problems.md#the-reported-angle-of-the-right-middle-hip-has-the-wrong-sign) while
the leg itself moves rightly (inferred). Correct it in a robot of your own, and keep the original's sign only if you compare recordings of the two robots.

More faults are on [known problems](../overview/known-problems.md), and the page of each program names its own.

How this is known: the maker's code, except for four points. The missing fuse is read from the maker's schematic. What the holding-force commands do was [measured](../evidence/2026-12-30-servo-holding/README.md) on the examined robot, with packets sent by [another program than the maker's](../overview/as-examined.md#readings-under-another-system). The label of the
depth picture and the stop of the camera pictures were measured; that the shared memory is the cause is inferred.

**Next:** [the bill of materials](bill-of-materials.md), then [from parts to a walking robot](commissioning.md).

## Open questions

What is open decides how close a copy can come to the original, and on what terms you may use the compiled files. The full lists by way of finding out are on
[open questions](../overview/open-questions.md).

<details>
<summary>Still to be entered on this page</summary>

- TODO(ask-maker): **The maker's code may be used as it is:** whether the MIT license covers the three compiled motion libraries and the trained models in the public repository.
- TODO(ask-maker): **What is bought, what is made, what is written:** whether the maker sells the control board, the expansion board and the frame as single parts.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code)): src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position (time at bytes 1 and 2, number at byte 3, servos from byte 4)
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic)): sheet 1, buttons BOOT and RST
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))
  - address 0x08008E18 (USART1)
  - address 0x080117DE (move command: time at bytes 2 and 3, number at byte 4, servos from byte 6)
- [Hiwonder's notice on the system image](https://drive.google.com/drive/folders/1QUbFZpGfYVjWeUPN7r8Nz1EgTxNAuO9s#Important%20Notice.pdf) ([details](../overview/references.md#maker-system-image-notice))
- [Sister board v1.1: lessons and source](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t) ([details](../overview/references.md#maker-rrc-v1-1-lesson-sources))
- [Forum topic 542: closed libraries](https://forum.hiwonder.com/t/rospider-ros2-ultimate-kit-request-for-source-code-x86-64-builds-of-precompiled-modules/542) ([details](../overview/references.md#maker-forum-topic-542))
- [STM32 boot mode note (AN2606)](https://www.st.com/resource/en/application_note/cd00167594-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf) ([details](../overview/references.md#st-stm32-boot-mode-application-note))
- [Reading and writing the Lite board from Linux](https://github.com/hmarthens1/rpi5-ros2-rrclite/blob/4991dc22cedf46aa15f900b19e5c4e4ce6d7d5d1/Lab_02/index.md) ([details](../overview/references.md#hmarthens1-rrc-lite-firmware-lab)): (reading protection; written for a related board)

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
