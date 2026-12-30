<!--
title: Open questions for the robot switched on
description: "What to read from the robot while it runs -- for the next session with it switched on."
part: overview
status: draft
order: 11
group: For looking things up and contributing
-->
# Open questions for the robot switched on

A ROSpider that is switched on can answer about half of what this documentation does not know yet, more than any other source. Many answers
cost one command or one look. Others need a meter, a walk across the floor or a joint that goes limp. Until somebody asks the robot,
the missing values stay marked unknown, or rest on the maker's documents and code instead of on a reading. If you own a ROSpider, this page helps you plan
a session that fills some of these gaps: an order of work first, then the full lists. Go from the harmless points to the risky ones, because some tests
can make the robot walk, drop or lose the program that drives its servos.

The points come from the marks for unknown values in the data files and from the notes at the end of each page. Most of the tests named here
were never run. A result that a line expects comes from code, a document or a calculation, not from the robot. Read first: [hazards](hazards.md).

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=servo-state-request-ends-driver form=short -->
- HAZARD: Asking through ROS for a servo's voltage or torque state ends the program that drives all 24 servos. ([full text](../api/servo-control.md#ask-a-servo-where-it-really-is))
<!-- END GENERATED -->

## How to order a session

Those three hazards set the order: begin with what only reads and end with what walks. That way you have your first
answers before anything can drop or walk off. The drawing shows the four stages and, on the arrows, what to do with the robot before the next one.

```mermaid
flowchart TD
  A["1. Read and look<br/>the robot's programs run, nothing is sent to a joint"]
  B["2. Listen to the devices directly<br/>the robot's programs are stopped"]
  C["3. Move on the stand<br/>one test at a time"]
  D["4. Walk on the floor<br/>counted steps first"]
  A -->|"support body and arm, then stop the programs"| B
  B -->|"feet clear of the ground, hands away, then start the programs"| C
  C -->|"stopping was tested; set the robot down with free space around it"| D
```

Stage 2 brings one more hazard, because there a program of yours opens the control board's port itself:

<!-- BEGIN GENERATED hazards id=serial-port-reset-lines form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](../api/control-board-serial-protocol.md#link-settings))
<!-- END GENERATED -->

These are the stages in detail:

1. **Read and look.** Print files, note which lights are on, and list the topics, the named channels on which the robot's programs exchange messages.
   Commands that begin with `ros2` need [a shell in the container](../api/ros2-basics.md#get-a-shell), the closed-off system in which those programs run.
   Not every question is harmless: do not ask a servo for its voltage or torque state through ROS at all, because by the maker's code that ends the
   program that drives the servos (not tried on the robot).
2. **Listen to the devices directly.** To save the raw bytes of the control board or the lidar, your program needs the port for itself. So
   [stop the robot's programs](../software/operations.md#stop-the-robots-programs) first. For the control board also
   [free its port](../software/operations.md#free-the-control-boards-port-as-well), and open it only in the way that the full text of the hazard above gives.
3. **Move on the stand.** Here belongs every test that moves a joint, releases a servo, or ends a program that drives servos. Rest the
   body and the arm on supports with the feet clear of the ground, keep your hands away from the joints, and stay at the power switch.
   [Starting the programs again](../software/operations.md#start-the-robots-programs-again) belongs here too, because it moves all legs and the arm.
4. **Walk on the floor.** Distances, turning angles, slopes and run times come last, after you have seen on the stand that your stop command ends a walk.
   Begin with a counted number of steps, because such a walk ends by itself.

The lists below are not sorted by stage, and not every line names its condition. So decide for each point, before you start, whether it can move the
robot or let a joint go limp. If you are not sure, treat it as stage 3.

Some points do not fit into one session. They need a meter, an oscilloscope or a logic analyzer, a second computer, a spare servo, or a voice device.
Those filed under "Checks after refitting" of the [teardown record](../teardown/teardown-record.md) wait until the robot has been opened and closed again.

How this is known: that a counted walk ends by itself, and that the servos keep holding when the programs are stopped, is measured. That the start moves
legs and arm is on [operations](../software/operations.md#start-the-robots-programs-again). The order of the stages is
this documentation's advice.

## The answers that matter most

Within that order, four points are worth more than the rest, because safe use of the robot depends on them. All four belong on the stand. The first
one comes with a hazard of its own:

<!-- BEGIN GENERATED hazards id=enable-torque-releases-servo form=short -->
- HAZARD: Setting `enable_torque` to 1 most likely makes the servo go limp; the name is the wrong way round. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

- **Which value of `enable_torque` makes a servo hold?** This field switches a servo's holding force. Its name most likely means the opposite of what it
  says, so a wrong guess can drop the robot. Try it on the empty gripper, which carries no weight: [holding force](../api/servo-control.md#holding-force).
- **What ends a walk, and how fast?** By the maker's code a velocity of zero does not, but a walking message with `gait` 0 does. Neither has been tried on
  a walking robot. The message is on [stop the robot](../api/walking.md#stop-the-robot); the stops of all other commands are on
  [stopping, layer by layer](../api/control-layers.md#stopping-layer-by-layer).
- **Do the servos hold right after switching on, before any program starts?** The answer decides how the robot must be supported at that moment. To see it,
  [keep the programs from starting](../software/operations.md#choose-what-starts-at-power-on), then ask the servos
  [through the control board](../api/servo-control.md#ask-a-servo-where-it-really-is). Why it matters is told under
  [holding force](../api/servo-control.md#holding-force).
- **At which voltage does the low-battery alarm sound?** To hear it you must go below the 10 V at which the maker says to stop, so try it at most once.
  The note about this test in the list below says when to give up; the limits are on
  [voltages at which something happens](../hardware/power.md#voltages-at-which-something-happens).

How this is known: the meaning of `enable_torque` and the start of the alarm from Hiwonder's firmware file, the walk from Hiwonder's code, the 10 V from
Hiwonder's manual. None of the four was tried. The sources stand on the linked pages; those for the walk and the alarm also on
[what the robot does by itself](hazards.md#what-the-robot-does-by-itself-and-what-it-does-not).

## How to read a line and enter the answer

Once you have an answer, the line in the list tells you where to enter it. Take this one, for the alarm above:

> `data/hardware/specifications.yaml` threshold-low-battery-alarm, measured: the voltage reported when the first alarm sounds

It names the data file, the record in it that lacks a value, the missing field (`measured`), and after the colon how to find out. You replace the
field's `unknown` mark with the voltage, say how you know it, and add the saved output of the command as evidence. Some lines have no text after the colon, or
tell there what is known so far. One line can name several records that lack the same field, so the number at the head of the list is higher than the number of its lines.

The other kind of line begins with a page. The words in bold name the section of that page. Enter there what you found, and remove the `TODO` line at the end of the page.

This page needs no edit, because the build script, `python3 tools/build.py`, takes a point off the lists once the answer is entered
([how a gap gets closed](open-questions.md#how-a-gap-gets-closed)).
[Contributing](../CONTRIBUTING.md#adding-a-fact) shows how to write a record, and [what to remove](../CONTRIBUTING.md#adding-evidence) from a saved reading before you add it.

## Reference

The two lists hold every open point for the robot switched on. Search them for the part, topic or program that you are about to work with, because
one session can then close several points about it.

### Values missing from the tables

These are single values, such as a rate, a voltage or a start time. Several can often be filled from one reading.

<details>
<summary>Values to read from the robot, by data file (more than 150)</summary>

<!-- BEGIN GENERATED unknowns files=all how=robot-on -->
**Read it from the robot while it is switched on** (173)

- `data/api/applications.yaml` voice-control-move, online service: the speech library of iFLYTEK recognizes the words on the robot; whether it also contacts that company was not established
- `data/api/control-board-commands.yaml` pwm-servo-set-offset, stored when off: the outputs have no use on this robot
- `data/api/control-board-commands.yaml` bus-servo-enable-torque-true, bus-servo-enable-torque-false, stored when off: the servo's document gives 0, released, as the default and does not say whether the state is stored
- `data/api/packet-fields.yaml` servo-bus-frame-header, servo-bus-frame-id, servo-bus-frame-length, servo-bus-frame-command, servo-bus-frame-parameters, servo-bus-frame-checksum, example bytes: no packet of the servo bus has been captured
- `data/api/packet-fields.yaml` servo-bus-frame-header, servo-bus-frame-id, servo-bus-frame-length, servo-bus-frame-command, servo-bus-frame-parameters, servo-bus-frame-checksum, example value: no packet of the servo bus has been captured
- `data/api/packet-fields.yaml` lidar-frame-header, lidar-frame-ver-len, lidar-frame-speed, lidar-frame-start-angle, lidar-frame-distance, lidar-frame-intensity, lidar-frame-end-angle, lidar-frame-timestamp, lidar-frame-crc8, example bytes: no packet of the examined lidar has been stored
- `data/api/packet-fields.yaml` lidar-frame-header, lidar-frame-ver-len, lidar-frame-speed, lidar-frame-start-angle, lidar-frame-distance, lidar-frame-intensity, lidar-frame-end-angle, lidar-frame-timestamp, lidar-frame-crc8, example value: no packet of the examined lidar has been stored
- `data/api/parameters.yaml` ld19-product-name, ld19-topic-name, ld19-frame-id, ld19-laser-scan-dir, ld19-enable-angle-crop-func, ld19-angle-crop-min, ld19-angle-crop-max, running value: the node did not answer within the 20 seconds allowed on 2026-12-29
- `data/api/parameters.yaml` ld19-port-baudrate, default in code: the public code hands the parameter a variable that it never set, so the default is not a fixed number
- `data/api/services.yaml` ros-robot-controller-bus-servo-get-state, typical time s: seconds for the position of one servo and of all
- `data/api/services.yaml` arm-kinematics-set-pose-target, typical time s: seconds to the reply
- `data/api/services.yaml` awake-node-set-mic-type, persists: needs a six-microphone array: switch it off and on after the call
- `data/api/services.yaml` awake-node-set-wakeup-word, persists: needs a six-microphone array: switch it off and on after the call and say the new word
- `data/api/servo-bus-commands.yaml` servo-move-time-wait-write, stored when off: the document does not say whether a waiting movement survives switching off
- `data/api/servo-bus-commands.yaml` servo-load-or-unload-write, stored when off: the document gives 0, released, as the default and does not say whether the state is stored
- `data/api/servo-bus-commands.yaml` servo-led-error-write, stored when off: the document does not say whether it is stored
- `data/api/topics.yaml` yolo-object-detect, yolo-object-image, yolo-detect-demo-object-detect, yolo-detect-demo-object-image, face-tracking-image-result, rate hz: one message for each picture that the node gets through; run the example and read `ros2 topic hz`
- `data/hardware/bus-devices.yaml` computer-identity-memory, how to check: `i2cdetect -r 2`; it only reads
- `data/hardware/bus-devices.yaml` gamepad-receiver-usb, address: plug it into a computer and run `lsusb`; the firmware file accepts only 2563:0526 and 2563:0575
- `data/hardware/buses.yaml` computer-i2c-0, computer-i2c-1, computer-i2c-2, computer-i2c-3, computer-i2c-4, computer-i2c-5, computer-i2c-6, computer-i2c-7, computer-i2c-8, computer-i2c-101, speed bps: clock-frequency of the bus in the system's device tree
- `data/hardware/buses.yaml` computer-i2c-0, computer-i2c-1, computer-i2c-2, computer-i2c-5, computer-i2c-7, computer-i2c-8, computer-i2c-101, computer-serial-ttyths2, opened by
- `data/hardware/buses.yaml` computer-i2c-101, computer-emmc, computer-sd-card, controller address
- `data/hardware/buses.yaml` computer-pcie-radio, computer-pcie-ethernet, speed bps: `lspci -vv` as administrator
- `data/hardware/buses.yaml` computer-spi-0, computer-spi-1, speed bps
- `data/hardware/buses.yaml` control-board-i2c, speed bps: with an oscilloscope; the program makes the clock itself
- `data/hardware/controls-and-lights.yaml` control-board-led2, control-board-led3, color: it does not light with the maker's firmware file
- `data/hardware/controls-and-lights.yaml` servo-light, color
- `data/hardware/power-measurements.yaml` vin-data-cable-only, vin-walk-1, vin-walk-2, vin-walk-3, vin-standing-after-walk-2, vin-standing-after-walk-3, vin-at-servos-standing, ripple mv
- `data/hardware/power-measurements.yaml` vin-data-cable-only, vin-walk-1, vin-walk-2, vin-walk-3, vin-standing-after-walk-2, vin-standing-after-walk-3, vin-at-servos-standing, current ma
- `data/hardware/power-measurements.yaml` vin-data-cable-only, vin-walk-1, vin-walk-2, vin-walk-3, vin-standing-after-walk-2, vin-standing-after-walk-3, vin-at-servos-standing, current peak ma
- `data/hardware/registers.yaml` imu-who-am-i, imu-reset, imu-ctrl1, imu-ctrl2, imu-ctrl3, imu-ctrl5, imu-ctrl7, imu-ctrl8, value read: needs a debug probe on J1; the board has no command that reports it
- `data/hardware/sensor-streams.yaml` camera-points, wonderecho-pro-recording, wonderecho-pro-playback, six-microphone-array-recording, range
- `data/hardware/sensor-streams.yaml` camera-points, rate hz: the data sheet of the camera gives no rate for the points, and their time stamps have not been evaluated
- `data/hardware/sensor-streams.yaml` computer-ao-therm, computer-cpu-therm, computer-gpu-therm, computer-pll-therm, computer-pmic-die, computer-power-voltage, computer-power-current, computer-power-power, no reading value
- `data/hardware/sensor-streams.yaml` computer-power-voltage, computer-power-current, computer-power-power, range: these files have not been read on the examined robot
- `data/hardware/sensor-streams.yaml` computer-fan-speed, no reading value: whether 0 stands for "not measured"
- `data/hardware/sensor-streams.yaml` wonderecho-pro-playback, size
- `data/hardware/sensor-streams.yaml` wonderecho-pro-playback, format
- `data/hardware/sensor-streams.yaml` wonderecho-pro-playback, rate hz
- `data/hardware/specifications.yaml` battery-voltage-full, measured: read right after a full charge, with the charger unplugged
- `data/hardware/specifications.yaml` battery-capacity, battery-run-time, charging-time, measured
- `data/hardware/specifications.yaml` threshold-low-battery-alarm, measured: the voltage reported when the first alarm sounds
- `data/software/scripts.yaml` workspace-expand-rootfs-sh, what it does: print the file; it has 1652 bytes, 160 fewer than the one in use
- `data/software/scripts.yaml` workspace-expand-rootfs-sh, stops or changes: print the file; it has 1652 bytes, 160 fewer than the one in use
- `data/software/scripts.yaml` workspace-expand-rootfs-sh, moves robot: print the file; it has 1652 bytes, 160 fewer than the one in use
- `data/software/scripts.yaml` workspace-expand-rootfs-sh, hazards: print the file; it has 1652 bytes, 160 fewer than the one in use
- `data/software/settings.yaml` audiodriver, libgl-always-software, value if missing
- `data/software/startup-steps.yaml` control-board-firmware, time after power on s: how soon the display shows its first lines
- `data/software/startup-steps.yaml` start-up-code, kernel, systemd, control-board-port, wifi-services, start-node, docker-first, desktop, docker-again, launch-file, ros-programs, gyro-zero, display-text, start-pose, web-bridge, ready-beep, time after power on s: measure from the power switch, on the battery
- `data/software/startup-steps.yaml` start-up-code, how to tell: what a person sees before the kernel starts
- `data/software/startup-steps.yaml` docker-first, time after kernel start s: the first Docker process had been replaced when the reading was taken; journalctl -u docker.service has the time
- `data/software/startup-steps.yaml` gyro-zero, display-text, time after kernel start s: the time after a power-on
- `data/software/startup-steps.yaml` gyro-zero, if it fails: what the program does when the control board sends no readings
- `data/software/startup-steps.yaml` start-pose, time after kernel start s: on the battery, from the power switch
- `data/software/startup-steps.yaml` start-pose, if it fails
- `data/software/startup-steps.yaml` ready-beep, time after kernel start s: by the code about 100 s after the program itself has started, so not before 158 s on the start of 2026-12-29
- `data/software/storage.yaml` card-system-partition, partition label: `lsblk -o NAME,PARTLABEL /dev/mmcblk1`; in NVIDIA's image it is APP, but the maker's script that enlarged it makes the entry anew without a name
- `data/software/system-packages.yaml` neovim-container, version: nvim --version in the container
- `data/software/system-packages.yaml` setuptools, update effect: whether the workspace still builds with a newer version
<!-- END GENERATED -->

</details>

### Tests and measurements, page by page

These are the longer tasks, more than 400 of them. They stand in the order of the folders: programming interfaces, hardware, overview,
rebuild, software, teardown. Read the section that a line names before you try it, because its hazards and commands stand there.

<!-- BEGIN GENERATED unknowns files=data/references.yaml todos=all how=robot-on -->
**Read it from the robot while it is switched on** (449)

- [api/control-board-reports.md](../api/control-board-reports.md): **What arrives, and when:** save the raw bytes of one report, with those around the payload; the readings of 2026-12-28 kept only decoded values and the gamepad's payload.
- [api/control-board-serial-protocol.md](../api/control-board-serial-protocol.md): **Link settings:** measure the signal level at the control board's end of the line, for the record of the serial line.
- [api/control-board-serial-protocol.md](../api/control-board-serial-protocol.md): **Timing:** with the robot on a stand and its programs stopped, measure the time from request to reply when reading the position of one servo and of all servos, and of one servo directly after three moves of all 24 servos to the positions they already hold. The board driver library takes its time limit from this.
- [api/control-board-serial-protocol.md](../api/control-board-serial-protocol.md): **Timing:** with the robot on a stand and its programs stopped, measure the shortest interval between position commands that the board carries out without losing any. Use the empty gripper alone, servo 24, in steps of 5 counts between 480 and 520, fingers out of it, and count the packets on the servo bus.
- [api/control-board-serial-protocol.md](../api/control-board-serial-protocol.md): **Behavior on errors:** with the robot on a stand, stop the program that holds the port and enter what the board and the servos do from then on.
- [api/control-board-serial-protocol.md](../api/control-board-serial-protocol.md): **Packet layout:** save the raw bytes of one request with its reply; the readings of 2026-12-28 kept only decoded values.
- [api/control-layers.md](../api/control-layers.md): **What each layer does and checks:** for each ROS 2 and serial layer, measure the time from sending a command to the first motion.
- [api/control-layers.md](../api/control-layers.md): **When two sources command at once:** test on a stand, with the legs clear of the ground, the arm free and a hand at the power switch, each pair that the code does not settle. Use a counted walk of a few steps as the first source, and stop at once if legs touch each other. Leave out a stored motion during a walk, because both pull at all legs.
- [api/control-layers.md](../api/control-layers.md): **Stopping, layer by layer:** measure for each layer the time from the stop command to standstill.
- [api/control-layers.md](../api/control-layers.md): **Taking control and giving it back:** on a stand, start the robot's programs with the legs in another pose, and see how fast the robot moves to its start pose.
- [api/control-layers.md](../api/control-layers.md): **Everything that can command motion:** on a stand, end the node `/controller` during a counted walk, and see where the legs stay.
- [api/lidar-serial-protocol.md](../api/lidar-serial-protocol.md): **Timing:** count the packets per second in a recording of the raw bytes.
- [api/lidar-serial-protocol.md](../api/lidar-serial-protocol.md): **Packet layout:** stop the lidar's driver, record a few seconds of raw bytes from its port, add one packet under `evidence/`, and fill the example fields of its records.
- [api/lidar-serial-protocol.md](../api/lidar-serial-protocol.md): confirm that the packets of the examined lidar match the manual chosen for its model.
- [api/maker-applications.md](../api/maker-applications.md): **Start and leave a mode:** test on a stand whether a mode goes on moving the robot when the program that entered it ends or loses its connection.
- [api/maker-applications.md](../api/maker-applications.md): **Start and leave a mode:** a tested script that enters a mode that does not walk, waits, and leaves it also on error, kept under `examples/`.
- [api/maker-applications.md](../api/maker-applications.md): **Mapping and navigation:** whether mapping and navigation work on the examined robot; `/odom` does not follow the walking, see known problems.
- [api/maker-applications.md](../api/maker-applications.md): run each program once on the examined robot, one at a time, on a stand with the feet clear, a hand at the power switch, and the hazards of its launch file read; change its `known_by` to measured. On the floor try only those that did on the stand what their page says, after the stop has been tested. Keep the edge examples `prevent_falling` and `cross_bridge` away from every edge, and hands away from the arm in the picking examples. Leave out `automatic_transport`, `transport_dietitianl` and `vllm_transport_dietitianl`, which must not be started as delivered.
- [api/maker-applications.md](../api/maker-applications.md): **Phone app modes:** on a stand, open each of the six screens while a shell shows `/controller/traveling`, `/servo_controller` and `/controller/run_actionset`; then leave Robot Control and watch legs and arm. It settles whether the app works fully with this robot and what leaving the screen does.
- [api/maker-applications.md](../api/maker-applications.md): **Phone app modes:** add the motion `clap` once as `clap` and once as `clap.d6a`, and play both on a stand. It settles which name works.
- [api/maker-applications.md](../api/maker-applications.md): **Phone app modes:** walk with the app on a stand and switch the phone's Wi-Fi off. It settles whether the robot walks on.
- [api/maker-applications.md](../api/maker-applications.md): **The PC program:** on a stand with the power switch in reach, move the height slider and then a tilt slider; start the program again and move the tilt slider first. It settles whether the body drops.
- [api/maker-applications.md](../api/maker-applications.md): **Mapping and navigation:** with navigation running on a saved map and the robot standing, put a box 0.5 m in front of the lidar and look at `/local_costmap/costmap`. It settles whether the robot sees obstacles that are not on the map.
- [api/manipulator.md](../api/manipulator.md): **Moving the arm joint by joint:** a tested script that moves the arm from its rest pose to a second pose and back, stops on error and on exit, and is kept under `examples/`.
- [api/manipulator.md](../api/manipulator.md): **Opening and closing the gripper:** with a soft object and fingers out of the jaws, how the gripper behaves when it closes on it: whether it stops, keeps pressing or heats up, how to tell that something is held, and how to release it. Close in steps of 10, and open again after a few seconds, because a stalled servo can be damaged.
- [api/manipulator.md](../api/manipulator.md): **Coordinates and working area:** the area the gripper can reach, checked at a few points, and the places where the arm can hit the body, the legs or the floor. Find these places by hand, with the robot switched off on a stand; do not drive the arm against them.
- [api/manipulator.md](../api/manipulator.md): **From a gripper position to joint values:** the distance between the wanted and the reached place at a few points, and a tested script that checks the reply before it moves the arm.
- [api/manipulator.md](../api/manipulator.md): **From a gripper position to joint values:** the returned place against a ruler, for a few poses.
- [api/manipulator.md](../api/manipulator.md): the load the arm can lift at full reach and close to the body: on a stand, in small steps, a soft surface under the load and hands clear; stop as soon as a joint no longer reaches its position. Do not hold a stalled joint: it can ruin the servo.
- [api/manipulator.md](../api/manipulator.md): **Moving the arm joint by joint:** on a stand, move one arm servo while a counted walk runs, and see whether both go on undisturbed.
- [api/manipulator.md](../api/manipulator.md): **Planned motion with collision checks:** with a second computer, the arm free and somebody beside the robot, run the two steps and see whether the real arm moves once, twice or not at all.
- [api/network-services.md](../api/network-services.md): **Camera page:** open each page address on the robot and enter what it shows.
- [api/network-services.md](../api/network-services.md): **Camera page:** measure picture rate and delay for one viewer, and the load on the computer with and without that viewer.
- [api/network-services.md](../api/network-services.md): **Bridge for web clients:** run the two messages above from another computer and enter the reply; then give a small program under `examples/` that connects, reads one topic and disconnects.
- [api/network-services.md](../api/network-services.md): **The phone app's use of these services:** use the app on a stand while the bridge's log is shown, and check that no request is refused.
- [api/python-libraries.md](../api/python-libraries.md): **Control board library:** a tested program that reads the battery and the position, voltage and torque state of one servo through this library with the robot's programs stopped, kept under `examples/`, with its output.
- [api/python-libraries.md](../api/python-libraries.md): **Using them in your own program:** run the test lines in the container and enter what they print. It confirms the imports; nothing moves.
- [api/python-libraries.md](../api/python-libraries.md): **Arm motion library:** run the example in the container and enter what it prints. Nothing moves.
- [api/ros2-basics.md](../api/ros2-basics.md): **Settings that must match:** read the same settings from the environment of a running robot program and note any difference from the files.
- [api/ros2-basics.md](../api/ros2-basics.md): **From another computer:** measure whether camera pictures arrive whole on the other computer, over Wi-Fi and over a cable.
- [api/ros2-basics.md](../api/ros2-basics.md): **Commands that list what exists:** note which of these commands are slow or incomplete on this robot, and what to do then.
- [api/ros2-basics.md](../api/ros2-basics.md): whether starting a second program with a different messaging library or domain disturbs the robot's own programs.
- [api/ros2-basics.md](../api/ros2-basics.md): how many extra subscribers to the camera topics the computer can serve before the rates drop.
- [api/ros2-basics.md](../api/ros2-basics.md): **From another computer:** on a computer in the robot's network run `ros2 topic list` with `ROS_DOMAIN_ID` 14 and then 12, only listing. It settles whether the robot's topics are seen as shipped and which number counts.
- [api/ros2-launch-files.md](../api/ros2-launch-files.md): **Arguments and environment variables:** save what each launch file reports when asked with `ros2 launch --show-args`.
- [api/ros2-launch-files.md](../api/ros2-launch-files.md): **Starting a launch file by hand:** enter one tested example: stop what is in the way, start the launch file, check that it worked, end it, start the robot's normal programs again.
- [api/ros2-launch-files.md](../api/ros2-launch-files.md): **Starting a launch file by hand:** enter what is left running after a launch file is ended with Ctrl+C.
- [api/ros2-launch-files.md](../api/ros2-launch-files.md): **Launch files by job:** except `automatic_transport.launch.py`, `transport_dietitianl.launch.py` and `vllm_transport_dietitianl.launch.py`, which must not be started as delivered, start each launch file that is not used at every start once, with the robot on a stand, feet clear, the robot's own programs stopped and a hand at the power switch, and enter whether it works on the examined robot.
- [api/ros2-message-types.md](../api/ros2-message-types.md): **Units and allowed values of the fields:** test on the robot, on a stand with the feet clear, the signs that the code does not settle, with small values. Find the ends of a range by reading the code or with a stand-in and not on the robot, because a value out of range can end the program that drives the servos.
- [api/ros2-message-types.md](../api/ros2-message-types.md): **Using the types in your own program:** build the maker's message packages on another computer by the steps on the page about interface definitions, and note with which ROS 2 releases it works.
- [api/ros2-nodes.md](../api/ros2-nodes.md): **When a node ends:** with the robot on a stand, the arm supported and no walk under way, end each of the maker's nodes in turn and enter what stops working, what the servos do, and whether the node comes back.
- [api/ros2-nodes.md](../api/ros2-nodes.md): whether the set of nodes stays the same over an hour after a normal start.
- [api/ros2-nodes.md](../api/ros2-nodes.md): whether the set of nodes changes with the accessories plugged in, such as a microphone or a gamepad receiver.
- [api/ros2-parameters.md](../api/ros2-parameters.md): **Where each value comes from:** list every parameter of the nodes not yet read whose running value is not the shipped value, and find out what changed it.
- [api/ros2-parameters.md](../api/ros2-parameters.md): **Reading and changing a parameter:** confirm on the robot which changes take effect at once, for the sensor nodes only; never set `update_file_path` of the camera, which writes firmware into it, and nothing of a node that moves the robot.
- [api/ros2-parameters.md](../api/ros2-parameters.md): **Reading and changing a parameter:** establish how to read the parameters of nodes that share a name.
- [api/ros2-parameters.md](../api/ros2-parameters.md): **The list as the robot printed it:** read again the nodes that printed nothing or gave an error.
- [api/ros2-services.md](../api/ros2-services.md): **Calling a service: needs, reply and failure:** measure the time to the reply for the services that only read or that change a setting.
- [api/ros2-services.md](../api/ros2-services.md): **Calling a service: needs, reply and failure:** establish what a caller sees when the control board does not answer.
- [api/ros2-services.md](../api/ros2-services.md): **Actions:** with the robot on a stand, ask each action to cancel and enter whether the motion goes on, as the code suggests.
- [api/ros2-services.md](../api/ros2-services.md): **Calling a service: needs, reply and failure:** find out what happens when two programs call the same service at the same moment.
- [api/ros2-topics.md](../api/ros2-topics.md): **Topics you listen to:** measure the rates again over several minutes, with the robot on its battery, standing and walking.
- [api/ros2-topics.md](../api/ros2-topics.md): **Topics that exist only at times:** with the robot on a stand, the feet clear and the arm free, because these starts move the legs, start the mapping, navigation and voice programs one at a time and save the topics each one adds. Copy `/home/ubuntu/.ros/rtabmap.db` first, because the mapping in three dimensions deletes it.
- [api/ros2-topics.md](../api/ros2-topics.md): which topics have a publisher but never carry a message, seen over a longer time and with the robot on its battery.
- [api/sensor-interfaces.md](../api/sensor-interfaces.md): **Read one value now:** run the command on the robot and enter its exact output.
- [api/sensor-interfaces.md](../api/sensor-interfaces.md): **Battery:** a tested program that warns when the battery falls below a voltage chosen by its user.
- [api/sensor-interfaces.md](../api/sensor-interfaces.md): **Sound and wake word:** the messages published for a wake word, with a device connected.
- [api/sensor-interfaces.md](../api/sensor-interfaces.md): **Sound and wake word:** a tested program that records a sound and plays one, and whether it needs ROS.
- [api/sensor-interfaces.md](../api/sensor-interfaces.md): **Position filter:** call `/set_pose` with a heading and see whether `/odom` takes it.
- [api/servo-bus-protocol.md](../api/servo-bus-protocol.md): **What the control board passes on:** read command 0x20 through the control board directly after the robot is switched on, before its programs start; the maker's document gives "no holding force" as the default.
- [api/servo-bus-protocol.md](../api/servo-bus-protocol.md): **Timing:** measure the reply delay and the shortest pause between packets.
- [api/servo-bus-protocol.md](../api/servo-bus-protocol.md): **Timing:** record with a logic analyzer how the control board shares the bus between position commands and reads. Robot on a stand; clip the analyzer to signal and ground only, with battery and data cable out, because the middle contact beside them carries the battery's voltage without a fuse.
- [api/servo-bus-protocol.md](../api/servo-bus-protocol.md): **When something goes wrong:** with one spare servo off the robot, enter what it does with a wrong checksum and an unknown command; the maker's document does not say.
- [api/servo-bus-protocol.md](../api/servo-bus-protocol.md): **Packet layout:** record one request and its reply on the bus with a logic analyzer, clipped on as under Timing, add the capture under `evidence/`, and fill the example fields of their records.
- [api/servo-bus-protocol.md](../api/servo-bus-protocol.md): with the robot on a stand and the analyzer clipped on as under Timing, record on the bus a position read and a position command for each servo model fitted, the command to the position just read, and compare them byte for byte with the tables above.
- [api/servo-control.md](../api/servo-control.md): **Ask a servo where it really is:** with the robot on a stand and never during a walk, measure the time to read the position of one servo and of all servos, one request at a time. The request can block or end the program that drives the servos; if it does, start the robot's programs again.
- [api/servo-control.md](../api/servo-control.md): **Ask a servo where it really is:** add a tested request that asks every servo for its ID, position, offset, temperature and limits and for nothing else, with its output; link to the script named on operations.
- [api/servo-control.md](../api/servo-control.md): **Holding force:** run the two messages under "Try it first on the gripper" with the robot resting on a support, and say after each whether the fingers hold or are loose. It settles which way round `enable_torque` works.
- [api/servo-control.md](../api/servo-control.md): **Holding force:** with the robot on a support and the gripper empty, after servo 24 was released: command it a move of 10 counts, then push lightly from outside to feel whether it holds. Release it again, move it by hand, **take your fingers out,** switch the force on, and see whether it stays or jumps back to its last target. It settles how to take hold again without a jump.
- [api/servo-control.md](../api/servo-control.md): **Holding force:** read the state of all servos after switching on, before the robot's programs start. It settles whether the servos hold by themselves.
- [api/servo-control.md](../api/servo-control.md): **Move joints to a position:** send the example and the stop to one arm servo on a stand, and measure the shortest useful move time, the highest useful rate and the delay to the first motion.
- [api/servo-control.md](../api/servo-control.md): **Ask a servo where it really is:** as the last test of a session, with the robot supported, ask for the voltage of servo 24 and look at the list of nodes. If `/ros_robot_controller` is gone, the hazard is confirmed; start the robot's programs again.
- [api/stored-motions.md](../api/stored-motions.md): **Every motion of legs and arm:** never play `wave_and_grip` or `stand_flip`. Play `500`, `xianwei`, `kill_pose` and `open_LM` only on a stand with the feet clear, the last two because nobody knows what they are for. Play each other motion once on a stand, hands clear of the joints and one near the power switch. Only if its legs kept clear of each other and of the body, play it once on the floor with free space on all sides and somebody ready to catch the body; enter how much free space it needs and whether it can tip the robot over.
- [api/using-display-and-controls.md](../api/using-display-and-controls.md): **Display:** publish texts of 18, 20 and 23 characters on line 1 and count the characters that show; then send an empty text and see whether the line goes blank. It settles the line length and the clearing.
- [api/using-display-and-controls.md](../api/using-display-and-controls.md): **Buzzer:** send the one beep of that section and listen; never send `repeat` 0. It settles whether the command works.
- [api/using-display-and-controls.md](../api/using-display-and-controls.md): **Lights:** send the three blinks and watch which light blinks and how long; then send light 2 and see that nothing happens. It settles which light is LED1 and which byte order the board expects.
- [api/using-display-and-controls.md](../api/using-display-and-controls.md): **Buttons:** echo the topic and click K1, then K2, twenty times each; count how often `state` 1 and `state` 0 arrive, and listen for the board's own beep. Then hold each for 3 seconds. It settles whether clicks and long presses reach ROS.
- [api/using-display-and-controls.md](../api/using-display-and-controls.md): **Gamepad:** with `/joystick_control` ended and the robot supported, echo the topic and move every control of the pad. It settles the order, the signs and which letter is which shape. Then switch the pad off and say what the topic does.
- [api/using-display-and-controls.md](../api/using-display-and-controls.md): **Gamepad:** with the robot on a stand, walk with the left stick, let go, and see whether the legs go on stepping; then switch the pad off during a walk. It settles what stops the robot.
- [api/walking.md](../api/walking.md): **Walk a few steps:** run the two messages as typed commands, on the floor, and record what the robot does.
- [api/walking.md](../api/walking.md): **Stop the robot:** on a stand, start a counted walk of 20 steps, send `gait` 0, and note how long the legs still move; repeat with `gait` -2. It settles which stop is faster and whether both end the walk.
- [api/walking.md](../api/walking.md): **Walk at a velocity, the end:** on a stand with the feet clear, send one velocity of zero and watch whether the legs step; then send `gait` 0. Repeat with `gait` -2. It settles whether zero starts a walk and which message ends it.
- [api/walking.md](../api/walking.md): **Walk at a velocity:** only after the test on the stand above has shown that `gait` -2 ends the walk: on a clear floor with 2 m free ahead and somebody beside the robot with a hand near the power switch, walk at 0.03 m/s ahead for 10 seconds, stop with `gait` -2, and measure the way with a tape. About 0.5 m confirms that the robot moves at twice the commanded speed; about 0.3 m refutes it.
- [api/walking.md](../api/walking.md): **How far a step really goes:** measure distance and time per step with a tape for other strides, for the ripple gait and on other floors.
- [api/walking.md](../api/walking.md): **How the feet take turns:** on a stand, take one ripple step and record the servo commands. It confirms the order in which the legs lift, which so far is only read in the library.
- [api/walking.md](../api/walking.md): **How a walking command becomes steps:** count the messages on `/servo_controller` and on `/ros_robot_controller/bus_servo/set_position` during 10 steps on a stand. In the recordings of 2026-12-28 the second topic held 4 to 13 percent fewer; it settles whether commands are lost.
- [api/walking.md](../api/walking.md): **Move the body, one foot or everything:** run each command of that section once on a stand, and enter what the robot does.
- [hardware/buses-and-registers.md](../hardware/buses-and-registers.md): **Buses:** measure the signal level of each serial line with an oscilloscope, by the rules of layer 11, which also hold for the two lines below: robot on a stand, clips fitted with the battery out.
- [hardware/buses-and-registers.md](../hardware/buses-and-registers.md): **Identity register:** read the motion sensor's identity on the examined robot, with a logic analyzer on the bus while the control board starts.
- [hardware/buses-and-registers.md](../hardware/buses-and-registers.md): **Register settings:** record what the firmware in the examined board writes to the motion sensor at start, with a logic analyzer on the bus: range, output rate and filter. It confirms the values read from the published file.
- [hardware/buses-and-registers.md](../hardware/buses-and-registers.md): **Servo bus:** robot on a stand, its programs stopped: measure how long the servo bus is busy when all servos are commanded, and how many such commands fit in a second. Command each servo to the position it holds already, so that nothing moves.
- [hardware/computer.md](../hardware/computer.md): **USB devices:** enter how the USB devices change when each optional part of the kit is plugged in.
- [hardware/computer.md](../hardware/computer.md): **Storage and working memory:** measure the read and write speed of each storage device.
- [hardware/computer.md](../hardware/computer.md): **Temperature sensors and cooling:** enter the temperatures at rest and after thirty minutes of the maker's programs.
- [hardware/computer.md](../hardware/computer.md): **Temperature sensors and cooling:** read `trip_point_*_temp` and `trip_point_*_hyst` in `/sys/class/thermal/thermal_zone5/`, and `/sys/devices/pwm-fan/temp_control`. It settles whether the two upper steps and the switch-off temperatures of the fan are NVIDIA's too, and whether the system steers it.
- [hardware/computer.md](../hardware/computer.md): **Temperature sensors and cooling:** if a fan is fitted and the owner agrees: as administrator write 0 to `temp_control` and 255 to `target_pwm`, listen, then write 1 back to `temp_control`. It settles whether the fan obeys.
- [hardware/computer.md](../hardware/computer.md): **Which carrier board you have:** enter the color and meaning of each light.
- [hardware/control-board.md](../hardware/control-board.md): **Servo bus circuit:** measure the voltage levels on the servo line when it is idle and when a servo answers, with leads clipped to signal and ground while battery and data cable were out, because the battery's voltage stands on the contact beside them.
- [hardware/control-board.md](../hardware/control-board.md): **Known limits:** measure the voltage from the plus screw of `J8` to the middle pin of a servo socket, holding a pose and stepping. Robot on a stand with the feet clear; clip both leads on with the battery out, insulated and clear of the joints, because nothing fuses these two contacts; step by a counted walk. With the battery's current, which is an open point of power, it gives the loss in the switch.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **Mounting and axes:** check the direction of view and which way is up in the picture for each stance the maker's programs use.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **Connector and cable:** measure the current the camera draws, idle and with each picture stream on.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **Picture streams:** measure the time between a color picture and the depth picture that belongs to it.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **Lens calibration:** check the calibration with a printed pattern of known size.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **What it can see:** measure the field of view of each stream with an object of known size at a known distance.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **What it can see:** measure accuracy and spread of depth at several distances against a tape measure.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **What it can see:** measure the shortest and longest distance at which depth is given, on light, dark and shiny surfaces.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **What it can see:** measure the delay from an event to the picture that shows it.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **What it can see:** measure the share of one processor core that the driver uses with each stream on.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **At a glance:** describe any light on the camera and what it means, and when any infrared light source is on.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **Known limits:** describe where depth is missing or wrong: sunlight, glass, dark or shiny surfaces, edges of objects.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **Picture streams:** hold an object with sharp edges in front of the camera and compare a color picture with the depth picture that belongs to it. This shows how well the two line up.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **Frames of the camera:** start `ros2 run tf2_ros tf2_echo depth_camera_link rgb_camera_link` several times with the camera running, before and after the camera program, and note whether it shows about 10 mm or 0.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **What it can see:** find out with all other programs stopped whether the camera reaches the 15 pictures a second it is set to.
- [hardware/display-and-controls.md](../hardware/display-and-controls.md): **Display:** photograph the front plate between the front legs with the robot on, lines 1 and 2 covered. Its owner reports a display there that shows three lines; the photograph makes that evidence and shows what line 3 reads.
- [hardware/display-and-controls.md](../hardware/display-and-controls.md): **Lights:** with the robot supported, look at the row of lights beside the battery terminal right after switching on, before any command: which are lit, and in which color? By the firmware file `LED1` is steadily on and the other two stay dark. Note the color of `PWR1` and `PWR2` too, and leave the display out of any picture.
- [hardware/display-and-controls.md](../hardware/display-and-controls.md): **Buttons and switches:** with the robot supported and all work saved, hold `KEY2` for two seconds: a beep, then the computer halts. Watch the computer's power light. This settles whether the computer switches off or only halts.
- [hardware/display-and-controls.md](../hardware/display-and-controls.md): **Gamepad:** plug the receiver into any Linux computer and read its USB numbers with `lsusb`. By the firmware file they are `2563:0526` or `2563:0575`.
- [hardware/expansion-board.md](../hardware/expansion-board.md): **I2C:** by the five steps above, with the body and the arm supported and the robot switched off, plug an I2C module that works at 3.3 V into one of the I2C sockets, start, and search bus 1 and then bus 0. Prove the supply and ground contacts of the socket with a meter first, because their order is only read from the print. It settles the bus.
- [hardware/expansion-board.md](../hardware/expansion-board.md): **Sockets and pins:** check from a program that each signal pin found with the meter answers under its name in programs.
- [hardware/expansion-board.md](../hardware/expansion-board.md): **Power:** measure the voltage at the supply pin of each socket.
- [hardware/imu.md](../hardware/imu.md): **Mounting and axes:** check each axis and sign by tilting and turning the robot by hand, and enter the result as a table of motion, axis and sign.
- [hardware/imu.md](../hardware/imu.md): **How far to trust the numbers:** measure how far the estimated heading drifts at rest over ten minutes or more.
- [hardware/imu.md](../hardware/imu.md): **How far to trust the numbers:** measure how the offsets change from switch-on until the board is warm.
- [hardware/imu.md](../hardware/imu.md): **What is fixed and what you can change:** on a stand, turn the robot by hand faster than 64 degrees per second and watch `/ros_robot_controller/imu_raw`: the value should stop at about 1.12 rad/s. This confirms the range.
- [hardware/imu.md](../hardware/imu.md): **What is fixed and what you can change:** keep the robot still for 5 seconds, turn it by hand through a measured 90 degrees in about 5 seconds, keep it still again, and add up the turning rate less its value at rest. 90 confirms the scale.
- [hardware/imu.md](../hardware/imu.md): **Known limits:** with the robot's programs stopped, record the control board's serial line for 60 seconds with the time of every packet. This settles the true rate, counted so far only over 3.5 seconds (about 114 a second), and whether the packets come evenly.
- [hardware/imu.md](../hardware/imu.md): **Known limits:** with the board on USB power only and the robot supported, listen to `/ros_robot_controller/imu_raw`, press `RST` on the control board and listen again. Readings after the press mean that the sensor had not started well; none points to the USB supply.
- [hardware/lidar.md](../hardware/lidar.md): **Mounting and scan direction:** in the default stance, measure with a ruler from the floor to the center of the lidar's window. About 140 mm confirms the height worked out above.
- [hardware/lidar.md](../hardware/lidar.md): **Mounting and scan direction:** check angle 0 and the direction of counting with an object placed at a known angle.
- [hardware/lidar.md](../hardware/lidar.md): **Mounting and scan direction:** list which angles the robot's own legs, arm and body block, in the standard stance and while walking.
- [hardware/lidar.md](../hardware/lidar.md): **Connector and cable:** measure the supply voltage at the lidar and the current it draws, at start and while scanning, with leads fitted while the battery was out and the computer without power, by the rules of layer 11.
- [hardware/lidar.md](../hardware/lidar.md): **How far and how exactly it measures:** measure accuracy and spread at several distances against a tape measure, on a light and on a dark surface.
- [hardware/lidar.md](../hardware/lidar.md): **How far and how exactly it measures:** measure the shortest distance it reports correctly.
- [hardware/lidar.md](../hardware/lidar.md): **Check that it works:** say how you can see that the lidar works: whether its head turns, any light, and what it does when no program reads it.
- [hardware/lidar.md](../hardware/lidar.md): **Limits and known problems:** describe what it does not see or sees wrongly: glass, mirrors, black surfaces, sunlight, and anything above or below the scan plane.
- [hardware/lidar.md](../hardware/lidar.md): **Limits and known problems:** with the robot still, stand a thin dark rod about 1 m in front of the lidar, record `/scan_raw`, and repeat with a wide pale board. This shows whether the driver drops thin dark objects.
- [hardware/mechanical.md](../hardware/mechanical.md): **Arm and gripper:** measure the gap between the fingers with a caliper at three commanded positions of servo 24 between 450 and 700, hands out of the jaws while they move. This gives the relation between position and opening.
- [hardware/mechanical.md](../hardware/mechanical.md): **Where angle zero is:** with the robot still in its default stance, measure with a ruler from the floor to the center of an upper leg servo's axis. About 95 mm means that the model's zero holds, about 70 mm the walking code's.
- [hardware/mechanical.md](../hardware/mechanical.md): **Faults in the model:** with the robot on a stand and its feet clear, command servo 12, which drives `coxa_RM_joint`, to 0.2 rad in 2 seconds on `/servo_controller` (unit `rad`), and watch the right middle foot. Do not use the topic `/joint_controller`, which ends the servo program. Forward means that the published sign is right, rearward confirms the fault.
- [hardware/mechanical.md](../hardware/mechanical.md): **Arm and gripper:** ask the services `/arm_kinematics/get_link` and `/arm_kinematics/get_joint_range` for the link lengths and joint ranges in use. They only read.
- [hardware/power.md](../hardware/power.md): **What the data cable keeps alive:** with the switch off and only the data cable plugged in, body and arm supported, look at the lights `PWR1` and `PWR2` and measure from ground to pin 1 of an I2C header, to the middle pin of a servo socket and to pin 1 of `J1`. About 4.3 to 4.8 V, 3.4 V and 3.3 V, with `PWR2` lit and `PWR1` dark, confirm the explanation above; a flickering `PWR1` means that the converter U6 keeps trying to start.
- [hardware/power.md](../hardware/power.md): **The computer's supply can rise above 5 V:** switch off, body and arm supported, both ends of the computer's supply cable unplugged and the data cable pulled; then switch on and put a USB-C tester that only displays offers into the socket, and request nothing. With the computer unplugged this is the one exception to the rule that nothing else goes into this socket. Switch off and take the tester out before the computer's cable goes back in. It settles whether more than 5 V is offered.
- [hardware/power.md](../hardware/power.md): **Measured voltages and currents:** with the robot on a stand and by the rules of layer 11, measure the voltage of every rail with a meter, and its ripple if an oscilloscope is at hand.
- [hardware/power.md](../hardware/power.md): **Measured voltages and currents:** measure the servo voltage at the far end of a leg while the robot stands, through an insulated lead that was fitted with the battery out (how). Never hold a probe to a robot that walks.
- [hardware/power.md](../hardware/power.md): **Measured voltages and currents:** measure the current from the battery on a support, standing on the floor and walking, with a clamp meter on one battery lead, fitted with the robot off and tied to the body. It gives the real load on battery, switch and plugs.
- [hardware/power.md](../hardware/power.md): **Measured voltages and currents:** measure the voltage at the control board's supply output to the computer, with the computer at rest and at work, and the computer's current at full load.
- [hardware/power.md](../hardware/power.md): **Measured voltages and currents:** read the computer's own power sensor as administrator, idle and with the camera and lidar programs running.
- [hardware/power.md](../hardware/power.md): **Budget:** once the currents above are measured, add them up per state and compare each sum with the limit of its rail.
- [hardware/power.md](../hardware/power.md): **Voltages at which something happens:** hearing the alarm means going below the 10 V at which the maker says to stop, so do this at most once, on a stand, and watch the reported voltage all the time. Note the voltage at which it beeps; at 9.5 V stop, beep or no beep, switch off and charge at once.
- [hardware/power.md](../hardware/power.md): **Reading the battery from a program:** compare the reported voltage with a meter at the battery terminal, once nearly full and once nearly empty, and state the difference.
- [hardware/power.md](../hardware/power.md): **Run the computer without the battery:** enter which wall supply and which socket were used, what was unplugged, and where the power switch stood.
- [hardware/sensors.md](../hardware/sensors.md): **Servo readings:** compare the voltage that the servos report with the battery voltage that the control board reports at the same time; read the hazard on servo control before asking a servo for its voltage.
- [hardware/sensors.md](../hardware/sensors.md): **Servo readings:** compare the servos' reported position with the commanded position, standing and under load.
- [hardware/sensors.md](../hardware/sensors.md): **The computer's own sensors:** read the power monitor as administrator, and only read it, while the robot stands and while it walks. The temperatures have been read in both states.
- [hardware/sensors.md](../hardware/sensors.md): **Time stamps:** measure the delay from an event to the message that shows it, for each sensor.
- [hardware/servos.md](../hardware/servos.md): **Limits stored in each servo:** confirm on one servo of each model that a command outside its stored limits takes it to the nearer limit, as the HX-35H's manual says, only on a servo that is off the robot and turns freely. Never do it on the gripper or a fitted joint: if the servo does not keep to its limit, it is driven against a stop and can be damaged.
- [hardware/servos.md](../hardware/servos.md): **What a servo reports:** photograph the light of one servo of each model with the robot on, for its color and normal state.
- [hardware/sound.md](../hardware/sound.md): **At a glance:** connect the device that belongs to the examined robot's kit and check that the system sees it.
- [hardware/sound.md](../hardware/sound.md): **At a glance:** enter the vendor and product number of each device at hand in `data/hardware/bus-devices.yaml`, with this page in its page field and without the serial number.
- [hardware/sound.md](../hardware/sound.md): **Mounting and cable:** measure the current each device draws while listening and while playing at full volume.
- [hardware/sound.md](../hardware/sound.md): **Sound in and out:** check these on each device at hand.
- [hardware/sound.md](../hardware/sound.md): **Sound in and out:** find out whether a program gets the plain microphone sound or sound that the device has already processed, and whether it can record while it plays.
- [hardware/sound.md](../hardware/sound.md): **Sound in and out:** record silence with the robot's programs stopped, standing and walking, and enter the noise level of each.
- [hardware/sound.md](../hardware/sound.md): **Sound in and out:** measure the delay from a sound to the program that receives it.
- [hardware/sound.md](../hardware/sound.md): **Wake word and direction:** measure the accuracy of any reported direction, and the distance at which the wake word is recognized, in quiet and while walking.
- [hardware/sound.md](../hardware/sound.md): **Where spoken answers go:** with a device plugged in, and the robot on a stand with the feet clear, because a start with the maker's voice device also starts the program that walks on spoken words, open a session of the desktop, note which output `pactl info` in the container names as the default, and whether a choice made with the script and its volume are still there in a later session.
- [hardware/sound.md](../hardware/sound.md): **At a glance:** enter each button and light of the devices and what it does.
- [hardware/sound.md](../hardware/sound.md): **Known limits:** say how the noise of the servos and the fan affects recordings and the wake word.
- [hardware/sound.md](../hardware/sound.md): **Wake word and direction:** if a WonderEcho Pro is at hand, listen to its serial port at 115200 baud, with none of the robot's programs running, while you say "go forward" and "stop tracking". This settles which words the box knows.
- [hardware/sound.md](../hardware/sound.md): **Wake word and direction:** with an array on the robot, say the wake word from known directions and watch `/awake_node/angle`. The maker's walking program expects 90 straight ahead. This settles whether that holds.
- [hardware/specifications.md](../hardware/specifications.md): **Size and mass:** with the robot standing in its default stance, measure its outside length, width and height, the clearance under the body, and the height of the lidar and of the camera.
- [hardware/specifications.md](../hardware/specifications.md): **Motion:** measure the highest walking speed, the highest step the robot can climb and the steepest slope it can walk, each with floor and gait. The robot can tip over: use counted walks only, raise step and slope a little at a time, put something soft around it, and have somebody ready to catch the body.
- [hardware/specifications.md](../hardware/specifications.md): **Battery:** measure the run time from a full battery to the maker's stopping voltage of 10 V, once standing and once walking in counted walks with somebody beside the robot. Read voltage and servo temperatures every few minutes, and rest the robot on its belly as soon as one of the servos 1 to 20 passes 70 degrees C or one of 21 to 24 passes 55.
- [hardware/specifications.md](../hardware/specifications.md): **Battery:** measure the charging time, with the robot switched off.
- [hardware/specifications.md](../hardware/specifications.md): **Temperature and storage:** measure the temperatures the servos and the computer reach after a walk of a stated length, with the room temperature.
- [hardware/wiring.md](../hardware/wiring.md): **All cables:** confirm the polarity and the voltage of each supply cable with a meter at its open plug, with the robot on a stand and by the rules of layer 11. Unplug and plug only with battery and data cable out.
- [overview/conventions.md](conventions.md): **Units, axes and number formats:** confirm the body axes on the robot: which way it goes for a positive x and for a positive y. Walking with direction 0 (ahead) and turning with a positive rotation (to the left) fit them; both were measured on 2026-12-28.
- [overview/hazards.md](hazards.md): **Protection you can add:** write and test on a stand a small program in the container that sends the stop when velocity commands stop arriving; keep it under `examples/`.
- [overview/hazards.md](hazards.md): **Before you switch off, or leave the robot standing:** record what the servos do when the control board restarts and when the robot is switched off while it stands (hold, or go limp), with the body and the arm on supports.
- [overview/hazards.md](hazards.md): **What the robot does by itself, and what it does not:** the test of the low-battery alarm is described on power; enter its result here.
- [overview/hazards.md](hazards.md): **What the robot does by itself, and what it does not:** on a stand, feet clear, owner at the switch: send one small velocity, then a velocity of zero, then `gait` 0, and watch which of them ends the stepping.
- [overview/quick-start.md](quick-start.md): run the chapter from the first step to the last as it is printed, and enter what differs from what each step says you should see.
- [rebuild/acceptance-tests.md](../rebuild/acceptance-tests.md): **Shape and size:** on the examined robot in its start pose, measure with a ruler from the floor to the center screw of each upper leg servo. About 95 mm confirms the robot model, about 70 mm the walking code's zero.
- [rebuild/acceptance-tests.md](../rebuild/acceptance-tests.md): **Shape and size:** the distances between the feet, the height of the lidar's window and of the camera's lens, in the same pose.
- [rebuild/acceptance-tests.md](../rebuild/acceptance-tests.md): **Motion on the stand:** both stop messages, on a stand: how long until the feet are still.
- [rebuild/acceptance-tests.md](../rebuild/acceptance-tests.md): **Motion on the stand:** the gripper's opening at 380, 450, 500, 600 and 700 counts, in steps of 10, stopping if the jaws or the linkage push against a stop. Do not go above 700, because by the robot model the gear teeth can part.
- [rebuild/acceptance-tests.md](../rebuild/acceptance-tests.md): **Walking:** 49 steps measured with a tape, with a note of the floor and the foot tips.
- [rebuild/acceptance-tests.md](../rebuild/acceptance-tests.md): **Endurance:** temperatures of all servos after ten minutes of standing.
- [rebuild/app-programs-dances.md](../rebuild/app-programs-dances.md): **The first dance:** play each dance first on a stand with the feet clear and hands off, then on a free floor away from edges with somebody ready to catch the body, and enter how long each dance takes and how far the robot ends from its start.
- [rebuild/app-programs-kick-gestures-actions.md](../rebuild/app-programs-kick-gestures-actions.md): **Signs from hand points:** stand before the camera, call `/hand_trajectory/enter` and `/hand_trajectory/start` without entering `/hand_gesture`, and enter which hand of the person, left or right, gives messages on `/hand_trajectory/gesture`. Nothing moves.
- [rebuild/app-programs-kick-gestures-actions.md](../rebuild/app-programs-kick-gestures-actions.md): **Signs from hand points:** enter how many pictures a second `/hand_trajectory/image_result` carries while recognition is on; all hold times follow from it.
- [rebuild/app-programs-kick-gestures-actions.md](../rebuild/app-programs-kick-gestures-actions.md): **The kick:** after the test on a stand below, on a free floor with a soft ball and somebody ready to catch the body, hands away from the left front leg, enter whether the foot meets it, the size of the ball, and where it lay before the robot when the kick began.
- [rebuild/app-programs-kick-gestures-actions.md](../rebuild/app-programs-kick-gestures-actions.md): **The kick:** with the robot on a stand, record `/servo_controller` during a kick and enter whether the stance message comes before or after the first message for leg 1.
- [rebuild/app-programs-launch-files.md](../rebuild/app-programs-launch-files.md): **Start object tracking by hand:** with the robot on a stand and its feet clear, run the command beside the running robot programs, and enter whether `/object_tracking/init_finish` appears and nothing moves.
- [rebuild/app-programs-lidar-line-tracking.md](../rebuild/app-programs-lidar-line-tracking.md): **Check your copy:** with the robot on a stand (its legs will walk in the air), enter each original mode, feed the made-up messages of the tables with the real sensor's program stopped, and record `/controller/cmd_vel`, or the leg positions for balancing; enter any row that differs.
- [rebuild/app-programs-lidar-line-tracking.md](../rebuild/app-programs-lidar-line-tracking.md): **Balancing:** by the steps under "Balancing on the robot", with a second person ready to catch the body, tilt by 5 degrees sideways and then forward, and enter which way the body turns and how much of the slope is left.
- [rebuild/app-programs-lidar-line-tracking.md](../rebuild/app-programs-lidar-line-tracking.md): **Mode 1, avoid:** after the stop and `exit` have worked on a stand, on a free floor away from edges and with somebody beside the robot, measure how far the robot turns in one rest of 1.96 s and of 3.93 s.
- [rebuild/app-programs-line-and-object.md](../rebuild/app-programs-line-and-object.md): **Check your copy:** with the robot on a stand (its legs will walk in the air) and the camera program stopped, enter each original mode, publish the made-up pictures of the tables on `/depth_cam/rgb/image_raw`, record `/controller/cmd_vel`, and enter any row that differs.
- [rebuild/app-programs-line-and-object.md](../rebuild/app-programs-line-and-object.md): **The line in one picture:** enter how far ahead of the robot the three bands lie on the floor in the usual arm pose, and which column of the picture is straight ahead.
- [rebuild/board-driver-library.md](../rebuild/board-driver-library.md): **Reading a servo:** with the robot's programs stopped and one spare servo alone on the servo bus, send the question for the ID to 254 and write down the whole reply. By the published firmware file its first byte is 254; the board's own firmware may be another version.
- [rebuild/board-driver-library.md](../rebuild/board-driver-library.md): **The receive thread:** record the raw bytes of the port for ten minutes with the programs stopped, and count wrong checksums and pauses longer than 5 s; this tells how often the faults of the original occur.
- [rebuild/board-driver-program.md](../rebuild/board-driver-program.md): **At the stop:** with body and arm on a support, end the running node as Ctrl+C would (signal INT to its process), and write down the lines it prints, its exit status, and that no servo moved or went limp. Then start the robot's programs again; legs and arm move to the start pose.
- [rebuild/camera-calibrations.md](../rebuild/camera-calibrations.md): **Distances to the ground:** run `measure_distance.py` with `floor`, `objects` and `volume` in the poses of the table and compare with 0.32 m, 227 mm and 245 mm.
- [rebuild/camera-calibrations.md](../rebuild/camera-calibrations.md): **Places for the grip:** only after the stop has worked on a stand: with a red block, free floor all around and a second person near the power switch, start `intelligent_pick.launch.py` with `debug:=pick`, push the block into place with a stick, note whether the block is gripped, and compare the pair in the file before and after.
- [rebuild/camera-calibrations.md](../rebuild/camera-calibrations.md): **Color limits:** in daylight and in lamplight hold a red, green, blue and yellow block before the camera and note L, A, B of each, to see whether the shipped limits fit.
- [rebuild/commissioning-container.md](../rebuild/commissioning-container.md): **The eight steps:** carry out all steps on a second 64-bit ARM computer with the smallest set, and enter every package that was missing.
- [rebuild/commissioning-container.md](../rebuild/commissioning-container.md): **What must be there before the first start:** in that second container, take away one file at a time and enter what the start then does.
- [rebuild/commissioning-joints.md](../rebuild/commissioning-joints.md): **How far a joint may go:** robot on a stand, the servos of one leg released and the leg held by hand: turn each joint by hand until parts touch, and read the position at both ends; the same for the arm with a second person holding it.
- [rebuild/commissioning.md](../rebuild/commissioning.md): **4. Give each servo its number and its limits:** with one spare servo alone on the bus, send the setting packets of the table, and note for each whether it reads back, before and after the supply was switched off and on.
- [rebuild/commissioning.md](../rebuild/commissioning.md): **5. Put the horns on at count 500:** with one spare servo holding 500, set the offset +10 without storing it, and note which way the driven horn turns, seen from the front, and whether the position that it reports changes.
- [rebuild/commissioning.md](../rebuild/commissioning.md): **8. Join everything with the programs off:** robot on a stand, arm supported, hands clear, programs kept from starting: does a servo hold, move or hang loose between power-on and its first command.
- [rebuild/commissioning.md](../rebuild/commissioning.md): **10. First start on the stand:** the times of light, start pose and beep, taken from the power switch with a stop watch, on the battery.
- [rebuild/computer-system-image.md](../rebuild/computer-system-image.md): **Switch on the card slot:** read the robot's own device tree with `dtc -I fs /proc/device-tree` and compare it with NVIDIA's file of R32.7.5: first `cd-gpios` and `vmmc-supply` of `sdhci@700b0400`, then every other difference. The first alone: `xxd /proc/device-tree/sdhci@700b0400/cd-gpios`, whose second four bytes are the pin.
- [rebuild/computer-system-image.md](../rebuild/computer-system-image.md): **Start from the card:** read `/etc/nv_tegra_release` and the checksum of `/boot/initrd` in the system partition of the built-in memory, `/dev/mmcblk0p1`.
- [rebuild/computer-system-image.md](../rebuild/computer-system-image.md): **Write the card:** print names and start sectors with `sudo sfdisk -d /dev/mmcblk1`.
- [rebuild/computer-system-image.md](../rebuild/computer-system-image.md): **Swap and power:** find what holds the processor clock at 1200 MHz or more: read the lower limit, stop `nvphs.service` for a minute, read it again, and start the service.
- [rebuild/computer-system-image.md](../rebuild/computer-system-image.md): **Account, names and places:** print `/etc/default/locale`, and look whether any file sets `LC_ALL`: `grep -r LC_ALL /etc/default /etc/environment /etc/profile.d ~/.zshrc ~/.profile`.
- [rebuild/computer-system-image.md](../rebuild/computer-system-image.md): **Bring the packages up to date:** on a second computer with this module, note whether the update without the empty file ends with the errors described, and look in `/opt/ota_package/bl_update_payload.log`.
- [rebuild/computer-system-image.md](../rebuild/computer-system-image.md): **The work in order:** try the whole recipe on a second computer and card, and enter what had to be changed.
- [rebuild/computer-system-packages.md](../rebuild/computer-system-packages.md): **Install the whole set:** install it on a second card and compare the result with the robot's package list.
- [rebuild/computer-system-services-and-files.md](../rebuild/computer-system-services-and-files.md): **The home folder:** read `.asoundrc` (63 bytes), and look whether `.config/systemd` holds a service of the account itself. `.asoundrc` and `.config/systemd` are of August 2022.
- [rebuild/computer-system-services-and-files.md](../rebuild/computer-system-services-and-files.md): **Network:** print `/etc/NetworkManager/NetworkManager.conf` and the folder `conf.d` beside it, and compare them with the image.
- [rebuild/control-board-circuit.md](../rebuild/control-board-circuit.md): **Supply for the computer:** measure the voltage at the plus end of `C1` with the computer running, and its lowest value while the computer starts.
- [rebuild/control-board-circuit.md](../rebuild/control-board-circuit.md): **Servo bus circuit:** measure the level of the servo wire while a servo answers.
- [rebuild/control-board-circuit.md](../rebuild/control-board-circuit.md): **Reset and loader:** body and arm on a support, the robot's programs and `button_scan.service` stopped: measure `NRST` while RTS is on and DTR is off. The board stands still meanwhile and obeys nothing. To go back, set both lines off, close the port and press `RST`.
- [rebuild/control-board-firmware-design.md](../rebuild/control-board-firmware-design.md): **Hobby servo numbers:** with the robot supported and its programs stopped, set the offset of number 1 to 5, read it, set it back to 0; then ask for the offset of number 5 and note whether an answer comes within a second.
- [rebuild/control-board-firmware-devices.md](../rebuild/control-board-firmware-devices.md): **Light and buzzer:** with the robot supported and its programs stopped, send the light packet and the buzzer packet of "Check your copy" and time both with a sound and video recording. The light settles whether the examined board reads the times as the library sends them.
- [rebuild/control-board-firmware-devices.md](../rebuild/control-board-firmware-devices.md): **Display:** with the robot on, note whether the text on the display stands upright as seen from the front, and at which edge of the glass its cable leaves. Cover lines 1 and 2 in any picture.
- [rebuild/control-board-firmware-devices.md](../rebuild/control-board-firmware-devices.md): **Gamepad:** plug the receiver into a Linux computer and save `lsusb -v` and 20 raw reports: at rest, each stick at each end, each direction, each button, and with the gamepad switched off. This settles the places in the report and what byte 20 means.
- [rebuild/control-board-firmware-devices.md](../rebuild/control-board-firmware-devices.md): **Motion sensor:** record the control board's line from the moment of power-on for 5 seconds, on battery and on the USB cable alone, ten times each, and count how often no motion report comes.
- [rebuild/control-board-firmware-devices.md](../rebuild/control-board-firmware-devices.md): **Buttons:** with the robot on a stand and its programs stopped, listen on the control board's line while someone clicks K1 once, double-clicks it, and holds it for 3 seconds, and compare events and times with "Check your copy".
- [rebuild/depth-camera-library.md](../rebuild/depth-camera-library.md): **Packets:** record the USB traffic of the original from the start of the camera program until ten sets of pictures have come, on the computer with the kernel's `usbmon` and `tcpdump -i usbmon1 -w camera.pcap`, robot standing, nothing else started. It needs administrator rights and only listens. Compare the first packets with the tables. Keep the file private: it holds the serial number and pictures of the room.
- [rebuild/depth-camera-library.md](../rebuild/depth-camera-library.md): **Commands that the driver needs:** from the same recording, whether `MT`, `cw` and `DB` go out before `gi` as described, whether the camera answers `cw` with yes, and whether pictures come when a program of your own leaves the three out.
- [rebuild/depth-camera-library.md](../rebuild/depth-camera-library.md): **The picture message:** from the same recording, the unit of the times in the fields 27, 28, 30, 31, 60 and 61, by comparing two messages.
- [rebuild/depth-camera-library.md](../rebuild/depth-camera-library.md): **Calibration:** compare the block with the two `camera_info` topics at 640 x 400; they must agree through the formulas.
- [rebuild/depth-camera-library.md](../rebuild/depth-camera-library.md): **From message to picture:** record one raw set and the published pictures of the same scene, to confirm the unit of field 22, the correction with the numbers of field 5, and the removal of specks.
- [rebuild/desktop-tools-camera-programs.md](../rebuild/desktop-tools-camera-programs.md): **Two libraries that clash:** in the container, print `os.environ` before and after `import cv2` and note which variables with `QT` are new; then open a PyQt5 window with and without the proposed cure.
- [rebuild/desktop-tools-camera-programs.md](../rebuild/desktop-tools-camera-programs.md): **Color tool:** measure how long `ros2 topic list` takes in the container; above 2 s the tool starts a second camera program.
- [rebuild/desktop-tools.md](../rebuild/desktop-tools.md): **Settings program:** open it from the icon, press Apply with the robot on a stand, and note whether `systemctl status start_app_node.service` on the computer shows a new start.
- [rebuild/desktop-tools.md](../rebuild/desktop-tools.md): **Reaching the servos:** with the robot on a stand and the robot's programs running, press "Read deviation" ten times and note how often the window hangs.
- [rebuild/example-programs-body-and-vision.md](../rebuild/example-programs-body-and-vision.md): **Gait examples:** on a stand with the feet clear, send `gait` 1, `stride` 40, `height` 15, `time` 1.0, `rotation` 1.0, `steps` 2 and see that no two legs touch and no leg jumps. Only then send the same on the floor with a meter free on all sides, and enter by how many degrees the robot turns with each step and whether the feet slip. By the calculation it is about 17 degrees.
- [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md): **The tag finder:** measure the black square of the maker's printed tags with a ruler, hold tag 1 at 300, 400 and 500 mm before the lens, and enter d. It settles the unit of d.
- [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md): **`color_track`:** on a stand, with the arm free, record `/servo_controller` for 10 s while a red block stands 100 pixels beside the middle, and enter the rounds per second and whether the arm turns toward the block.
- [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md): **`apriltag_track`:** on a stand, start it without a tag in view and enter whether the legs step, and what the legs do after Ctrl+C.
- [rebuild/example-programs-depth-and-detection.md](../rebuild/example-programs-depth-and-detection.md): **From a pixel to the arm:** put the arm into the looking pose of the sorting example over a flat floor (the arm moves; keep clear of it), and enter the smallest and the median depth of the region beside the distance from the camera's glass to the floor, measured with a ruler.
- [rebuild/example-programs-depth-and-detection.md](../rebuild/example-programs-depth-and-detection.md): **Follow and grab:** put the red 30 mm block of the kit on a light stand 0.2 to 0.4 m before the camera, keep hands away and the space around the arm clear (the arm moves and grips), start `track_and_grab.launch.py` with the robot's programs stopped, and enter the rate of `/servo_controller` while it follows, whether the arm comes to rest, and at which distances the grip succeeds.
- [rebuild/example-programs-depth-and-detection.md](../rebuild/example-programs-depth-and-detection.md): **Shape sorting:** start `object_volume_measurement.launch.py` over a flat floor with the robot's programs stopped (legs and arm move once at the start), lay a block, a ball and a can under the camera, and enter which kinds and volumes the window shows beside the true ones.
- [rebuild/example-programs-hands-and-bodies.md](../rebuild/example-programs-hands-and-bodies.md): **Hand signs that start motions:** with the robot's programs stopped, start `hand_detect.launch.py`, hold up a hand, and enter how many pictures a second the window shows and how long 22 of them take. Nothing moves.
- [rebuild/example-programs-hands-and-bodies.md](../rebuild/example-programs-hands-and-bodies.md): **The front legs copy a person:** with the body on a stand and the feet in the air, start `pose_control.launch.py`, take the poses of the table in front of the camera, and enter whether the legs move as described and whether the six counts stay clear of the body.
- [rebuild/example-programs-object-detection.md](../rebuild/example-programs-object-detection.md): **Object detection:** in the container, with the robot's programs stopped, start `yolo_detect.launch.py`, call `/yolo/start`, and read `ros2 topic hz /yolo/object_detect` for 60 s, once with `model_size:=320` and once with 640. Only the camera and the detector start; nothing moves.
- [rebuild/example-programs-object-detection.md](../rebuild/example-programs-object-detection.md): **Waste sorting:** show the maker's cards PlasticBottle and Plate to `yolo_detect.launch.py model_name:=best_garbage_26`, call `/yolo/start`, and compare the name drawn in the window with the one on `/yolo/object_detect`. Nothing moves.
- [rebuild/example-programs-object-detection.md](../rebuild/example-programs-object-detection.md): **The cards and the block:** with the arm free, move servo 24 alone to 520 in 1 s (the gripper closes; keep fingers out), and enter the gap between the jaws, measured with a caliper.
- [rebuild/example-programs-transport-picking.md](../rebuild/example-programs-transport-picking.md): **Walking to the block:** on a stand with the feet clear, with the stop tested before and the arm free to move, start `automatic_pick.launch.py`, call `/automatic_pick/pick` with no red in view, and enter whether the legs step on the spot. End it with Ctrl+C and enter whether the legs stop.
- [rebuild/example-programs-transport-picking.md](../rebuild/example-programs-transport-picking.md): **From a pixel to a place for the gripper:** with the robot on a stand, the feet clear, hands away from the arm and one near the power switch, because the program goes on to grip, put a red block on a light support in view of the arm in pose A, enter its true place measured from the arm's foot and the place that the program logs after the word stop.
- [rebuild/example-programs-transport-picking.md](../rebuild/example-programs-transport-picking.md): **Arm poses:** measure how wide the jaws stand at 450, 460, 500 and 700 counts of servo 24, and enter the block width that is held at 450.
- [rebuild/example-programs-transport-picking.md](../rebuild/example-programs-transport-picking.md): **At the start:** with the robot on a stand, because legs and arm move, `automatic_pick.launch.py` started and nothing called, read `/controller_manager/servo_states` and enter whether the arm ends in pose B or in the stored pose slam; both are sent at nearly the same time.
- [rebuild/example-programs-transport-repairs.md](../rebuild/example-programs-transport-repairs.md): **Time limits:** with a second person ready to catch the robot, a clear floor, and only after the stop has been tested, let a copy walk to a block from 1 m away, and enter how long the approach takes from the reply to the grip.
- [rebuild/example-programs-transport.md](../rebuild/example-programs-transport.md): **The transport programs:** with your own map and the robot at its origin, start `navigation_transport.launch.py`, enter whether the program gets past the wait for the first `/amcl_pose`, and whether a goal after a finished round starts a second one, against the manual. Two people, a clear floor, and only after the stop has been tested.
- [rebuild/file-formats.md](../rebuild/file-formats.md): **Maps:** with a stored map loaded, run `ros2 topic echo --once --field data /map` and note whether any cell has the value -1; none is expected.
- [rebuild/file-formats.md](../rebuild/file-formats.md): **Marked pictures:** print `/home/ubuntu/third_party_ros2/yolo/xml2yolo_obb.py` in the container and note which folders it writes, what it puts into `data.yaml`, and how it parts training and test pictures.
- [rebuild/gamepad-and-keyboard-programs.md](../rebuild/gamepad-and-keyboard-programs.md): **Limits and known problems:** with the robot on a stand, press START, press L1 once, wait, press Y once, and note whether the legs begin to step.
- [rebuild/gamepad-and-keyboard-programs.md](../rebuild/gamepad-and-keyboard-programs.md): **Buttons in body mode:** with the robot on a stand press Y once and note whether the front of the body goes up, as the code says.
- [rebuild/gamepad-and-keyboard-programs.md](../rebuild/gamepad-and-keyboard-programs.md): **At the stop and on failure:** switch the gamepad off while its stick is held and record `/ros_robot_controller/joy`, to see whether the last values are repeated or zeros come.
- [rebuild/helper-scripts-spare-files.md](../rebuild/helper-scripts-spare-files.md): **Scripts a rebuild does not need:** print `.update.sh` and `.expand_rootfs.sh` in `/home/ubuntu/ros2_ws` and compare them with this page.
- [rebuild/helper-scripts-spare-files.md](../rebuild/helper-scripts-spare-files.md): Read the Python programs in `/home/ubuntu/third_party_ros2/data` (among them `converter_obb.py`, `create_folders.py`, `dota_to_txt.py`, `roxml_to_dota.py`, `split_data.py`, `trans_xml.py`, `xml2yolo.py`) and `/home/ubuntu/third_party_ros2/yolo` (`detect.py`, `detect_openvino.py`, `video_detect.py`, `xml2yolo.py`, `xml2yolo_obb.py`, `train.py`, `export.py`) in the container and record their arguments, inputs and outputs. Only their names are recorded; no program of the robot starts them.
- [rebuild/helper-scripts.md](../rebuild/helper-scripts.md): **The SLAM starter:** with the robot on a stand, open the SLAM icon ten times and note how often a tab is ended by the stop script; ask `ros2 service info /slam_toolbox/save_map` how many programs offer the service.
- [rebuild/helper-scripts.md](../rebuild/helper-scripts.md): **The Navigation starter:** with the robot on a stand and the arm free, because the start moves both, open the icon and note what the first tab prints.
- [rebuild/interface-definitions.md](../rebuild/interface-definitions.md): **Build the packages:** build the seven packages from `upstream/` in a fresh ROS 2 Humble container with the command above, run the byte checks, and note the output.
- [rebuild/interface-definitions.md](../rebuild/interface-definitions.md): **The bytes:** in the robot's container, with no program of the robot's stopped or started, run the `serialize_message` line for each row of both tables, messages and services, and compare.
- [rebuild/large-model-demonstrations.md](../rebuild/large-model-demonstrations.md): **The picture programs:** in the container, `find /home/ubuntu/large_models/resources -type f -printf '%s %p\n'`, for the sizes of the files.
- [rebuild/large-model-programs-functions-and-demonstrations.md](../rebuild/large-model-programs-functions-and-demonstrations.md): **What agent_process must add:** in the container, `python3 -c "from speech import speech; print(hasattr(speech.OpenAIAPI, 'llm_tools'))"`. Enter whether the robot's build has the calls for functions.
- [rebuild/large-model-programs-the-pick-up-program.md](../rebuild/large-model-programs-the-pick-up-program.md): **The grip:** with the robot on a stand, its feet clear, a 3 cm cube on a light block in front, hands away from the arm and one near the power switch, start `automatic_pick.launch.py`, box the cube, and enter the position logged after `stop` and how far the closed gripper is off.
- [rebuild/large-model-programs-the-pick-up-program.md](../rebuild/large-model-programs-the-pick-up-program.md): **Where the object is:** measure the camera's place in the gripper's frame with a ruler, and compare it with the matrix H.
- [rebuild/large-model-programs-walking-and-seeing.md](../rebuild/large-model-programs-walking-and-seeing.md): **Walking after a described object:** with an account of your own, call `/agent_process/set_vllm_content` with a camera picture and the English prompt described here, and enter whether the model answers with shares from 0 to 1 or with pixels.
- [rebuild/large-model-programs-walking-and-seeing.md](../rebuild/large-model-programs-walking-and-seeing.md): **Walking after a described object:** in the container, enter what `speech.OpenAIAPI(...).data_process([100, 100, 500, 500], 640, 400)` of the examined robot returns; the public builds give `[64, 40, 320, 200]`.
- [rebuild/large-model-programs-walking-and-seeing.md](../rebuild/large-model-programs-walking-and-seeing.md): **Walking in counted steps:** with the robot supported, send two walks of 3 steps with 1 s between them and count the steps of each.
- [rebuild/large-model-programs.md](../rebuild/large-model-programs.md): **Asking the model:** with an account set up, switch the Wi-Fi off, say a sentence, and enter what `/agent_process` logs and whether the node is still there. By the public builds of `speech` it should be gone.
- [rebuild/large-model-programs.md](../rebuild/large-model-programs.md): **Listening:** with a voice unit connected, enter how long `vocal_detect` listens when nobody speaks, and how long a pause ends a sentence. Expected are 3 s and 800 ms (English).
- [rebuild/launch-tree-views.md](../rebuild/launch-tree-views.md): **The view files:** with a screen and the robot's programs running, open `rviz2 -d` with the maker's `view.rviz` and note whether the robot model appears.
- [rebuild/launch-tree.md](../rebuild/launch-tree.md): **The robot model:** in the container, without starting anything, load the output of `xacro` on a copy of the model with the comment `note: test` in it as YAML with Python, and note whether that fails.
- [rebuild/lidar-and-camera-camera-driver.md](../rebuild/lidar-and-camera-camera-driver.md): **When a step fails:** start the driver with `ir_fps` 11 and note its output and exit code. Then pull the camera's plug for 5 seconds while it runs, and note which settings it hands over again.
- [rebuild/lidar-and-camera-integration.md](../rebuild/lidar-and-camera-integration.md): **Where the lenses are:** cover the color lens, seen from the front, and note which opening it is. It confirms the order of the openings.
- [rebuild/lidar-and-camera-integration.md](../rebuild/lidar-and-camera-integration.md): **Turn a depth pixel into a point:** put a box with sharp edges 0.5 m before the camera and compare its edges in a color and a depth picture of the same time. Repeat with `align_mode` set to false in the launch file.
- [rebuild/lidar-and-camera-integration.md](../rebuild/lidar-and-camera-integration.md): **Build the camera driver:** run the public version 0.2.1001 beside the robot's own, one at a time, and compare topics, rates and depth.
- [rebuild/lidar-and-camera-integration.md](../rebuild/lidar-and-camera-integration.md): **Wire the camera:** measure the camera's current at start and with all streams on.
- [rebuild/lidar-and-camera-lidar-driver.md](../rebuild/lidar-and-camera-lidar-driver.md): **From bytes to points:** look in the robot's compiled lidar driver for the instruction `fmadd`, which multiplies and adds with one rounding. It settles which row of test 5 is the robot's, and it moves nothing.
- [rebuild/lidar-and-camera-lidar-driver.md](../rebuild/lidar-and-camera-lidar-driver.md): **Check your copy:** end the lidar's driver, store two seconds of raw bytes from `/dev/lidar` at 230400 bit/s, start the driver again, and run them through the steps above. It moves nothing. Enter one packet on lidar serial protocol.
- [rebuild/maker-libraries-picture-helpers.md](../rebuild/maker-libraries-picture-helpers.md): **Following a marked object:** with the robot's programs stopped, run `ObjectTracker` on a recorded picture sequence in the container and enter whether OpenCV loads the two model files and how many pictures a second it follows. Nothing moves.
- [rebuild/maker-libraries-voice-helpers.md](../rebuild/maker-libraries-voice-helpers.md): **The six-microphone array:** with an array connected, record all bytes while the wake word is spoken from four known directions, and enter the full frames and which way 0 points.
- [rebuild/maker-libraries-voice-helpers.md](../rebuild/maker-libraries-voice-helpers.md): **The WonderEcho Pro:** with the box connected, record the bytes for the wake word, for falling asleep and for each fixed command, and enter the pause between packets.
- [rebuild/maker-libraries-voice-helpers.md](../rebuild/maker-libraries-voice-helpers.md): **Spoken answers:** enter whether `voice_play.play` returns before the sound has ended.
- [rebuild/maker-libraries.md](../rebuild/maker-libraries.md): **Light and buttons of the computer:** run `led.on()` and `led.off()` on the computer with the robot supported and the maker's service that holds the light stopped, as the page on the expansion board describes, and enter whether the light follows. Nothing moves.
- [rebuild/maker-libraries.md](../rebuild/maker-libraries.md): **Heartbeat of a mode:** enter how long after the last true the callback comes, measured with a small node of your own that only prints.
- [rebuild/manipulator-kinematics-program.md](../rebuild/manipulator-kinematics-program.md): **The field resolution turns the wrist:** with the robot's programs running, call `/arm_kinematics/set_pose_target` for 0.1, 0, 0.3, pitch 0, range -180 to 180, once with `resolution` 1.0 and once with 0.0. It moves nothing. Note `pulse` and `rpy`: the fifth count should be 504 and then 500.
- [rebuild/manipulator-kinematics-program.md](../rebuild/manipulator-kinematics-program.md): **The arm in the calculation:** on a stand, send the arm to 500, 720, 130, 150, 500 and measure with a ruler where the closed fingertips are, from the axis of servo 19 and from the bottom of the robot's body, against the calculated 0.128 m ahead and 0.225 m high.
- [rebuild/manipulator-kinematics-program.md](../rebuild/manipulator-kinematics-program.md): **What you need:** the time from request to reply of the original for a place that has no solution, with the range -180 to 180.
- [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md): **How a goal becomes steps:** with the robot on a stand start `navigation.launch.py map:=map_01`, save `ros2 node list`, `ros2 topic list -t` and `ros2 param dump` of each node, and enter what differs from this page.
- [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md): **Settings of slam_toolbox:** start mapping, walk 2 m, and count the lines "LaserRangeScan contains" in its terminal beside the scans on `/scan`. It settles how many scans mapping loses.
- [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md): **Settings of Nav2:** with navigation running and the robot standing, run `ros2 topic info /local_costmap/scan -v` and `ros2 param get /local_costmap/local_costmap obstacle_layer.scan.topic`. Expected are no publisher and `scan`.
- [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md): **Movement from the lidar and the position filter:** on the floor with 1 m free, walk 5 counted steps ahead and then turn by hand, and save `/odom_rf2o` and `/odom`. It settles the signs and how far the distance is right.
- [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md): **How a goal becomes steps:** only after `gait` 0 has stopped a walk on the stand: on the floor with 2 m free, away from edges, somebody beside the robot, send a goal 0.5 m ahead and watch whether the legs go on stepping when it is reached; then send `gait` 0.
- [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md): **RTAB-Map:** with the robot on a stand and a copy made of the old map, which the start deletes, start `rtabmap_slam.launch.py` and save its first 200 lines. They say which settings it took and from what it makes the floor map.
- [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md): **Movement from the lidar and the position filter:** let the lidar odometry run for a minute and note whether its first scan had more readings than later ones and what `/odom_rf2o` does then.
- [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md): **The robot's parts: `robot.launch.py`:** on a stand, watch in which stance the legs end after the start, `DEFAULT_POSE_M` or that of the stored pose. Use `rtabmap_slam.launch.py`, where the two differ most: servo 9 near 410 or near 395.
- [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md): **Who starts it with what:** with the robot on a stand, because the start moves legs and arm, start `navigation.launch.py` and note how many seconds pass until its terminal says that the managed nodes are active, and how often the line about a missing transform comes before.
- [rebuild/mapping-and-navigation-tests.md](../rebuild/mapping-and-navigation-tests.md): **On the robot, standing on a support:** run the rows of this table on the original and enter what differs.
- [rebuild/robot-description.md](../rebuild/robot-description.md): **The two programs that publish the frames:** run `ros2 topic echo --once /joint_states` and write down the names after `r_joint`, to confirm the order of the five finger joints.
- [rebuild/robot-description.md](../rebuild/robot-description.md): **Frames that are not in the model:** after three separate starts run `ros2 run tf2_ros tf2_echo depth_camera_link rgb_camera_link` and note each time whether the offset is 0 or 10 mm.
- [rebuild/ros-setup-processes.md](../rebuild/ros-setup-processes.md): **How a program serves its nodes:** end nothing, but read `/proc/<number of ekf_node>/task/*/comm` and the graph, to confirm that the transform listener sits in the position filter.
- [rebuild/ros-setup-processes.md](../rebuild/ros-setup-processes.md): **Who waits for whom at the start:** read the start times of all processes at three more starts; the 27 s and 22 s are from one.
- [rebuild/ros-setup.md](../rebuild/ros-setup.md): **The messaging library:** print `/etc/sysctl.d/10-cyclone-max.conf` in the container and the owner and mode of it and of `/etc/cyclonedds/config.xml`. The first is a small file of the unused Cyclone DDS set-up that by its name raises the largest receive buffer. Compare its values with `sysctl` on the computer.
- [rebuild/ros-setup.md](../rebuild/ros-setup.md): **The complete graph at power-on:** read the graph again with `tools/read-robot/read_ros_graph.py` while the robot stands on its battery, and note rates and first messages of `/imu`, `/imu_corrected`, `/odom` and `/ros_robot_controller/imu_raw`.
- [rebuild/ros-setup.md](../rebuild/ros-setup.md): **The complete graph at power-on:** read the graph within the first 90 seconds after the start, to see the nodes `/startup` and `/oled_show`.
- [rebuild/ros-setup.md](../rebuild/ros-setup.md): **How a program gets its ROS 2 set-up:** compare the environment of the running `move_controller` with that of a new shell; publish only the names that differ.
- [rebuild/ros-setup.md](../rebuild/ros-setup.md): **What you need:** install the package versions from the snapshot archive in a fresh arm64 container by the six steps, and compare the package list with the robot's.
- [rebuild/servo-behavior-and-adapter.md](../rebuild/servo-behavior-and-adapter.md): **How a servo behaves:** with a logic analyzer on the bus wire and one servo of each model, note the time from the last bit of a read command to the first bit of the answer, and the voltage of the wire at rest and while the servo answers.
- [rebuild/servo-behavior-and-adapter.md](../rebuild/servo-behavior-and-adapter.md): **How a servo behaves:** send one spare servo a read command with a wrong checksum, one with the unknown command 0x30, and a move to 1200; note whether it answers or moves.
- [rebuild/servo-behavior-and-adapter.md](../rebuild/servo-behavior-and-adapter.md): **How a servo behaves:** with one spare servo off the robot: release it, turn the horn by 100 counts, send the bare hold command, and note whether it stays or turns back; then set position limits that leave out its present place, and note whether it turns.
- [rebuild/servo-behavior-and-adapter.md](../rebuild/servo-behavior-and-adapter.md): **How a servo behaves:** with one spare servo on a debugging board: read the last move (0x02) before any move; prepare a move (0x07), then send a stop, a release or another move before the start (0x0B), and note whether the prepared move still runs; send a start with none prepared.
- [rebuild/servo-behavior-and-adapter.md](../rebuild/servo-behavior-and-adapter.md): **How a servo behaves:** with one spare servo of each model on a debugging board, fixed to the bench and with nothing on its shaft: motor mode at speeds 100, 500 and 1000, in this order, for ten seconds each (to end it in any case, switch its supply off), counting turns and noting the sense of rotation seen from the driven side; whether position limits still hold; and what it does when it goes back to position mode.
- [rebuild/servo-behavior-and-adapter.md](../rebuild/servo-behavior-and-adapter.md): **How a servo behaves:** read the holding state (0x0D) of all servos after switching on and before any program starts, the robot lying on its belly.
- [rebuild/servo-program-trajectory-actions.md](../rebuild/servo-program-trajectory-actions.md): **At each point:** on a stand, send the second goal of "Check your copy" to the arm and record `/ros_robot_controller/bus_servo/set_position`, to confirm the double entry for servo 22.
- [rebuild/servo-program.md](../rebuild/servo-program.md): **Settings file:** with the robot on a stand and `/controller_manager/joint_states` printed, command servo 12 from 500 to 550 and note whether the leg swings to the front and whether the reported angle rises, to settle the sign.
- [rebuild/servo-setup.md](../rebuild/servo-setup.md): **Set the offset:** with one spare servo off the robot at 500, send offset +20 and note whether the horn, seen from the driven side, turns counterclockwise (toward higher counts) or clockwise; read position and offset before, after, and after a power cycle without saving. That gives the sign, and whether the readings include the offset. Then set the limits 400 and 600, send 700, mark where the horn stops with offset 0 and with offset +20, and read the position each time: does the stop move with the offset? Keep fingers off the horn, and at the end write the old limits and the offset 0 back.
- [rebuild/servo-setup.md](../rebuild/servo-setup.md): **What each servo stores:** read mode, light and alarm choice (0x1E, 0x22, 0x24) of servos 1, 19 and 24, each alone on a debugging board.
- [rebuild/servo-setup.md](../rebuild/servo-setup.md): **The gripper:** the gap between the jaws at 380, 500, 600 and 700 counts, not above, with a caliper, moving in steps of 10 and stopping when the servo no longer follows.
- [rebuild/settings-and-calibration-programs-by-hand.md](../rebuild/settings-and-calibration-programs-by-hand.md): **Parameters of the examples:** with the robot on a support and its normal programs stopped, start `color_detect_node.launch.py` and `apriltag_recognition.launch.py`, which start only the camera beside themselves and move nothing, print their parameters with `ros2 param dump`, and compare them with the table.
- [rebuild/settings-and-calibration-tests.md](../rebuild/settings-and-calibration-tests.md): **On the robot:** do the second and the third test on the examined robot and enter what you saw.
- [rebuild/settings-and-calibration.md](../rebuild/settings-and-calibration.md): **Motion sensor:** with the robot at rest on a level floor, record ten seconds each of `/ros_robot_controller/imu_raw` and `/imu_corrected`, then turn the robot by 180 degrees on the same spot and record again. The mean of the two shows the error that the shipped file leaves.
- [rebuild/settings-and-calibration.md](../rebuild/settings-and-calibration.md): **Parameters at power-on:** ask `/LD19` with `ros2 param get /LD19 port_baudrate` and a time limit of 60 seconds, and `/servo_manager` the same way; both gave no print within 20 seconds.
- [rebuild/settings-and-calibration.md](../rebuild/settings-and-calibration.md): **Every settings file:** in a second container made from the same image, so that nothing on the robot changes, move one settings file away, start its launch file and note the message, to confirm the effects that were read from the code; first `nav2_params.yaml` and `lidar_filters_config.yaml`.
- [rebuild/small-devices-integration.md](../rebuild/small-devices-integration.md): **Gamepad:** plug the delivered receiver into a Linux computer and save `lsusb -v` and raw reports: at rest, each stick at each end, each direction, each button, after a press of `MODE`, and while the gamepad is switched off or carried out of range with a stick held. This settles its USB number, its layout, what byte 20 holds, and whether a lost pad sends its last state, zeros or nothing.
- [rebuild/small-devices-integration.md](../rebuild/small-devices-integration.md): **Expansion board:** the voltage on header pins 7 and 22 with the keys open and pressed.
- [rebuild/small-devices-integration.md](../rebuild/small-devices-integration.md): **What you need:** the current at 5 V of the display with all dots lit and of the gamepad's receiver.
- [rebuild/software-without-source.md](../rebuild/software-without-source.md): **The models of everyday objects:** `sha256sum` of the `.bin` files below `yolo_detect/models` in the container. Compare them with those of your own export; equal files show that the robot's models are the public ones.
- [rebuild/software-without-source.md](../rebuild/software-without-source.md): **Detection models:** put ten of the maker's cards in front of the camera one after the other, note the class and score that each model gives, and photograph the cards. This gives a figure for a trained replacement to reach.
- [rebuild/software-without-source.md](../rebuild/software-without-source.md): **Spoken commands without the network:** the text of one answer of the recognizer, to see all fields of its XML.
- [rebuild/speech-package.md](../rebuild/speech-package.md): **Reference:** in the container, with a headset connected, `python3 -c "from speech import speech; help(speech)"`. It lists the names and arguments of the robot's own build. Look for `llm_tools` first.
- [rebuild/speech-package.md](../rebuild/speech-package.md): **Listening with OpenAI:** time how long `asr()` waits in silence, and whether a sentence of 12 s comes back whole.
- [rebuild/speech-package.md](../rebuild/speech-package.md): **Sound files and volume:** time `play_audio` with a file of known length.
- [rebuild/start-up-chain-first-start.md](../rebuild/start-up-chain-first-start.md): **How the partition grows:** on a spare card with a freshly written image, watch the first start and note whether `df` shows the new size before the restart, how many rounds run, and when the restart comes.
- [rebuild/start-up-chain.md](../rebuild/start-up-chain.md): **The start script:** with the robot on a stand, run `sudo systemctl stop start_app_node.service` and then `docker top rospider`; note whether the robot's programs are still there. Then start the unit again, run the stop script, and note what `systemctl show start_app_node.service -p ActiveState,Result,ExecMainStatus` prints.
- [rebuild/start-up-chain.md](../rebuild/start-up-chain.md): **Sound needs an open desktop session:** with a session of the desktop open and the robot on a stand, start the container again and note whether `pactl info` works in it.
- [rebuild/start-up-chain.md](../rebuild/start-up-chain.md): **The screen script:** print `/home/ubuntu/.display.sh` and compare it with the steps given here.
- [rebuild/stored-motion-files-public-and-described.md](../rebuild/stored-motion-files-public-and-described.md): **The same seven motions in words:** hang the robot on a stand with all feet free, play `twist` once, film it from the front and the side, and correct the description where it differs.
- [rebuild/stored-motion-files.md](../rebuild/stored-motion-files.md): **Playing by topic:** on a stand with all feet free and hands clear, because the stop makes all joints jump, play `wave`, send `stop` during a row, and record `/servo_controller` and `/action_complete`, to confirm the steps of `stop`.
- [rebuild/third-party-software-tools.md](../rebuild/third-party-software-tools.md): **The editor and its add-ons:** `nvim --version` in the container gives neovim's version and build type; the file `cmake.config` or `build/CMakeCache.txt` its options.
- [rebuild/third-party-software-tools.md](../rebuild/third-party-software-tools.md): **How to use the list:** `ls -la /usr/local/bin /usr/local/lib` on the computer itself; the reading of 2026-12-29 ends after 80 lines. Read also which Node.js versions `~/.nvm/versions` holds in the container.
- [rebuild/third-party-software-tools.md](../rebuild/third-party-software-tools.md): **ROS 1:** the text of `~/noetic_ws/noetic-core.rosinstall`, if somebody wants to build that folder again.
- [rebuild/third-party-software.md](../rebuild/third-party-software.md): **The camera driver:** build the public version 0.2.1001 in a second workspace, start its `aurora930_node` in place of the robot's with the same arguments, and compare `ros2 topic hz` and one depth picture of the same scene. This shows whether library 1.1.19 works with camera firmware 2.0.8.
- [rebuild/third-party-software.md](../rebuild/third-party-software.md): **Building:** read the first lines of `log/latest_build/logger_all.log` in `third_party_ws`, `aurora_ws` and `orbbec_ws`; they hold the exact build command. Read the end of each `install/setup.sh` for the chained workspaces.
- [rebuild/voice-devices.md](../rebuild/voice-devices.md): **The name `/dev/ring_mic`:** with the robot on a stand and its programs stopped, plug the WonderEcho Pro in and save `lsusb -t`, `arecord -l`, `aplay --dump-hw-params` and whether `/dev/ring_mic` appears. This settles its USB numbers, whether it has a hub, and its sound formats.
- [rebuild/voice-programs.md](../rebuild/voice-programs.md): **Reader for the WonderEcho Pro:** connect the delivered box to a PC, open its serial port at 115200, say the wake word and each of the eight orders, and enter the bytes that come. It shows whether its firmware has the words that the program expects. Also measure how long the box listens after the wake word before it sends `AA 55 02 00 FB`.
- [rebuild/voice-programs.md](../rebuild/voice-programs.md): **Reader for the array, first half:** with an array, save the raw bytes of one whole frame of a wake word (its text is known, its bytes 5 and 6 are not), and enter the reported angle for a speaker in front, left, behind and right.
- [rebuild/voice-programs.md](../rebuild/voice-programs.md): **The recognizer:** with an array, `arecord -D hw:CARD=XFMDPV0018,DEV=0 --dump-hw-params` shows the sampling rates it offers. Enter them.
- [rebuild/voice-programs.md](../rebuild/voice-programs.md): **The package and its files:** in the container, run `ldd` on the installed program `voice_control` and enter where `libmsc.so` and `liboffline_record_lib.so` are found.
- [rebuild/voice-programs.md](../rebuild/voice-programs.md): **The walking part:** on a stand, time whether the walk begins during the spoken answer or after it.
- [rebuild/voice-programs.md](../rebuild/voice-programs.md): **The walking part:** on a stand with the feet clear, publish a text that is no order on `/asr_node/voice_words` twenty times and count how often the legs go on stepping.
- [rebuild/walking-program-commands.md](../rebuild/walking-program-commands.md): **Body posture:** on a stand, record `/servo_controller` for the first three lines of the posture table under "Check your copy", after `gait` -2, and compare the counts.
- [rebuild/walking-program-commands.md](../rebuild/walking-program-commands.md): **Walk a number of steps:** on a stand, send `gait` 0 after three of twenty steps and count the messages up to the last one, which must have the duration of the stop.
- [rebuild/walking-program-gaits.md](../rebuild/walking-program-gaits.md): **A whole counted walk:** on a stand, record `/servo_controller` during `gait` 1, stride 40, height 15, time 1.0, 2 steps, and compare with the ripple lines under "Check your copy". It confirms the ripple gait.
- [rebuild/walking-program-gaits.md](../rebuild/walking-program-gaits.md): **A whole walk at a velocity:** on a stand, record `/servo_controller` for 0.03 m/s ahead, then 0.06 m/s, then the stop, and compare the number of messages: 38, cycles of 50, and 12 before each change.
- [rebuild/walking-program-gaits.md](../rebuild/walking-program-gaits.md): **How far the robot goes:** on the floor, walk one step with stride 40 and `rotation` 0.2 and one with `direction` pi/2 and `rotation` 0.2. By the code the first turns by about 3.5 degrees and the second does not move the robot.
- [rebuild/walking-program-leg-geometry.md](../rebuild/walking-program-leg-geometry.md): **Shifting and tilting the body:** on a stand, send the posture messages of the page on commands with roll 0.1 and then pitch 0.1, and note which side of the body goes down. By the code the left side for roll and the rear for pitch.
- [rebuild/walking-program-leg-geometry.md](../rebuild/walking-program-leg-geometry.md): **Angles to servo positions:** on a stand, send servo 5 from 500 to 540 and note whether the left front leg swings to the front or to the rear. By the code it swings to the front.
- [rebuild/walking-program.md](../rebuild/walking-program.md): **The working loop:** on a stand, with nothing else recorded, measure the time between messages on `/servo_controller` during a counted walk. In the recordings, made while the computer also wrote camera pictures, the middle value was 21.5 ms.
- [rebuild/walking-program.md](../rebuild/walking-program.md): **Threads and waiting:** on a stand, start 20 steps with time 2.0, send `gait` 0 and then `gait` -2, and note when the robot stands. By the code the second message does nothing until the step is finished.
- [rebuild/wiring-harness-current-limits.md](../rebuild/wiring-harness-current-limits.md): **How the limits follow from each other:** current in one battery wire with a clamp meter, fitted and tied on as under "Check your copy": right after switching on with the programs kept from starting, at their start, standing, and during counted walks; and the same in the first cable of one leg and of the arm.
- [rebuild/wiring-harness-current-limits.md](../rebuild/wiring-harness-current-limits.md): **The computer's cable feeds more than the module:** current in the computer's supply cable with all programs running.
- [rebuild/wiring-harness-tests.md](../rebuild/wiring-harness-tests.md): **Check your copy:** voltage at the round plug of the computer's supply cable under full load, robot on a stand, with insulated leads fitted while everything was off.
- [software/accounts-and-security.md](../software/accounts-and-security.md): **Do these first:** test the change of the hotspot's password, and enter how the phone app joins again afterward.
- [software/accounts-and-security.md](../software/accounts-and-security.md): **Do these first:** test the four steps in this order, and check afterward that walking, camera, lidar and phone app still work.
- [software/accounts-and-security.md](../software/accounts-and-security.md): **Do these first:** steps to restrict network access are not entered yet.
- [software/accounts-and-security.md](../software/accounts-and-security.md): **Data sent to outside companies:** record which outside servers the voice programs contact, and when, with the microphone array attached.
- [software/configuration.md](../software/configuration.md): **Environment variables:** list the variables that a program started at power-on really has, and compare them with those of a shell opened by hand.
- [software/configuration.md](../software/configuration.md): **Stable device names:** plug in the voice module and enter the device name it gets.
- [software/configuration.md](../software/configuration.md): **How to change a setting:** test the commands that show the value now in use, the settings files, and what each device name points to.
- [software/configuration.md](../software/configuration.md): **How to change a setting:** with the body and the arm supported, note the start time of `start_app_node.service` (`systemctl status`), press Save and then Apply in the Tool without a change, and read the time again. It shows whether Apply does anything.
- [software/configuration.md](../software/configuration.md): **What the maker's manual has you change:** from a second computer on the same network run `ros2 topic list` with `ROS_DOMAIN_ID` 14 and then 12; only 14 should show the robot's topics.
- [software/configuration.md](../software/configuration.md): **How to change a setting:** change one switch, start the programs again with the body and the arm on a support, because the joints move, and enter what a new shell prints before and after.
- [software/container.md](../software/container.md): **What survives:** make a second container from the image under another name, without network and devices, list `/home/ubuntu/ros2_ws/src` in it and remove it again. It shows whether the image alone lacks the robot's programs, as inferred here.
- [software/container.md](../software/container.md): **What survives:** save the container with `docker export` to a drive with 20 GB free, and enter the time, the size and the check.
- [software/container.md](../software/container.md): **Python packages:** as root in the container, print the versions of `numpy` and `cv2`; expected are 2.2.6 and 4.12.0.
- [software/container.md](../software/container.md): **Packages:** run RTAB-Map once with the owner watching and the robot on a stand with its feet clear, because its launch file moves legs and arm at once; copy the old map `/home/ubuntu/.ros/rtabmap.db` first, because mapping deletes it. Its message package is at 0.21.4 while the program is at 0.22.1; whether that causes faults is not known.
- [software/control-board-firmware.md](../software/control-board-firmware.md): **The published file and the examined board:** on a stand, arm supported, the robot's programs and `button_scan.service` stopped and the owner present, read the chip's 512 KiB without writing and compare the first 105168 bytes with the checksum on this page. It shows how the board's version differs from the published file and whether the chip is protected against reading. If the read is refused, stop there: the chip is protected, and any option that takes the protection off erases the program that drives the servos. The board restarts, and nothing commands the servos meanwhile. To go back, close the port and press `RST`; if the board stays silent, switch the robot off, pull the data cable and switch on again.
- [software/network.md](../software/network.md): **Changing the network:** plug a network cable into the computer and enter which address the robot takes on it.
- [software/network.md](../software/network.md): **Changing the network:** test the commands that show the mode, the address and the signal strength now in use.
- [software/network.md](../software/network.md): **Changing the network:** measure the time from power-on until the robot can be reached, in each mode.
- [software/network.md](../software/network.md): **Connect to the robot:** test from a second computer that the robot's topics are visible and that a picture arrives; enter the rate.
- [software/network.md](../software/network.md): **Connections the robot makes by itself:** record which outside servers the robot contacts after power-on with nothing else started, for example for the time or for updates; name the program and how to switch it off.
- [software/network.md](../software/network.md): **Connections the robot makes by itself:** whether the phone app itself contacts outside servers.
- [software/network.md](../software/network.md): **Connect to the robot:** check that a router shows the computer's name, try the cable connection of the manual's section 1.4.2.3, and say whether the robot announces a name on the network.
- [software/network.md](../software/network.md): **Changing the network:** try the button `KEY1` after a mode was set by hand in the settings file, and enter which mode the robot takes.
- [software/operating-system.md](../software/operating-system.md): **Support and updates:** enter how many updates are pending, with the date counted and the command that counts them (`apt list --upgradable`).
- [software/operating-system.md](../software/operating-system.md): read the computer's own power and temperature sensors, with the command and the rights it needs.
- [software/operating-system.md](../software/operating-system.md): **Commands to inspect it:** add tested commands for kernel messages, loaded modules, temperatures and processor load.
- [software/operations.md](../software/operations.md): **Save the state of the robot:** run the whole set twice, with a restart of the robot between, and enter which values differ although nothing was changed.
- [software/operations.md](../software/operations.md): **Stop the robot's programs:** say what the legs and the arm do at the moment the programs end, and in which position the robot must be put first.
- [software/operations.md](../software/operations.md): **Start the robot's programs again:** say how the legs and the arm move during the start, and how much room the robot needs.
- [software/operations.md](../software/operations.md): **Choose what starts at power-on:** switch the robot off and on with the start turned off, check that no program that drives the servos runs, then turn it back on and check that everything starts; enter the output of both checks.
- [software/operations.md](../software/operations.md): **Choose what starts at power-on:** enter and test a way to read ID, position, offset, temperature and limits of all servos while the robot's programs are kept from starting at power-on, sending no movement; say which single program must run for it, if any.
- [software/operations.md](../software/operations.md): run every procedure on this page from start to end, and record the date and the result.
- [software/operations.md](../software/operations.md): with the robot's body on a stand and the arm supported, stop the container and start it again, and record what the joints do and whether the robot's programs come back by themselves.
- [software/operations.md](../software/operations.md): **See what is running:** enter how much of the processor and memory the robot's programs use, with the command.
- [software/operations.md](../software/operations.md): **Stop the robot's programs:** try `sudo systemctl stop start_app_node.service` with the body supported, and say whether the programs in the container end with it.
- [software/operations.md](../software/operations.md): **Start the robot's programs again:** run the service command and the command with `-d`, and enter the time until the beep.
- [software/operations.md](../software/operations.md): **Restart the camera program with larger shared memory:** try the permanent way of the page on delivery settings, and count the pictures for ten minutes.
- [software/operations.md](../software/operations.md): **Shut down and switch off:** enter how to tell from the lights that the computer has stopped, and how long it takes.
- [software/ros2-workspace.md](../software/ros2-workspace.md): **Compiled libraries without source:** list the names that the installed library `speech` offers, in the container. It may open the sound device. It shows whether the public language model programs could work with it.
- [software/ros2-workspace.md](../software/ros2-workspace.md): **Building the workspace:** run the build of one unchanged package; enter the time it took and the last lines that show success.
- [software/ros2-workspace.md](../software/ros2-workspace.md): **Building the workspace:** change a line of text that a Python program prints, start the program again without a build, and see whether the change shows.
- [software/ros2-workspace.md](../software/ros2-workspace.md): **Ask the robot which packages it has:** test `ros2 pkg prefix <package>`.
- [software/ros2-workspace.md](../software/ros2-workspace.md): which of the example, mapping, navigation and voice packages run without error on the examined robot, tried on a stand by the order of starting a launch file by hand, without the three transport files that must not be started as delivered.
- [software/ros2-workspace.md](../software/ros2-workspace.md): **The robot's copy is not the public copy:** with navigation started on a saved map and the robot standing still, put a box 0.5 m in front of the lidar and look at `/local_costmap/costmap` in RViz; also run `ros2 param get /local_costmap/local_costmap obstacle_layer.scan.max_obstacle_height`. No box in the map, or the value 0.0, confirms that the local map is blind.
- [software/ros2-workspace.md](../software/ros2-workspace.md): **The robot's copy is not the public copy:** compare the checksums of the 9 large files that were compared by size only.
- [software/scripts.md](../software/scripts.md): **Scripts to leave alone:** print `/home/ubuntu/.display.sh` on the computer and `/home/ubuntu/ros2_ws/.update.sh` in the container, and compare them with the descriptions, which rest on files of the same name and size for another robot.
- [software/software-stack.md](../software/software-stack.md): **Packages in the container worth knowing:** enter how many updates are waiting for the container's packages, with the date counted and the command that counts them.
- [software/startup.md](../software/startup.md): **The steps in order:** measure the time of each step after the power switch, over three starts, and record the conditions.
- [software/startup.md](../software/startup.md): **How to tell that the robot is ready:** enter what a person sees and hears during a normal start (lights, sounds, movement of the legs and the arm), with the time of each and the step in which a joint first moves.
- [software/startup.md](../software/startup.md): list the running programs several times after one start, and explain any that appear or end later.
- [software/startup.md](../software/startup.md): record what happens when the control board, the lidar or the camera is not connected at power-on.
- [software/startup.md](../software/startup.md): **How to tell that the robot is ready:** measure the time from the power switch to the start pose, to the beep and to the full list of programs, on the battery.
- [software/storage-and-boot.md](../software/storage-and-boot.md): **What starts from where:** say what the computer does when it is started with its removable memory card taken out.
- [software/storage-and-boot.md](../software/storage-and-boot.md): test a restore on a second memory card and record whether the robot starts from it.
- [software/storage-and-boot.md](../software/storage-and-boot.md): **Partitions:** list the top folders of the system partition of the built-in memory, and try whether the computer starts from it when `extlinux.conf` there names it as root.
- [software/systemd-services.md](../software/systemd-services.md): **What survives a restart:** say whether the system journal is kept over a restart and how large it may grow (`journalctl --list-boots`, `journalctl --disk-usage`).
- [software/systemd-services.md](../software/systemd-services.md): stop each of the maker's services, one at a time, with the robot's body on a stand, its feet clear of the floor and the arm supported, and record what stops working and whether a joint goes limp.
- [teardown/teardown-plan.md](../teardown/teardown-plan.md): establish a safe way to bring the robot into a folded posture before switching off, so that less has to be supported.
- [teardown/teardown-plan.md](../teardown/teardown-plan.md): with the robot on a stand and its programs kept from starting, find out whether any joint moves or stiffens at switch-on; item 1.8 and layer 10 rely on it.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Before opening:** state that the state of the robot was saved, that its programs were kept from starting at power-on, and how that is undone.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Before opening:** describe the reference pose, joint by joint, and state how closely two readings of it agreed.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Checks after refitting:** state whether voltage and polarity on the computer's supply cable and at a servo socket were right before anything was plugged in there.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Checks after refitting:** state whether every servo's position in the reference pose agreed with the reading taken before the teardown, and what was corrected.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Checks after refitting:** state whether every servo answers, and whether its stored settings equal those read before the teardown.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Checks after refitting:** state whether the lists of USB devices and serial ports equal those saved before the teardown.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Checks after refitting:** state whether the start of the robot's programs at power-on was turned back on and works.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Checks after refitting:** state whether the motion sensor, the lidar and the depth camera all report data.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Checks after refitting:** state whether the robot stands level and every joint moves the right way, first on the stand and then on the floor.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Checks after refitting:** state whether the battery voltage reported by the robot agrees with the cell checker.
<!-- END GENERATED -->

**Next:** [operations](../software/operations.md), for stopping, starting and saving the state of the robot. When you have it open, take
[open questions for the teardown](open-questions-teardown.md); [open questions](open-questions.md) links the lists that need no robot.

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](references.md#maker-code))

  <details>
  <summary>8 places cited</summary>

  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions get_bus_servo_state and get_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_read_position and bus_servo_read_and_unpack (and the two functions called that do not exist)
  - src/driver/ros_robot_controller_msgs/msg/BusServoState.msg
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_enable_torque

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](references.md#maker-schematic)): sheet 1, serial download circuit and buttons
- [Pull request 3 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/3) ([details](references.md#maker-code-pull-request-3)): (open, not merged)
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](references.md#maker-control-board-firmware)): address 0x080118F2 (command 0x0B, load 0) and address 0x08011904 (command 0x0C, load 1); jump table at address 0x0801175E
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](references.md#maker-servo-bus-protocol)): section 4, command 31
- [Sister board: serial protocol](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t#Lesson%2014%20RRC%20Communication%20Protocol%20with%20the%20Host%20Computer%20Analysis.pdf) ([details](references.md#maker-rrc-host-protocol)): pages 14, 15 (sister board: 0x0B unload, 0x0C load)
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](references.md#ros2-rclpy-source)): rclpy/rclpy/executors.py, class SingleThreadedExecutor (an error in a service's program is raised again and ends the node)

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
