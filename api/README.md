# Programming interfaces

A program moves the robot by sending messages in ROS 2, and the maker's programs carry each one down to the servos. A walking command
passes three of them: the walking program (`/controller`) works out where 18 leg joints must be, the servo program
(`/controller_manager`) limits the positions and turns angles into servo counts, and the board driver (`/ros_robot_controller`) sends them
to the control board. The control board then tells each servo.

You can enter this path at three places. The higher you enter, the more is worked out and checked for you: at the top you say
"five steps ahead", in the middle you name servos and positions, and at the bottom you talk to the control board yourself, with
the maker's programs stopped. None of the three checks balance, floor or obstacles.

The first group of pages follows this path down, then turns to the sensors and to the maker's ready-made programs. The second goes
below ROS 2, to the bytes on the wires, and out to the network. The third is for looking things up. The drawing shows the three
entries and where they join.

```mermaid
flowchart TB
  walk([Your program: a walk]) --> controller["Walking program, /controller"]
  controller -- "joint positions" --> manager["Servo program, /controller_manager"]
  joints([Your program: single servos]) --> manager
  manager -- "servo counts" --> driver["Board driver, /ros_robot_controller"]
  driver -- "serial packets" --> board[Control board]
  bytes([Your program: without ROS]) --> board
  board -- "servo bus" --> servos[Servos]
```

- To choose where to enter, read [control layers](control-layers.md), and [hazards](../overview/hazards.md) before you send anything that moves.
- To make the robot walk, read [ROS 2 basics](ros2-basics.md) and [walking](walking.md); to move the arm, [manipulator](manipulator.md).
- To read a sensor or the battery, read [sensor interfaces](sensor-interfaces.md). For a first program that moves nothing, use the
  [display or the buzzer](using-display-and-controls.md).
- To call the maker's code from Python without writing a message yourself, read [Python libraries](python-libraries.md) for the modules
  you can import, then the [Python call reference](python-call-reference.md) for each function with its arguments, units and return value.
- To let the robot do something without programming, read [maker applications](maker-applications.md).
- To look up an exact topic, service or parameter, use the lists under "ROS 2 reference", or the
  [index from A to Z](../overview/index.md).

<!-- BEGIN GENERATED index part=api -->
## Use the robot

- [Control layers](control-layers.md) -- The layers at which a program can command the robot -- which one to choose, how a command travels to the servos, and what happens when two sources command motion at once.
- [ROS 2 basics on this robot](ros2-basics.md) -- How to reach ROS 2 on this robot from the robot itself or another computer -- a shell in the container, the commands that list what exists, settings, delivery, names, frames and time.
- [Walking](walking.md) -- How to make the robot walk, turn, stop and take a stance -- a counted walk that was run on the robot, the stop, the walking topic with every field, the velocity topic, and the measured step length.
- [Servo control](servo-control.md) -- How to command and read servos through the maker's ROS 2 interface -- which topic to use, position commands, what is safe to ask a servo, holding force, servo settings and reported states.
- [Manipulator](manipulator.md) -- How to move the arm and its gripper from a program -- joint commands, the gripper, the calculation between a gripper position and joint values, the working area, and the stored poses.
- [Stored motions and stances](stored-motions.md) -- Which ready-made motions, poses and stances the robot can play by name -- what each does, how long it lasts, what plays it, its servo positions, and which ones not to play.
- [Sensor interfaces](sensor-interfaces.md) -- How to read the robot's sensors from a program -- the topic, type, unit and rate of each sensor, one command that reads a value, frames, time stamps and settings.
- [Display, buzzer, lights, buttons and gamepad from a program](using-display-and-controls.md) -- Write a text, beep, blink a light, read the buttons and the gamepad -- the command to type, the same from Python without ROS, the bytes on the serial link, the limits, and which of the maker's programs use the same thing.
- [Maker applications](maker-applications.md) -- Which ready-made programs the maker supplies -- phone app modes, PC program, gamepad and keyboard, examples, mapping, navigation, voice, AI and desktop tools -- and how each is started and left.
- [Python libraries](python-libraries.md) -- Which of the maker's Python libraries a program can import -- the control board library, motion calculations and helper modules -- with the calls worth using and what each returns.
- [Python call reference](python-call-reference.md) -- Every call of the maker's Python libraries, one entry each -- how it is written, each argument with its unit and limits, what it returns, its import line, its hazards and the file it was read from.

## Serial protocols and network

- [Control board serial protocol](control-board-serial-protocol.md) -- The packets between the computer and the control board -- link settings, packet layout, checksum with code, every command with worked packets, which of them this robot's board acts on, timing and errors.
- [Control board reports](control-board-reports.md) -- What the control board tells the computer without being asked -- battery, buttons, motion sensor and gamepad on the serial line, with triggers, rates, bytes and how to read them without losing any.
- [Servo bus protocol](servo-bus-protocol.md) -- The packets between the control board and the serial bus servos -- link settings, packet layout, checksum with code, every servo command with its reply, fault codes, and which commands the control board passes on.
- [Lidar serial protocol](lidar-serial-protocol.md) -- The packets the lidar sends -- link settings, packet layout, checksum and point angles with code, checked on the example in the manufacturer's manual.
- [Network services](network-services.md) -- How a program or a person uses what the robot offers over the network -- topics and services for programs without ROS 2, camera pictures in a browser, what the phone app uses, and copying files.

## ROS 2 reference

- [ROS 2 topics](ros2-topics.md) -- The ROS 2 topics of the robot -- type, direction, measured rate, which topics can make the robot move, meaning, coordinate frame, delivery settings, and the nodes at each end.
- [ROS 2 services and actions](ros2-services.md) -- Every service and action a program can call on the robot -- its effect, whether it moves the robot, what must be running first, what the reply means and what happens on failure.
- [ROS 2 message types](ros2-message-types.md) -- The message, service and action types the robot uses -- what each carries, which package defines it, the units and allowed values of its fields, and where its exact definition is.
- [ROS 2 nodes](ros2-nodes.md) -- Every ROS 2 node on the robot -- what it does, which package it comes from, what starts it, which devices it holds, and what stops working when it ends.
- [ROS 2 parameters](ros2-parameters.md) -- The settings of the robot's ROS 2 nodes -- value on the running robot, allowed values, whether a change takes effect at once, default in the code, value as shipped, and how to read and change one.
- [ROS 2 launch files](ros2-launch-files.md) -- The launch files of the maker's workspace -- which one to start for a job, what each starts, its arguments and environment variables, and which are used at every start of the robot.
<!-- END GENERATED -->
