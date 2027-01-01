<!--
title: Board driver program
description: "How to write the program that links ROS to the control board -- its library, threads, queues, start, every message turned into bytes and back, stop and failures."
part: rebuild
status: draft
order: 51
group: The robot programs
-->
# Board driver program

The board driver (`/ros_robot_controller`) carries messages between the robot's ROS programs and the
[control board](../hardware/control-board.md). It turns what they send into packets on a serial line, and turns the
board's packets into ROS messages. Legs and arm depend on it, because the servo program hands its positions to nobody
else. You write two small pieces of Python: a library that speaks the serial protocol, and around it a node, which is a
program that takes part in ROS. Keep the original's names, because other programs look for them. Remember one
consequence of how the maker built it: one bad value in one message ends the whole program, and the robot then stands
without servo control.

This page rests on the maker's code, read completely. The copy on the examined robot and
[Hiwonder's code](../overview/references.md#maker-code) are the same, byte for byte. No fault described here was provoked on
the robot. How fast the examined board answers a servo read was measured and is under
[timing](../api/control-board-serial-protocol.md#timing).

Read first: [control board serial protocol](../api/control-board-serial-protocol.md), which holds the packet layout and the
checksum. If ROS is new to you, begin with [ROS 2 basics](../api/ros2-basics.md).

<!-- BEGIN GENERATED hazards id=serial-port-reset-lines form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](../api/control-board-serial-protocol.md#link-settings))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servo-message-out-of-range form=short -->
- HAZARD: A servo number above 255, an offset outside -128 to 127 or a list that is too short ends the program that drives every servo. ([full text](../api/servo-control.md#settings-that-a-servo-keeps))
<!-- END GENERATED -->

The drawing shows the program's three threads, which are lines of work that run at the same time. Commands go down on one
side through the main thread. Reports come up on the other side through two threads, with a store for waiting reports
between them.

```mermaid
flowchart TB
  P["servo program and other ROS programs"]
  subgraph D["board driver"]
    M["main thread<br/>one message or request at a time"]
    T["publish thread<br/>one round, then 20 ms of sleep"]
    Q["seven stores<br/>one waiting report each"]
    R["receive thread<br/>puts bytes together to packets"]
  end
  B["control board<br/>on the serial port /dev/rrc"]
  P -->|"commands"| M
  M -->|"packets"| B
  B -->|"bytes"| R
  R -->|"checked reports"| Q
  Q --> T
  Q -->|"reply to a servo read"| M
  T -->|"battery, imu_raw, joy,<br/>button, sbus"| P
```

## How a command goes out and a report comes in

Follow one command: servo 24 is to go to position 500 in 0.5 s. The servo program (`/controller_manager`) publishes it
through its second node, `/servo_manager`, on the topic `/ros_robot_controller/bus_servo/set_position`. A topic is a named
channel for messages. The driver's main thread takes the message and turns the 0.5 s into 500 whole milliseconds. It packs
time, number of servos and list into one packet, `AA 55 05 07 01 F4 01 01 18 F4 01 94`, writes it to the serial port and is
ready for the next message. Nothing is checked, nothing is answered, and nobody learns whether the servo moved.

A report takes the other way. The receive thread reads the port byte by byte and puts together packets. A complete packet
with a right checksum goes into the store for its kind, which has room for one. If the last report of that kind still waits
there, the new one is thrown away. The publish thread empties the stores in a round, publishes what it finds, sleeps 20 ms
and begins again.

A servo read uses both ways. Another program asks through a service, which is a request with a reply. The main thread writes
the question to the port and then waits until the receive thread has put the answer into its store.

This has three consequences:

- **Most motion readings are lost.** A topic never carries more than one message a round, so of 114 readings a second only 36
  to 45 reach ROS.
- **The reading that is published is the oldest since the last round,** not the newest.
- **A servo read that gets no reply holds up every later servo command,** because the main thread does one thing at a time.

How this is known: Hiwonder's code; the rates were measured on 2026-12-28.

## What you need

All parts are ready-made software, except the messages, which are the maker's own. The program is Python and runs in
[the container](../software/container.md), so the table gives the versions found there.

| What | Version on the examined robot | Used for |
|---|---|---|
| Python | 3.10.12 | the program |
| `rclpy` (ROS 2 Humble) | 3.3.13 | node, topics, services |
| pySerial | 3.5 | the serial port |
| `ros_robot_controller_msgs` | 0.0.0 | the messages; their exact definitions are on [interface definitions](interface-definitions.md) |
| `std_msgs`, `sensor_msgs`, `std_srvs` | those of ROS 2 Humble | `UInt16`, `Bool`; `Imu`, `Joy`; `Trigger` |
| `/dev/rrc` | -- | name of the board's serial port, from a [device rule](../software/configuration.md#stable-device-names) |

Declare all of these in your `package.xml`, the file in which a ROS package names what it needs. The original names none of
them as needed at run time, so an automatic installer of missing packages will not bring pySerial. In a `package.xml` pySerial has the name `python3-serial`,
in the tag `exec_depend`; the ROS packages keep their own names. Add `launch` and `launch_ros` for the launch file.

How this is known: `evidence/2026-12-29-computer-and-container/container-python.txt` for the versions; Hiwonder's code,
`package.xml`, for the manifest; the name `python3-serial` from ROS's own [rosdep list](../overview/references.md#rosdep-python-list).

## Package, files and names

These pieces go into one ROS package. Launch files find the driver by the names in the table, so keep them. The build type is
`ament_python`, ROS 2's way to build a package of pure Python, and the package version is 0.0.0.

| Item | Value |
|---|---|
| Package folder | `/home/ubuntu/ros2_ws/src/driver/ros_robot_controller` |
| Python module of the library | `ros_robot_controller.ros_robot_controller_sdk` (file `ros_robot_controller_sdk.py`) |
| Python module of the node | `ros_robot_controller.ros_robot_controller_node` (file `ros_robot_controller_node.py`), entry function `main` |
| Executable | `ros_robot_controller`, installed in `lib/ros_robot_controller` |
| Launch file | `ros_robot_controller.launch.py`, installed in `share/ros_robot_controller/launch` |
| Marker by which ROS finds the package | an empty file `resource/ros_robot_controller`, installed in `share/ament_index/resource_index/packages` |
| Manifest | `package.xml`, installed in `share/ros_robot_controller` |
| `setup.cfg` | the key `script_dir` of the section `develop` and the key `install_scripts` of the section `install`, both with the value `$base/lib/ros_robot_controller` |
| `ros_robot_controller/__init__.py` | empty; it makes the folder of the two modules a Python package |

Do not leave out `setup.cfg`. Without it the build puts the executable into another folder, where `ros2 run` and the launch file do not look.

The original package holds a few more files that nothing uses. They are named under
[what a rebuild should not copy](#what-a-rebuild-should-not-copy).

### Launch file

A launch file is a Python file that tells ROS which programs to start and with which settings. This one declares a single
argument, `imu_frame`, with the default `imu_link`: the name of the coordinate frame that the motion sensor's messages carry. It
starts one node:

- package and executable `ros_robot_controller`, output `screen`;
- the parameter `imu_frame`, set from the argument;
- no node name, no namespace, no remapping and no restart. The node calls itself `ros_robot_controller`.

Two launch files of the maker include it. At a normal start this is `odom_publisher.launch.py` of the package `controller`; see
[launch tree](launch-tree.md#model-and-board-driver-odom_publisherlaunchpy). The other, `imu_view.launch.py` of the package
`peripherals`, does not start with the robot and sets `imu_frame` to `imu_frame`.

Keep the folder `launch` in the package folder, the first row of the table above. Both launch files look for it there unless the
environment variable `need_compile` is `True`, and [the robot sets it to `False`](launch-tree.md#how-the-launch-files-work-together).
Run directly with Python, the launch file starts itself.

How this is known: Hiwonder's code, `setup.py`, `setup.cfg`, `package.xml`, the launch file and `odom_publisher.launch.py`.

## The library

The first of the two pieces is the library, the file `ros_robot_controller_sdk.py` with its class `Board`. The node reaches the
board only through it. How to write it, from opening the port to the packet reader and the servo reads, is on
[board driver library](board-driver-library.md). Three facts from there shape the node:

- A report waits in a store with one place until it is asked for.
- A servo read waits for its reply without a time limit.
- Every command that sets something in a bus servo takes 20 ms. Moves, stops and all commands to other parts, also the offset of a pulse-width servo, return at once.

## What the node offers to ROS

The second piece is the node. It owns one `Board` and offers it to the other programs as topics and services. Two of the names
below carry the robot's movement: the servo program sends every position on `bus_servo/set_position`, and at its start it
[waits](servo-program.md#interfaces) for the services `init_finish` and `bus_servo/get_state`. Four of them have
[no hardware on this robot](../api/control-board-serial-protocol.md#which-commands-do-something-on-this-robot): `set_motor`, `sbus`
(a radio receiver) and the two under `pwm_servo` (hobby servos, set by the width of a pulse).

All names are private to the node (written `~/battery` in ROS), so ROS puts the node's namespace and name in front. On the robot they
begin with `/ros_robot_controller/`. All topics use the default [delivery settings](../api/ros2-basics.md#delivery-settings)
(reliable, volatile). The depth in the table is the number of messages that may wait.

| Name after `/ros_robot_controller/` | Type | Direction | Depth |
|---|---|---|---|
| `imu_raw` | `sensor_msgs/msg/Imu` | published | 1 |
| `joy` | `sensor_msgs/msg/Joy` | published | 1 |
| `sbus` | `ros_robot_controller_msgs/msg/Sbus` | published | 1 |
| `button` | `ros_robot_controller_msgs/msg/ButtonState` | published | 1 |
| `battery` | `std_msgs/msg/UInt16` | published | 1 |
| `set_led` | `ros_robot_controller_msgs/msg/LedState` | received | 5 |
| `set_buzzer` | `ros_robot_controller_msgs/msg/BuzzerState` | received | 5 |
| `set_oled` | `ros_robot_controller_msgs/msg/OLEDState` | received | 5 |
| `set_motor` | `ros_robot_controller_msgs/msg/MotorsState` | received | 10 |
| `enable_reception` | `std_msgs/msg/Bool` | received | 1 |
| `bus_servo/set_state` | `ros_robot_controller_msgs/msg/SetBusServoState` | received | 10 |
| `bus_servo/set_position` | `ros_robot_controller_msgs/msg/ServosPosition` | received | 10 |
| `pwm_servo/set_state` | `ros_robot_controller_msgs/msg/SetPWMServoState` | received | 10 |
| `bus_servo/get_state` | `ros_robot_controller_msgs/srv/GetBusServoState` | service | -- |
| `pwm_servo/get_state` | `ros_robot_controller_msgs/srv/GetPWMServoState` | service | -- |
| `init_finish` | `std_srvs/srv/Trigger` | service | -- |

The node also has two parameters, which are settings that ROS hands to a node: `imu_frame` (text, default `imu_link`), read once at
the start, and `init_finish` (default false), which nothing ever reads or changes.

How this is known: Hiwonder's code, `ros_robot_controller_node.py`.

## What the node does, from start to stop

The names above say what goes in and out. The five parts below say what the node does with it, from its start to its end.

### At the start

The start opens the port, makes the topics and services, and ends with the service that tells the servo program to go on. No
servo is moved, read or released.

1. ROS is initialized and the node `ros_robot_controller` is created.
2. A `Board` is made with its default values, which [opens the port](board-driver-library.md#opening-the-port) and takes at least
   0.5 s. Then receiving is switched on, so the first reports collect in the stores before any topic exists.
3. The two parameters are declared, and `imu_frame` is read.
4. The five publishers are made, then the eight subscriptions, then the two `get_state` services.
5. Two packets go to the board, directly after each other: offset 0 for pulse-width servo 1, then one packet with speed 0 for
   motors 1 to 4. The robot has neither, and nothing is known to come of these packets. Send them all the same: your copy then
   equals the original on the serial line, and the tests expect them. Leaving them out would do no harm.
6. The publish thread starts, as a daemon thread (one that does not keep the program alive).
7. The service `init_finish` is made. It is last because the servo program waits until this name exists. A call is answered with
   `success` true and an empty `message`.
8. The node logs `start` in green at level info, and the main thread begins to serve messages, one at a time. Green means that the
   text stands between the terminal codes ESC `[1;32m` and ESC `[0m`.

### The publish thread

From step 6 on, this thread brings the board's reports to ROS. It repeats one round while publishing is on:

1. Button, gamepad, motion sensor, radio, battery, in this order: ask the library for a report and, if there is one, publish it.
2. Sleep 20 ms.

The 20 ms are a pause after the work, not a fixed period. The rate measured, 36 to 45 a second, means a round of 22 to 28 ms.
The loop of the original has no end; [at the stop](#at-the-stop) says what follows.

The table says how each message is filled. In `imu_raw` the units change on the way: the board sends g and degrees per second,
ROS gets m/s2 and rad/s.

| Topic | How the message is filled |
|---|---|
| `button` | `id` the button, `state` 1 or 0 |
| `battery` | `data` the millivolts |
| `joy` | `axes` the first list, `buttons` the second; time stamp; frame empty |
| `sbus` | `channel` the 16 numbers, each with a decimal point (float), also the stand-in values of a lost signal; time stamp; frame empty |
| `imu_raw` | time stamp; frame from `imu_frame`; acceleration = value x 9.80665, in m/s2; turning rate = value x (pi / 180), in rad/s, as Python's `math.radians` does it (another order of the steps changes the last digit); orientation 0, 0, 0, 0 (also w) |

The time stamp is the time at which the message is made, not the time of the measurement. Since the oldest waiting reading is
published, a reading is on average close to one round old at that moment (inferred, from the round of 22 to 28 ms and a new
reading every 8.8 ms). The stamp comes from the node's own ROS clock, which is the computer's time unless somebody sets the
node's parameter `use_sim_time`.

An `Imu` message also says how uncertain its values are, in three covariances: tables of 3 x 3 numbers, one row and column for
each axis. The original fills them with fixed numbers. Everything off the diagonal is 0.

| Covariance | Diagonal |
|---|---|
| orientation | 0.01, 0.01, 0.01 |
| turning rate | 0.01, 0.01, 0.01 |
| acceleration | 0.0004, 0.0004, 0.004 |

### On each message

While the publish thread runs, the main thread waits for messages and handles each one completely before it takes the next. For most
topics it makes a single call of the library with the fields of the message, and it checks none of them. That is how a bad value ends
the program, here also through the buzzer and the light:

<!-- BEGIN GENERATED hazards id=beep-time-out-of-range form=short -->
- HAZARD: A time below 0 or above 65.535 seconds sent to the buzzer or the light ends the program that drives every servo. ([full text](../api/using-display-and-controls.md#buzzer))
<!-- END GENERATED -->

The table gives the action for each topic. The bytes of each call are on
[board driver library](board-driver-library.md#sending-a-command).

| Topic | What the node does |
|---|---|
| `set_led` | `set_led(on_time, off_time, repeat, id)` |
| `set_buzzer` | `set_buzzer(freq, on_time, off_time, repeat)` |
| `set_oled` | `set_oled_text(index, text)` |
| `set_motor` | one packet with [id, rps] of every entry; an empty list is sent as a packet with count 0 |
| `bus_servo/set_position` | one packet with `duration` and [id, position] of every entry, in the order of the message; an empty list sends nothing |
| `enable_reception` | logs `enable_reception True` or `enable_reception False` in green, then switches both the publish thread's rounds and the library's receiving on or off |
| `bus_servo/set_state` | several commands; see [settings of a bus servo](#settings-of-a-bus-servo) |
| `pwm_servo/set_state` | several commands; see [pulse-width servos](#pulse-width-servos) |

While reception is off the publish thread only sleeps in steps of 20 ms. Reports left in the stores are kept, so the first
messages after switching on again are old ones, followed by whatever the operating system still held.

#### Settings of a bus servo

A message on `bus_servo/set_state` can move or stop the robot's servos, let them go, and change what they store. It holds one entry
for each servo, and an entry holds one list for each field. Each list begins with a switch: empty, or 0 first, means that the field is
not used. Two of the fields, `target_id` and `enable_torque`, need care on a real robot:

<!-- BEGIN GENERATED hazards id=servo-id-write-reaches-all form=short -->
- HAZARD: Writing a servo ID to the broadcast address 254 gives every connected servo that ID. ([full text](../hardware/servos.md#replace-a-servo))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=enable-torque-releases-servo form=short -->
- HAZARD: Setting `enable_torque` to 1 makes the servo go limp; the name is the wrong way round. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

The order of the packets can be seen from outside, so follow these steps:

1. Go through the entries in the order of the message. Skip an entry whose `present_id` is empty or begins with 0. P is the
   second number of `present_id`. It is looked at only when a field of the entry needs it, so `present_id` [1] in an entry that
   uses no field does no harm.
2. For one entry, look at the fields in this order. Send at once, and to P, whatever is used:

   | Order | Field | Command |
   |---|---|---|
   | 1 | `target_id` [1, new] | set the ID of P to new |
   | 2 | `position` [1, value] | nothing yet: remember P and the value |
   | 3 | `offset` [1, value] | set the offset |
   | 4 | `position_limit` [1, low, high] | set the position limits |
   | 5 | `voltage_limit` [1, low, high] | set the voltage limits, mV |
   | 6 | `max_temperature_limit` [1, value] | set the temperature limit |
   | 7 | `enable_torque` [1, value] | release (value not 0) or hold (value 0) |
   | 8 | `save_offset` [1] | save the offset |
   | 9 | `stop` [1] | nothing yet: remember P |

3. After all entries: if positions were remembered, send them as one move with the message's `duration`.
4. Then, if stops were remembered, send them as one stop packet. A servo that has both in one message is stopped directly after
   its move began.

The fields `voltage` and `temperature` are ignored, and so are numbers after the last one that a field of the table needs. Each
command that is sent at once costs 20 ms, during which the node serves nothing else. So a message with many settings holds up the
servo positions that arrive meanwhile.

#### Pulse-width servos

A message on `pwm_servo/set_state` looks alike but follows other rules. Each entry holds lists named `id`, `position` and `offset`.
Only the first number of each list is used, and there is no leading switch. An entry with an empty `id` is skipped. For each entry
with an offset the offset is sent at once. The positions of all entries are collected and sent as one packet at the end, with the
common `duration`. If no entry holds a position, no packet is sent at the end.

### On each service request

The main thread also answers the services, so no servo command is served while a servo is being asked. Some requests end the
original:

<!-- BEGIN GENERATED hazards id=servo-state-request-ends-driver form=short -->
- HAZARD: Asking through ROS for a servo's voltage or torque state ends the program that drives all 24 servos. ([full text](../api/servo-control.md#ask-a-servo-where-it-really-is))
<!-- END GENERATED -->

A request to `bus_servo/get_state` holds one entry for each servo, and an entry holds the servo's ID and one switch for each value.
The node goes through them like this:

1. Take the entries in order, and build one reply entry for each.
2. Ask the servo for the values whose switch is not 0, one after the other: ID, position, offset, supply voltage, temperature,
   position limits, voltage limits, temperature limit, holding state.
3. If the ID was asked for and answered, send all further questions of the entry to the ID that came back. This makes a request
   with ID 254, the address that reaches every servo, useful when one servo is connected.
4. If the library returns `None`, because the servo did not answer, leave that list empty.
5. Answer with `success` true, whatever happened.

A rebuild asks every question of the request, also when an earlier one got no reply; this is a choice of this spec, because the original would hang at the
first. By the firmware file a single silent servo costs only milliseconds, because the board itself then reports the failure. But if the board is silent, or reception is off, each
question takes the full 0.1 s. A request for all nine values of 24 servos then holds up the servo commands for 21.6 s, so ask for few values at a time. None of the maker's programs calls this service.

The table shows which switch fills which field of the reply. Two rows give only what was meant, because the original ends there.

| Switch | Reply field | Holds |
|---|---|---|
| `get_id` | `present_id` | one number |
| `get_position` | `position` | one number |
| `get_offset` | `offset` | one number |
| `get_voltage` | `voltage` | meant: one number in mV; the original ends here |
| `get_temperature` | `temperature` | one number |
| `get_position_limit`, `get_voltage_limit` | `position_limit`, `voltage_limit` | lowest, highest |
| `get_max_temperature_limit` | `max_temperature_limit` | one number |
| `get_torque_state` | `enable_torque` | meant: 1 holding, 0 released; the original ends here |

The replies carry the bare values. They have no leading 1, unlike the same type in `bus_servo/set_state`. An entry names its servo only if
the ID was asked for; otherwise the caller goes by the order of the entries.

The other service, `pwm_servo/get_state`, never answers in the original. Its function is written for one argument but ROS hands it two, so every request ends the node.
What it was meant to do can be read from the rest of its code. For each entry of the request it builds one reply entry, asks for the position and then for the offset if their switches are not 0, and answers with `success` true, whatever
happened. `id` stays empty, and so does the list of a value that did not come. The library returns a bare number here, while `position` and `offset` are lists, so put the number into a list of one.

### At the stop

However the program ends, it does not stop, release or read a servo, and it does not close the port itself. The servos keep their
last command. Only the output and the exit status differ from case to case, and no other program reads them.

The program catches only Ctrl+C, which reaches it as the signal SIGINT. By its code it then sends the packet with speed 0 for the
four motors, removes the node, shuts ROS down and prints the line `shutdown`. The line `shutdown finish` follows whenever the main
loop has ended, for whatever reason. What you see in practice differs, because `rclpy`, ROS's library for Python, shuts ROS down by
itself on SIGINT and also on SIGTERM, the signal that asks a program to end. The table is worked out from the two programs (inferred).

| What ends the node | Packet with speed 0 | Lines printed | Exit status |
|---|---|---|---|
| Ctrl+C or SIGINT | yes | `shutdown finish`, then the error that ROS was shut down already; `shutdown` is not reached | 1 |
| SIGTERM while the node waits for a message | no | `shutdown finish`, then `rclpy`'s error `ExternalShutdownException` | 1 |
| SIGTERM while it handles a message | no | `shutdown finish` | 0 |
| SIGTERM while it waits for a servo's reply that never comes | no | none; the process goes on until it gets SIGINT or SIGKILL | -- |
| An error in handling a message | no | `shutdown finish`, then the error | 1 |
| An error while the node is made, such as a missing port | no | the error only | 1 |
| Ctrl+C while the node is made, for example in the 0.5 s after the port opens | no | Python's `KeyboardInterrupt` only | ended by SIGINT, which a shell shows as 130 |

The publish thread does not look whether ROS still runs. After the shutdown its next message raises an error in that thread, which
may add an error text to the output and has no other effect. A rebuild can end more cleanly:

- Send the packet with speed 0 on Ctrl+C only if you also send it at the start.
- End the publish thread when `rclpy.ok()` is false.
- End without an error and with the status 0 on both signals, and use another status after a failure. Shut ROS down with
  `rclpy.try_shutdown()`, which does nothing if the signal has done it already; `rclpy.shutdown()` then raises an error.
- Send nothing more when the program is stopped while the node is still being made. No servo was told anything yet, and no
  program reads the exit status.

How this is known, for all parts of this section: Hiwonder's code, `ros_robot_controller_node.py`; signals from the
[rclpy source](../overview/references.md#ros2-rclpy-source), its files for the executor and the signal handler; the rates
measured on 2026-12-28.

## What happens on a failure

An ordinary stop leaves the servos as they are, and so does a failure. What else is lost depends on the thread in which the error
arises, because the original catches none:

- **In the main thread** the whole node ends: no commands, no reports.
- **In the publish thread** all five topics stop, and commands still go out.
- **In the receive thread** nothing comes in any more, and commands still go out as long as the port is there. The next servo read
  then waits for ever and blocks the main thread as well.

The table goes through the events. Its right column is a recommendation of this spec, not the maker's. It changes nothing that the
robot's other programs rely on.

| Event | What the original does | What a rebuild should do |
|---|---|---|
| `/dev/rrc` missing at the start | the node ends with pySerial's error; it does not try again and nothing restarts it. The servo program then waits for `init_finish` without end | end with a clear message and a status that is not 0 |
| Value that does not fit, or a list too short | the error passes through the main thread and ends the node; nothing more is sent. In `set_state`, commands sent before the bad field stay in force, and the remembered positions and stops are not sent | drop the whole message, log it, go on. Work out every packet of a `set_state` message before you send the first one, so that a servo is never left half changed. What enters no packet is not checked, as described below |
| Board silent for 5 s while receiving is on | the receive thread prints a line of seven `0` and seven `A`, tries to start itself again after 0.1 s, which Python refuses ("threads can only be started once"), and ends. No topic carries anything any more, and the next servo read never returns; commands still go out | go on reading |
| Reception switched off during a silent 5 s | the same, if the 5 s of the running read pass without a byte | the same |
| Servo read while the board does not answer, or while reception is off | the main thread waits for ever; no servo command, no message and no `enable_reception` is served | give up after 0.1 s and leave the list empty; the rules are under [a servo read that cannot hang](board-driver-library.md#a-servo-read-that-cannot-hang) |
| `get_voltage`, `get_torque_state` | the node calls two functions that the library does not have, and ends | call `bus_servo_read_vin` and `bus_servo_read_torque_state` |
| Servo position below 0 | the field takes 0 to 65535; the error ends the node | leave the list empty and log the value; do not send 0, which is a real position. Treat a holding state below 0 the same way, because its field has no sign either |
| Button event that is not one of the eight, payload of a wrong length | the publish thread ends; all five topics stop, commands still go out | drop the report |
| Radio signal lost | the same, because the message `Sbus` refuses the whole number 0 in the library's stand-in values | publish the stand-in values as floats, with `0.0` for channels 4 to 7 |
| Any other error while a report is published, with ROS still running | the same | log it, drop the report and go on, so that a fault in a report never costs the servo control |
| USB cable pulled | the receive thread ends with an error; the next command that is written ends the node (inferred) | end the node within a round or two, with a message and a status that is not 0; the way is described below |

Drop a message only for a value that would enter a packet, because the original never looks at the others and obeys the message. Two examples are a `duration` that is not a number
in a message without a position, and a `present_id` that is too large or too short in an entry that uses no field.

The exceptions to catch around a message are Python's `struct.error`, `ValueError`, `IndexError` and `OverflowError`. A field of a ROS message raises another one,
`AssertionError`, when a value does not fit, so test the values of a reply before you put them in, or catch this one there. Let pySerial's error pass, because it means that the port is gone.

To end the node when the cable is pulled, let the publish thread look in each round whether the receive thread still lives. If it does not, the publish thread
leaves a mark for the main thread and calls `rclpy.try_shutdown()`. That call wakes the main thread out of its wait: `rclpy.spin` then returns or raises
`ExternalShutdownException`. The main thread catches this exception, finds the mark, prints the message and ends with status 1.
While reception is off nobody reads the port, so there the loss shows only at the next command or when reception is switched on again. The original is the same, and a rebuild needs no more.

When the original ends on an error, Python prints the error, and the process ends with status 1. No maker program starts it again. Leave it so in a rebuild,
which drops bad messages and so has little reason to end. If you want a restart all the same, for a port that comes late, add `respawn` to the node in your launch file.
The servo program needs no restart then: it goes on publishing, and its next positions reach the new driver (inferred, not tried). The servos keep their last command meanwhile. On the robot as it is, the way back is to start all of its programs again, which moves
legs and arm; the [full text of the hazard](../api/servo-control.md#settings-that-a-servo-keeps) says how to support them first.

How this is known: Hiwonder's code; how an error ends the node and a shutdown wakes the main thread, from the [rclpy source](../overview/references.md#ros2-rclpy-source), class `Executor` and function `spin`;
the message fields from the [rosidl_python source](../overview/references.md#ros2-rosidl-python-source); the pulled cable from the [pySerial source](../overview/references.md#pyserial-source). The right column was not run under ROS.

## Check your copy

With all steps and [constants](board-driver-library.md#constants) in place, you can compare your copy with the original without a robot. An object
in place of the serial port records what your copy writes and gives it the bytes of a report. Two groups of tests take you to the robot:

1. Library and driver: the exact packet for each message, what comes out of each report and servo reply, the values to refuse, and ten tests of the running node, on [board driver: tests](board-driver-tests.md).
2. The real board, and how to hold the robot meanwhile, on [acceptance tests](acceptance-tests.md).

## What a rebuild must copy

Some things in the original look like mistakes, but other programs or the board count on them. Those in the bytes, such as the reversed
`enable_torque`, are on [board driver library](board-driver-library.md#what-to-copy-and-what-to-repair). In the node, keep these:

- left positive on the gamepad's axes 0, 2 and 6, since `/joystick_control` expects it;
- all-zero orientation on `imu_raw`, and frame `imu_link`;
- `init_finish` made last, and `bus_servo/get_state` present, because the servo program waits for both names.

How this is known: Hiwonder's code.

## What a rebuild should not copy

The faults to leave behind are in the table under [what happens on a failure](#what-happens-on-a-failure); the worst is that one bad
message ends all servo control. One more, the length of a display text, is repaired in the [library](board-driver-library.md#what-to-copy-and-what-to-repair).

You may publish the newest motion reading instead of the oldest: the message stays the same, and the reading is fresher.

Leave these files of the original package out, because nothing uses them:

- The executable `imu_node`. The build lists it, but the module it should start does not exist, so starting it ends at once with an import error. `ros2 pkg executables` still shows the name.
- `scripts/99-ttyACM0.rules` with `scripts/create_udev_rules.sh`. The rule gives `/dev/ttyACM0` to the group `ubuntu` with mode 0777 and tells the program ModemManager to leave USB devices 1a86:55d4 alone.
  The script copies the rule to `/etc/udev/rules.d` and restarts the device manager. The build does not install them, and neither makes the name `/dev/rrc`.
- Three files in `test/`, the usual style checks that ROS puts into a new package.

How this is known: Hiwonder's code; the name `imu_node` also in `evidence/2026-12-29-computer-and-container/ros-executables.txt`.

### Two faults in detail

These two faults of the driver are easy to miss when you write it anew. The first silences the driver, the second sends settings to
the wrong servo.

<!-- BEGIN GENERATED problems page=rebuild/board-driver-program.md -->
### One report that the board driver does not understand ends all of its messages

- **Affects:** `/ros_robot_controller`: the topics battery, imu_raw, joy, button and sbus
- **What you see:** After a button report with an event number that is not one of the eight known ones, a report with a wrong number of bytes, or a radio report with the signal lost, all five topics stop. Commands to the servos still go out.
- **Why:** All five topics are published by one thread. Such a report raises an error that nothing catches, and the thread ends.
- **What to do:** Start the robot's programs again. In a program of your own drop a report that does not fit and go on; for a lost radio signal publish the library's stand-in values as numbers with a decimal point (0.0, not 0), which the message accepts.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function pub_callback; [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions get_button, get_battery and get_sbus; [ros2-rosidl-python-source](../overview/references.md#ros2-rosidl-python-source) rosidl_generator_py/resource/_msg.py.em, the check of a list of numbers

### A message that changes a servo's ID sends its other settings to the old ID

- **Affects:** `/ros_robot_controller/bus_servo/set_state`
- **What you see:** If one entry holds a new ID and also an offset, a limit, a position or a stop, only the ID changes. The rest reaches no servo, or another servo that has the old ID.
- **Why:** The driver sends the new ID first and addresses every other command of the entry to the ID that the servo had before.
- **What to do:** Send the new ID in a message of its own, and everything else in a second message with the new ID.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_bus_servo_state
<!-- END GENERATED -->

**Next:** [board driver library](board-driver-library.md), the first of the two pieces in full, then the [tests](board-driver-tests.md) of both.
The other end of the serial line is on [control board firmware design](control-board-firmware-design.md).

## Open questions

What remains open is the behavior of the board at the other end, not of this program. The examined board answered a servo read within
4.5 ms, and about 24 ms later when a move of all 24 servos went out just before it ([timing](../api/control-board-serial-protocol.md#timing)). So the limit of 0.1 s
recommended here should leave room for about four such moves (inferred). A read directly behind three of them is still to be timed; that is asked for on
[the protocol's page](../api/control-board-serial-protocol.md#open-questions).

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **At the stop:** with body and arm on a support, end the running node as Ctrl+C would (signal INT to its process), and write down the lines it prints, its exit status, and that no servo moved or went limp. Then start the robot's programs again; legs and arm move to the start pose.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>12 places cited</summary>

  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions set_bus_servo_position, set_bus_servo_state and main
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_set_position, bus_servo_set_offset and bus_servo_set_temp_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions set_buzzer and set_led
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions set_buzzer_state and main
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_enable_torque
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions get_bus_servo_state and get_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_read_position and bus_servo_read_and_unpack (and the two functions called that do not exist)
  - src/driver/ros_robot_controller_msgs/msg/BusServoState.msg
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function pub_callback
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions get_button, get_battery and get_sbus
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_bus_servo_state

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 1, serial download circuit and buttons
  - sheet 2, servo sockets
- [Pull request 3 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/3) ([details](../overview/references.md#maker-code-pull-request-3)): (open, not merged)
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware)): address 0x080118F2 (command 0x0B, load 0) and address 0x08011904 (command 0x0C, load 1); jump table at address 0x0801175E
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol))
  - section 4, command 13
  - section 4, command 31
- [Sister board: serial protocol](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t#Lesson%2014%20RRC%20Communication%20Protocol%20with%20the%20Host%20Computer%20Analysis.pdf) ([details](../overview/references.md#maker-rrc-host-protocol)): pages 14, 15 (sister board: 0x0B unload, 0x0C load)
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source))
  - rclpy/rclpy/executors.py, class SingleThreadedExecutor
  - rclpy/rclpy/executors.py, class SingleThreadedExecutor (an error in a service's program is raised again and ends the node)
- [rosidl_python](https://github.com/ros2/rosidl_python/tree/0.14.4) ([details](../overview/references.md#ros2-rosidl-python-source)): rosidl_generator_py/resource/_msg.py.em, the check of a list of numbers
- [pySerial source](https://github.com/pyserial/pyserial/tree/v3.5) ([details](../overview/references.md#pyserial-source))
- [rosdep list](https://github.com/ros/rosdistro/blob/master/rosdep/python.yaml) ([details](../overview/references.md#rosdep-python-list))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
