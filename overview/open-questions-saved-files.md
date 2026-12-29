<!--
title: Open questions answered by saved files
description: "What is known from saved files but not written up -- from captures, the backup image, the maker's code and its schematic."
part: overview
status: draft
order: 13
group: For looking things up and contributing
-->
# Open questions answered by saved files

Some answers about the robot are missing here only because nobody has written them up. The author holds the material they should come
from: a backup of the robot's storage, saved command output, recordings of its walks, and the maker's code and schematic. The backup and
the recordings are not published, so for most of these points you have to wait, or look on a robot of your own. The gap to
remember is in the care of the software: tested steps for a backup, a restore and an update are still missing. Until they are
here, do not change anything on the robot that you cannot undo.

The points come from marks in the data files and on the pages. A mark names the kind of source an answer should come from. It does not
say which saved file holds it, and some points also ask for steps that somebody must first try.

## How a saved answer reaches its page

Take one point: the four stored poses of the arm and its gripper. The maker's public code
([where to find it](maker-material.md#code-on-github)) gives them as joint angles. A program that commands
the servos directly needs counts instead, the unit of a servo's position, and nobody has entered these for the poses. So the
[table of the poses](../api/manipulator.md#poses-for-planned-motion-not-on-the-robot) says "not written up yet" where the counts belong, and the point stands
in the list below. Once somebody enters the counts with their evidence, they fill the table and the point leaves the list.

For you this means two things. "Not written up yet" does not say that the robot lacks something, so do not read it as "none". And it is
no permission to guess: leave the value open, or find it out yourself. [Open questions](open-questions.md#how-a-gap-gets-closed) follows a gap
through every step, and [conventions](conventions.md#what-is-not-known-yet) explains the other marks.

How this is known: the poses are in Hiwonder's code; the examined robot does not have the set-up they belong to.

## What to do until the answers are here

Some gaps matter before they are closed, because they touch work that you may want to do now.

The first is the care of the software. [Operations](../software/operations.md) has more points on the list than any other page. Until its tested
steps exist, do not upgrade the computer, or the Docker container in which the robot's programs run, as a whole: you would have no tested way
back. The maker's system image does not replace a backup of your own, because
[writing it erases the memory card](../software/operations.md#restore-a-backup-or-the-makers-image) and everything you changed on it.

The second is what a program does when something fails. The page about [nodes](../api/ros2-nodes.md), the robot's running programs, is still to
say this for each one. For the three programs that a walking command passes, the rebuild pages already tell it: the
[walking program](../rebuild/walking-program.md#stop-and-failures) (`/controller`), the
[servo program](../rebuild/servo-program.md#stop-and-failures) (`/controller_manager`) and the
[board driver](../rebuild/board-driver-program.md#what-happens-on-a-failure) (`/ros_robot_controller`).

How this is known: the commands for a backup are not written yet, and neither a restore nor an update was tried. The failures were read
from Hiwonder's code and not tried on the robot.

## What you can answer yourself

You need not wait for every point, because a few rest on things that you can open too.

The counts of the four poses need no robot. Take the angles from the [table of the poses](../api/manipulator.md#poses-for-planned-motion-not-on-the-robot) and convert
them with the servo program's [formula](../rebuild/servo-program.md#angles-and-counts). But do not send the results for the gripper to a real one,
because its jaws need [other counts than the maker's model](../rebuild/servo-setup.md#the-gripper) (inferred).

The definition of the service that reads a servo's state needs no robot either. It lies among the
[copies of the maker's definitions](../upstream/README.md) and only has to be shown on the page about servos. Do not call the service to try it, because
some requests end the program that drives all servos; [its hazard](../api/servo-control.md#ask-a-servo-where-it-really-is) says which.

Two more points need a robot, but only to read files in its container ([how to get a shell there](../api/ros2-basics.md#get-a-shell)). One is the
width and height of the stored map `map_01.pgm`, for which the list gives the command (not tried on the robot). The other is the names and sizes
of the files in `/home/ubuntu/large_models/resources`.

[Adding a fact](../CONTRIBUTING.md#adding-a-fact) shows how to enter what you find, with its evidence.

## Every point, by the place where its answer belongs

The list below holds every point, those above included. To see whether the gap you met is among them, search for the page you came from: each line
begins with the data file or page that lacks the answer. The data files come first, then the pages by folder. Words in bold name the section of that page.

<!-- BEGIN GENERATED unknowns files=all todos=all how=saved-files -->
**Write it up from the author's saved copies** (51)

- `data/api/stored-motions.yaml` moveit-reset, moveit-init, moveit-open, moveit-close, servo positions: only joint angles are stored; the servo positions were not worked out
- `data/software/storage.yaml` built-in-app, if lost: compare its /boot folder with the settings the kernel was started with
- `data/software/storage.yaml` built-in-uda, file system: the reading shows no file system on it
- `data/software/system-packages.yaml` nomachine-host, source: NoMachine's own package; where it was fetched from is not recorded
- [api/control-board-serial-protocol.md](../api/control-board-serial-protocol.md): **Link settings:** add the author's tested reader under `examples/`, and show here how to stop the maker's programs, open the port, read one report and close it again.
- [api/ros2-launch-files.md](../api/ros2-launch-files.md): **What each one starts:** enter any part that is present in a file but switched off, and what switches it.
- [api/ros2-message-types.md](../api/ros2-message-types.md): **Using the types in your own program:** describe how a program without ROS 2 writes the maker's types when it goes through network services.
- [api/ros2-nodes.md](../api/ros2-nodes.md): describe each node that commands motion (walking program, servo program, board driver, arm calculation): the states it can be in and what changes them, the files it reads and writes, and what it does on a lost device or a bad input.
- [api/ros2-nodes.md](../api/ros2-nodes.md): describe in the same way each node that reads a sensor or combines sensors: IMU, lidar, depth camera, position filter.
- [api/ros2-nodes.md](../api/ros2-nodes.md): describe in the same way each node that a person uses to command the robot: gamepad, phone app modes, voice.
- [api/ros2-nodes.md](../api/ros2-nodes.md): say for each of the maker's nodes which of its functions are in a compiled library without source.
- [api/ros2-parameters.md](../api/ros2-parameters.md): **Change a value for good:** say in which file, and in which form, to add a parameter that nothing sets today, such as `gain`, and how to pass a launch argument.
- [api/ros2-parameters.md](../api/ros2-parameters.md): **Where each value comes from:** show one complete, commented settings file for the node a programmer is most likely to tune, quoted with its credit as NOTICE requires.
- [api/ros2-parameters.md](../api/ros2-parameters.md): **Reading and changing a parameter:** enter the range that the code enforces, and say so where it enforces none.
- [api/ros2-services.md](../api/ros2-services.md): **Actions:** enter the actions that appear only when arm planning is started by hand, and the further actions of Nav2.
- [api/servo-control.md](../api/servo-control.md): **Ask a servo where it really is:** add the definition of the service `/ros_robot_controller/bus_servo/get_state`, copied unchanged with its credit from the copy under `upstream/`.
- [api/walking.md](../api/walking.md): **Know when a walk has ended:** add the program of 2026-12-28, which waits for the end of the motion and stops on error and on exit, under `examples/` and link it here.
- [examples/README.md](../examples/README.md): enter one record in `data/software/scripts.yaml`, group example, for each tested program that is added here.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **Connector and cable:** enter the port of the computer it is on and the USB speed at which it runs in `data/hardware/buses.yaml`.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **Known limits:** describe how walking shakes the picture, with the recording that shows it.
- [hardware/lidar.md](../hardware/lidar.md): **Limits and known problems:** describe how the body's sway while walking moves the scan plane.
- [hardware/mechanical.md](../hardware/mechanical.md): **Known limits:** enter each pose in the recordings in which parts of the robot touch each other or cover a sensor.
- [hardware/power.md](../hardware/power.md): **Voltages at which something happens:** enter how a supply that is too weak shows up in the computer's log.
- [hardware/sound.md](../hardware/sound.md): **Settings:** enter the parameters of the programs that read the devices in `data/api/parameters.yaml`, with this page in their page field; link settings go in `data/hardware/buses.yaml`.
- [overview/as-examined.md](as-examined.md): **State of the robot during readings:** clean and publish the rest of the reading of 2026-12-28, then replace the pointers that begin with `pending:`.
- [rebuild/mapping-and-navigation-maps-and-views.md](../rebuild/mapping-and-navigation-maps-and-views.md): **Maps:** the width and height in the first lines of `map_01.pgm` on the robot: `head -c 15 ~/ros2_ws/src/slam/maps/map_01.pgm`.
- [software/configuration.md](../software/configuration.md): **How to change a setting:** enter how to apply a changed device-name rule without switching the robot off and on.
- [software/configuration.md](../software/configuration.md): **Settings files:** enter the maker's settings program (`/home/ubuntu/software/tool`) in `data/components.yaml`.
- [software/network.md](../software/network.md): **Changing the network:** enter how to get back in when the robot joins neither network (screen and keyboard, cable, storage card).
- [software/operating-system.md](../software/operating-system.md): **At a glance:** add rows in `data/components.yaml` for the computer manufacturer's board support software and the desktop.
- [software/operating-system.md](../software/operating-system.md): **At a glance:** enter the version of the computer's start-up firmware, where that firmware is stored, and the command that shows the version.
- [software/operations.md](../software/operations.md): **Save the state of the robot:** enter the command that reads the battery voltage the robot reports.
- [software/operations.md](../software/operations.md): **Save the state of the robot:** enter a script that reads ID, position, offset, temperature and limits of all servos and saves them to a file, never asking for voltage or torque state; link to servo control.
- [software/operations.md](../software/operations.md): **Restart one program:** list the programs that can be restarted alone and the launch file of each, and the ones that take others down with them; link to ROS 2 launch files.
- [software/operations.md](../software/operations.md): **Power the computer alone:** enter the steps for powering the computer alone: which supply, which socket, what must be unplugged first, and how to check that the servos have no power; link to power.
- [software/operations.md](../software/operations.md): **Power the computer alone:** say how the robot's programs behave when the control board has no power.
- [software/operations.md](../software/operations.md): **Back up:** enter the tested procedure for copying every memory device, with the robot's state, the commands, the time and space needed, and the check of the copy.
- [software/operations.md](../software/operations.md): **Back up:** enter a shorter procedure that saves only what an owner changes: programs, settings, maps, stored motions and servo offsets.
- [software/operations.md](../software/operations.md): **Restore a backup or the maker's image:** enter the procedure for writing a backup, and for writing the maker's image, to the memory device it belongs on, and what has to be set again afterward.
- [software/operations.md](../software/operations.md): **Update the software:** enter the commands to update the computer's own system, the container's packages and the maker's workspace, each with what is known to break.
- [software/operations.md](../software/operations.md): **Update the software:** say how the maker publishes updates. The version of the robot's software is the line `VERSION` of `.typerc`, with its date (configuration); which one is the latest is not known.
- [software/operations.md](../software/operations.md): **Recover from a fault:** the login password is lost; link to accounts and security.
- [software/ros2-workspace.md](../software/ros2-workspace.md): **Off the shelf or custom:** enter a row in `data/components.yaml` for the group of third-party packages built from source, and rows for the compiled libraries without source, the motion libraries among them.
- [software/ros2-workspace.md](../software/ros2-workspace.md): **Building the workspace:** say how to add a package of your own in a workspace of its own, so that the maker's stays unchanged.
- [software/software-stack.md](../software/software-stack.md): **Every software part:** add a row in `data/components.yaml` for every software part that is missing from this table; one that has no page of its own names this page.
- [software/startup.md](../software/startup.md): **Changing what starts:** say where to add a program of your own so that it starts with the robot, and which of the maker's files an update would overwrite.
- [software/storage-and-boot.md](../software/storage-and-boot.md): **Off the shelf or custom:** add rows in `data/components.yaml` for the start-up code (boot loader) and for the maker's system image.
- [software/storage-and-boot.md](../software/storage-and-boot.md): **The maker's system image:** say which file and version the image is, and from which address of the maker it is requested.
<!-- END GENERATED -->

Before you change software on the robot, look at the lines of `software/operations.md`, because they say which
instructions are still missing or incomplete ([what to do until then](#what-to-do-until-the-answers-are-here)).

**Next:** the other list that needs no robot, [open questions to look up or ask](open-questions-other.md); with a robot at hand, go on to the
[open questions for the robot switched on](open-questions-robot-on.md). [Open questions](open-questions.md) counts the gaps of every kind.

## References

<!-- BEGIN GENERATED references -->
_Nothing cited yet._

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
