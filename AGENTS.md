# Instructions for AI agents

This is an unofficial reference, not from Hiwonder, for a real walking robot, the Hiwonder ROSpider. Code you write
from it can make the robot walk off a table or drop to the floor. **Status: being filled in.** Something missing here is not recorded yet;
that does not mean the robot lacks it. Say "the spec does not record this yet".

## Four rules

1. **Look values up here.** Do not answer from memory, and never invent a topic, service, parameter, register, pin or servo ID.
2. **Never use an `inferred` value** to set a position, a speed, a voltage or a register, or to wire anything. Only a new part that you
   design from the rebuild pages may start from one: say so, and test the part alone before you join it to the robot.
3. **`unknown` means stop and ask.** Never guess.
4. **Every program that moves the robot stops it itself**, also on error and on exit. The stop is a `Traveling` message
   with `gait` 0 and a `time` above 0, sent while ROS still runs in your program; by the maker's code a velocity of zero does
   not end the walk ([walking](api/walking.md)). No stop has been tried on the robot yet: say so to the user.

## Your task

- **Write software for the robot:** find the page under [Where to look](#where-to-look). Read it, hazards
  included, before you write motion or servo code; take exact values from its data file.
- **Rebuild a part or write one of the maker's programs again:** start at `rebuild/README.md`. The pages in `rebuild/` describe the inside of the custom
  parts and programs: what each does at start, on each input and on failure, with formulas and constants. The other parts say how to use them.
- **Change this spec:** follow [Changing this spec](#changing-this-spec).

`tools/read-robot/read_robot.sh` reads from a running robot much of what may be missing here. It only reads;
its raw output holds private data and stays outside this repository.

## Hazards

Critical. Each link leads to the full text, with what to do instead and how to recover:

<!-- BEGIN GENERATED hazards severity=critical form=short -->
- HAZARD: Never switch the robot on while its charger is plugged in. ([full text](hardware/power.md#charge))
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](api/walking.md#walk-at-a-velocity))
- HAZARD: A walking command with 0 steps also walks without end. ([full text](api/walking.md#choose-the-values-of-a-counted-walk))
- HAZARD: Asking through ROS for a servo's voltage or torque state ends the program that drives all 24 servos. ([full text](api/servo-control.md#ask-a-servo-where-it-really-is))
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](api/servo-control.md#holding-force))
- HAZARD: Setting `enable_torque` to 1 makes the servo go limp; the name is the wrong way round. ([full text](api/servo-control.md#holding-force))
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](api/ros2-launch-files.md#starting-a-launch-file-by-hand))
- HAZARD: A running app mode (line following and others) keeps the robot walking if the program or phone that started it disappears. ([full text](api/maker-applications.md#start-and-leave-a-mode))
- HAZARD: Never plug the 12.6 V battery charger into the round supply socket of the computer; that input is made for 5 V. ([full text](hardware/power.md#charge))
- HAZARD: A shorted, damaged, overcharged or wrongly charged lithium battery pack can catch fire. ([full text](hardware/power.md#charge))
- HAZARD: A program that writes a card image or changes a partition erases whatever disk you name, also the one your PC runs from. ([full text](rebuild/computer-system-image.md#write-the-card))
<!-- END GENERATED -->

Caution:

<!-- BEGIN GENERATED hazards severity=caution form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](api/control-board-serial-protocol.md#link-settings))
- HAZARD: A limp joint that lies beyond the limits stored in its servo turns to the limit by itself as soon as it is ordered to the place where it lies. ([full text](api/servo-control.md#take-hold-again-without-a-jump))
- HAZARD: A message on `/controller/set_pose_euler` whose height is left at 0 lowers the body onto the floor. ([full text](api/walking.md#put-the-body-in-a-posture))
- HAZARD: The undocumented gait 3 leaves the robot on two feet for part of every step. ([full text](api/walking.md#how-the-feet-take-turns))
- HAZARD: The gamepad is live whenever the robot's programs run; a touched stick makes the robot walk. ([full text](api/using-display-and-controls.md#gamepad))
- HAZARD: The robot's copy of the example `automatic_transport` sends arm positions to leg servos as soon as it starts. ([full text](api/maker-applications.md#examples))
- HAZARD: A servo that gets too hot, or whose supply leaves its limits, drops its holding force without a command. ([full text](hardware/servos.md#what-makes-a-servo-let-go))
- HAZARD: Writing a servo ID to the broadcast address 254 gives every connected servo that ID. ([full text](hardware/servos.md#replace-a-servo))
- HAZARD: By the published firmware file the control board only beeps on a low battery; nothing switches off or lowers the robot. ([full text](hardware/power.md#voltages-at-which-something-happens))
- HAZARD: On the examined robot the legs moved for about 7 seconds after button `K2` of the control board was held for about 2 seconds; no program had ordered it. ([full text](software/control-board-firmware.md#what-the-board-does-by-itself))
- HAZARD: By the schematic battery input, charger jack and servo sockets have no fuse, and the charger jack always carries battery voltage. ([full text](hardware/power.md#what-is-protected-and-what-is-not))
- HAZARD: By the schematic the servo sockets carry the battery's voltage, up to 12.6 V; never feed a Jetson Nano or a 5 V part from them. ([full text](hardware/power.md#what-is-protected-and-what-is-not))
- HAZARD: Plug nothing but the computer's supply cable into the socket 5V5A-OUT. ([full text](hardware/power.md#the-computers-supply-can-rise-above-5-v))
- HAZARD: While the computer has its own supply, the USB cable keeps the control board and its servo sockets under voltage. ([full text](hardware/power.md#what-the-data-cable-keeps-alive))
- HAZARD: Do not write firmware to the control board, not even the file that the maker publishes for the ROSpider. ([full text](hardware/control-board.md#firmware-start-up-mode-and-recovery))
- HAZARD: A time below 0 or above 65.535 seconds sent to the buzzer or the light ends the program that drives every servo. ([full text](api/using-display-and-controls.md#buzzer))
- HAZARD: A servo number above 255, an offset outside -128 to 127 or a list that is too short ends the program that drives every servo. ([full text](api/servo-control.md#settings-that-a-servo-keeps))
- HAZARD: The name `stop` on `/controller/run_actionset` makes all legs and the arm jump to the start pose within 0.2 seconds. ([full text](api/walking.md#play-a-stored-motion))
- HAZARD: The stored motion `wave_and_grip` sends legs and arm to positions meant for another robot. ([full text](api/walking.md#play-a-stored-motion))
- HAZARD: The examples `prevent_falling` and `cross_bridge` walk as soon as they start, and may use an old floor distance. ([full text](api/walking.md#examples-of-the-maker-that-walk-by-themselves))
- HAZARD: If the maker's voice device is plugged in, every start of the robot also starts a program that walks on spoken words. ([full text](api/using-display-and-controls.md#spoken-orders))
- HAZARD: The depth camera's parameter `update_file_path` makes its driver write that file into the camera as firmware. ([full text](hardware/depth-camera.md#settings))
- HAZARD: The examples that carry a block can push the arm against the body, or walk on, when the depth picture has gaps. ([full text](rebuild/example-programs-transport-picking.md))
- HAZARD: Do not send the gripper, servo 24, above 700 counts, although the servo accepts 800. ([full text](api/manipulator.md#opening-and-closing-the-gripper))
- HAZARD: With the WonderEcho Pro, the order "come here" during a spoken walk leaves the robot walking without end. ([full text](rebuild/voice-programs.md#turning-to-the-voice))
- HAZARD: A leg or arm joint that is held against its command can overheat its plug and wire; no fuse stops that. ([full text](hardware/wiring.md#limits))
<!-- END GENERATED -->

All of them in full are in `overview/hazards.md`. In `data/api/`, a record's `hazards` field names the ones
that apply to it.

## What programmers get wrong on this robot

Many of these have one cause. Commands go one way: from your program through the walking program (`/controller`), the servo program
(`/controller_manager`) and the board driver (`/ros_robot_controller`) to the control board. Nothing reports back whether a joint got there, and
an error that nothing catches ends one of these programs for good, because nothing starts it again.

<!-- BEGIN GENERATED traps -->
- **ROS 2 does not run on the computer's own system.** Over SSH the computer is Ubuntu 18.04. It has ROS 1 Melodic installed under `/opt/ros/melodic`, which the robot's programs do not use, and no ROS 2. Do this: Run every ROS command inside the container (software/container.md gives the exact command).
- **Camera pictures stop arriving after some minutes.** Programs receive fewer and fewer color and depth pictures and, after some minutes, none; small messages such as the camera's calibration keep arriving. Do this: Start the camera program again with a Fast DDS settings file that asks for a 64 MB block (software/operations.md, section "Restart the camera program with larger shared memory").
- **Joint and servo state topics report commands, not measurements.** The reported joint positions follow what was commanded even if a servo did not get there. Do this: Read the servos through the control board with the robot's programs stopped, or ask the service `/ros_robot_controller/bus_servo/get_state` for the position only; read the hazard on servo state requests first.
- **The odometry topic does not follow the walking.** `/odom` is published about 30 times a second but does not track how far the robot walked. Do this: Do not use `/odom` for distance walked; count steps or use the lidar.
- **The maker's stop script ends every program with "ros" in its command line.** A program of your own that runs in the container beside the robot's programs is ended too when they are stopped. Programs on the computer itself are not touched, so `button_scan.service` goes on holding the control board's port. Do this: Keep those letters out of the path and arguments of anything that must survive the stop.
- **A message on /joint_controller breaks the servo program.** By the code a message with a known joint name moves nothing and ends `/controller_manager`, the program that all walking and arm commands pass through. Do this: Do not publish there. Use `/servo_controller`. The joint slider window that `robot_description.launch.py` can start sends to this topic too.
- **A wrong pose name ends the walking program.** By the code a request on `/controller/set_pose_1` with an unknown pose name gets no error reply but ends the program `/controller`. A valid name gets its reply before the robot has moved. A message on `/step_controller/cmd_param` with an unknown name ends `/controller` and `/perform_actions`. Do this: Send only names that the page on walking lists, and do not take the reply as a sign that the pose is reached.
- **A foot position out of reach ends the walking program.** By the code a point that the leg cannot reach, or a leg number outside 1 to 6, ends the program `/controller`. The robot then stands but no longer answers walking or body commands. Do this: Check the leg number, and change a foot position in small steps from a known stance. If it happened, support the robot and start its programs again.
- **The arm trajectory action does not move joint5.** By the code a trajectory for the arm moves joints 1 to 4 only; positions given for `joint5` (servo 23) are dropped without a message. Do this: Move servo 23 through `/servo_controller`.
- **The arm position service replies success even without a solution.** The service moves nothing, although its name says "set"; it only returns servo positions. `success` is always true. If the position cannot be reached, the list `pulse` is empty. Do this: Test whether `pulse` is empty, then send the positions yourself on `/servo_controller`.
- **The driver offers motors, hobby servos and a radio receiver that the board does not have.** Commands to motors and hobby (PWM) servos move nothing, and nothing ever comes from the radio receiver topic. The board that was examined answered requests for hobby servos 1 to 4 with position 1500 and offset 0, although it has no such servos. The published firmware does not answer them; with it such a call of the maker's library never returns and also blocks every later read of a bus servo. The manual names PWM servo drivers on the board. Do this: Do not use them; only the 24 bus servos exist.
- **Reports from the control board can end for good after five quiet seconds.** If the control board sends nothing for 5 seconds, battery, motion sensor, button and gamepad messages stop and do not come back, even when the board sends again. Commands to the servos still go out. Do this: Start the robot's programs again. A corrected version was offered to the maker.
- **The control board library hands out old reports and drops new ones.** A program that asks rarely gets a stale value first. The robot published 36 to 45 motion readings a second on 2026-12-28 although about 114 a second arrive from the board. Do this: Read often, or read once and throw the first value away.
- **Button messages seldom report the click.** A press of K1 or K2 gives state 1. State 0, the click, should reach the topic only now and then. Do this: Build on state 1.
- **The motion sensor sent nothing while the board ran from the USB cable.** On 2026-12-29, with the control board fed only by the USB cable, no motion message came in 8 seconds while battery and gamepad messages did. On battery the sensor worked, both on 2026-12-28 and again from 2026-12-30 on. Without it `/imu` and `/odom` are silent too. Do this: Check that `/ros_robot_controller/imu_raw` sends before you rely on it. If it does not, support the robot, switch it on and start it from the battery; the examined sensor sent again after such a start. Whether the button RST brings it back has not been tried.
- **With the power switch off the control board can send nothing at all.** With the switch off and the computer on a supply of its own, `/dev/rrc` is there, but the control board sends not one byte: no battery, motion sensor or gamepad message, and no servo answers. It is not always so: earlier on 2026-12-29 the board still reported 3410 to 3484 mV in this state. A reset through RTS and DTR, switching the board's USB device off and on, and taking the computer's supply away until the board's lights went out did not help. The button RST was not tried. Do this: Do not take the board or its cable for broken. Support the body and the arm, switch the robot on, start the computer, and look again; the examined board answered after each start with the switch on.
- **The raw turning rate is not zero at rest.** With the robot at rest the raw values showed turning rates of about -5.2, 3.3 and -0.3 degrees per second. Do this: Use `/imu_corrected` or `/imu`, or subtract the mean of a few seconds at rest. Take that mean anew at every start and whenever the robot rests, because the offset moves by up to 0.4 degrees per second.
- **The lidar reports nothing behind the robot.** Readings from 120 to 240 degrees are never valid (NaN), so a third of the circle, behind the robot, is missing. On `/scan`, readings below 0.2 m and above 15 m are minus and plus infinity. Do this: Test every reading with a function such as `isfinite`. Do not walk backward on the strength of the lidar.
- **The lens values published for the depth picture belong to another lens.** Points worked out from the depth picture with the values of `/depth_cam/depth/camera_info` are off by about 13 rows, about 1.8 degrees up or down on the examined camera. Do this: Use the values of `/depth_cam/rgb/camera_info` for the depth picture too, without lens distortion.
- **Depth pictures are labeled mono16.** Programs that expect the usual label 16UC1 for depth refuse the pictures or treat them as gray pictures. Do this: Take the picture without conversion (for example `passthrough` in `cv_bridge`) and treat the numbers as millimeters.
- **The maker's public code differs from the code on the robot.** More than 100 files differ between the public code and the examined robot's workspace, among them object detection, navigation settings and the language model programs. The packages for the servos, walking, arm and control board are the same. Do this: Do not copy the public code over the robot's: the public object detection needs `tensorrt`, which the container lacks, and calibration files would be overwritten. Look at the robot's own file before you rely on a detail.
- **Python in the container reports one OpenCV version and loads another.** `pip list` shows `opencv-contrib-python` version 4.9.0.80, but `cv2` loads as 4.12.0. Do this: Print `cv2.__version__` in your own program, and do not judge by `pip list`.
- **After a goal the legs probably go on stepping.** The robot has reached its goal, or the goal was canceled, and it still lifts its feet on the spot. Do this: After every goal, cancel or end of navigation send a `Traveling` message with `gait` 0.
- **The object detection example shows nothing until it is switched on.** After the start no window opens, and nothing comes on `/yolo/object_detect`. Do this: Call `ros2 service call /yolo/start std_srvs/srv/Trigger` in the container. The launch file for your own models, `yolo_detect_demo.launch.py`, starts switched on.
<!-- END GENERATED -->

## Where to look

A page has two halves. The upper half explains how the thing works and is worth reading before you write code that touches it. The lower half, under the
heading "Reference" on the pages that have one, holds the complete tables, some folded in `<details>`; search there for an exact name. For how to use a
program, look in `api/`; for what it does inside, step by step, in `rebuild/`. The scripts that run in Ubuntu and in the container are on
`software/scripts.md`, and what starts at power-on is on `software/startup.md`.

For the name of a topic, chip or setting, search `data/` or read `overview/index.md` (A to Z). Data sheets and
manuals are in `overview/references.md`; what the maker offers for download, and what is wrong in it, is in
`overview/maker-material.md`. The maker's message definitions lie unchanged in
`upstream/`; `data/api/interface-fields.yaml` has every field with its place and exact data type as the robot has it, and
`data/api/message-fields.yaml` the units and special values for each topic or service. If you cannot search the repository, `llms.txt` lists every page and data file. "outline" means that the page still holds
little more than headings.

<!-- BEGIN GENERATED index form=table -->
| Page | What it covers | Data | State |
|---|---|---|---|
| `overview/system-overview.md` | The whole robot on one page | `data/hazards.yaml`, `data/components.yaml` | 11 records |
| `overview/quick-start.md` | From switching the robot on to five steps across the floor | `data/hazards.yaml` | 6 records |
| `overview/hazards.md` | Every known way to hurt someone or damage the robot | `data/hazards.yaml` | 37 records |
| `overview/as-examined.md` | Which robot this spec describes | `data/as-examined.yaml` | 15 records |
| `overview/known-problems.md` | What is broken, surprising or wrongly documented | `data/problems.yaml`, `data/hazards.yaml`, `data/api/control-board-commands.yaml`, `data/api/message-fields.yaml` and others | 127 records |
| `overview/conventions.md` | How to read a fact in this spec | `data/hardware/servos.yaml` | 1 record |
| `overview/index.md` | Look up a name from A to Z | all of `data/` | text |
| `overview/references.md` | Data sheets, manuals, the maker's material and source code | `data/references.yaml`, `data/hazards.yaml` | 340 records |
| `overview/maker-material.md` | Where the maker's manuals, downloads and code are | `data/hazards.yaml` | 2 records |
| `overview/open-questions.md` | How much is not known yet | all of `data/` | text |
| `overview/open-questions-robot-on.md` | What to read from the robot while it runs | all of `data/` | 5 records |
| `overview/open-questions-teardown.md` | What can only be found by opening the robot | all of `data/` | 3 records |
| `overview/open-questions-saved-files.md` | What is known from saved files but not written up | all of `data/` | text |
| `overview/open-questions-other.md` | What to look up in documents or ask the maker | all of `data/` | 1 record |
| `hardware/specifications.md` | The robot's main figures on one page | `data/hardware/specifications.yaml`, `data/hazards.yaml` | 56 records |
| `hardware/components.md` | The complete list of the robot's hardware parts | `data/hardware/kits.yaml`, `data/components.yaml`, `data/hazards.yaml` | 41 records |
| `hardware/power.md` | Charging, switching on and off, and every supply | `data/hardware/specifications.yaml`, `data/hardware/rails.yaml`, `data/hardware/power-measurements.yaml`, `data/problems.yaml` and others | 77 records |
| `hardware/computer-supply.md` | How to feed the computer and test its supply | `data/hardware/power-measurements.yaml`, `data/problems.yaml`, `data/hazards.yaml` | 15 records |
| `hardware/wiring.md` | Every cable of the robot and where its two ends go | `data/hardware/connections.yaml`, `data/hazards.yaml` | 40 records |
| `hardware/control-board.md` | The board that drives the servos | `data/hardware/connectors.yaml`, `data/hardware/pins.yaml`, `data/hardware/controls-and-lights.yaml`, `data/problems.yaml` and others | 97 records |
| `hardware/control-board-microcontroller.md` | Pins, built-in units and debug header of the control board's processor | `data/hardware/mcu-pins.yaml`, `data/hardware/peripherals.yaml`, `data/hardware/pins.yaml`, `data/hazards.yaml` | 48 records |
| `hardware/computer.md` | The Jetson Nano module and the carrier board under it | `data/hardware/connectors.yaml`, `data/hardware/bus-devices.yaml`, `data/problems.yaml`, `data/hardware/chips.yaml` and others | 88 records |
| `hardware/computer-under-another-system.md` | What a system of your own must set on the computer |  | text |
| `hardware/expansion-board.md` | The board on the computer's 40-pin header | `data/hardware/controls-and-lights.yaml`, `data/hardware/connectors.yaml`, `data/hardware/pins.yaml`, `data/problems.yaml` and others | 32 records |
| `hardware/display-and-controls.md` | What the robot shows, how it beeps, and what each button and stick does | `data/hardware/controls-and-lights.yaml`, `data/hazards.yaml`, `data/components.yaml` | 24 records |
| `hardware/buses-and-registers.md` | Every address on every data bus, and the registers in use | `data/hardware/buses.yaml`, `data/hardware/registers.yaml`, `data/hardware/bus-devices.yaml`, `data/hazards.yaml` | 54 records |
| `hardware/servos.md` | The 24 serial bus servos | `data/hardware/servos.yaml`, `data/hardware/servo-models.yaml`, `data/hardware/connectors.yaml`, `data/problems.yaml` and others | 47 records |
| `hardware/servos-at-work.md` | How closely the servos follow their targets, and how warm they get | `data/hardware/servo-measurements.yaml`, `data/hazards.yaml` | 20 records |
| `hardware/mechanical.md` | The robot's body, legs and arm | `data/hardware/joints.yaml`, `data/hardware/sensors.yaml`, `data/problems.yaml`, `data/hardware/part-dimensions.yaml` and others | 89 records |
| `hardware/sensors.md` | Every sensor on the robot, also those inside other parts | `data/hardware/servo-measurements.yaml`, `data/hardware/sensor-streams.yaml`, `data/hardware/sensors.yaml`, `data/hardware/sensor-specifications.yaml` and others | 82 records |
| `hardware/lidar.md` | The scanner that measures distances all around the robot in one plane | `data/hardware/pins.yaml`, `data/api/parameters.yaml`, `data/problems.yaml`, `data/hardware/sensor-specifications.yaml` and others | 93 records |
| `hardware/depth-camera.md` | The color and depth camera on the arm | `data/hardware/sensor-streams.yaml`, `data/hardware/sensor-specifications.yaml`, `data/hardware/pins.yaml`, `data/problems.yaml` and others | 121 records |
| `hardware/imu.md` | The inertial sensor that measures turning and acceleration | `data/hardware/sensors.yaml`, `data/hardware/sensor-specifications.yaml`, `data/hardware/sensor-settings.yaml`, `data/problems.yaml` and others | 68 records |
| `hardware/sound.md` | The microphones and loudspeakers of the kits | `data/hardware/sensor-streams.yaml`, `data/hardware/sensors.yaml`, `data/software/settings.yaml`, `data/problems.yaml` and others | 30 records |
| `api/control-layers.md` | The layers at which a program can command the robot | `data/api/topics.yaml`, `data/api/nodes.yaml`, `data/hazards.yaml` | 88 records |
| `api/ros2-basics.md` | How to reach ROS 2 on this robot from the robot itself or another computer | `data/software/settings.yaml`, `data/hazards.yaml` | 10 records |
| `api/walking.md` | How to make the robot walk, turn, stop and take a stance | `data/api/message-fields.yaml`, `data/hardware/specifications.yaml`, `data/api/stored-motions.yaml`, `data/problems.yaml` and others | 81 records |
| `api/servo-control.md` | How to command and read servos through the maker's ROS 2 interface | `data/api/message-fields.yaml`, `data/api/topics.yaml`, `data/problems.yaml`, `data/api/services.yaml` and others | 76 records |
| `api/manipulator.md` | How to move the arm and its gripper from a program | `data/hardware/servos.yaml`, `data/hardware/servo-measurements.yaml`, `data/problems.yaml`, `data/api/services.yaml` and others | 70 records |
| `api/stored-motions.md` | Which ready-made motions, poses and stances the robot can play by name | `data/api/stored-motions.yaml`, `data/hazards.yaml` | 77 records |
| `api/sensor-interfaces.md` | How to read the robot's sensors from a program | `data/problems.yaml`, `data/api/topics.yaml`, `data/api/message-fields.yaml`, `data/api/services.yaml` and others | 101 records |
| `api/using-display-and-controls.md` | Write a text, beep, blink a light, read the buttons and the gamepad | `data/api/message-fields.yaml`, `data/problems.yaml`, `data/hazards.yaml` | 39 records |
| `api/maker-applications.md` | Which ready-made programs the maker supplies | `data/api/applications.yaml`, `data/problems.yaml`, `data/api/services.yaml`, `data/api/parameters.yaml` and others | 151 records |
| `api/python-libraries.md` | Which of the maker's Python libraries a program can import | `data/api/python-libraries.yaml`, `data/hazards.yaml` | 147 records |
| `api/python-call-reference.md` | Every call of the maker's Python libraries, one entry each | `data/api/python-libraries.yaml`, `data/hazards.yaml` | 104 records |
| `api/control-board-serial-protocol.md` | The packets between the computer and the control board | `data/hardware/buses.yaml`, `data/api/packet-fields.yaml`, `data/api/control-board-commands.yaml`, `data/problems.yaml` and others | 205 records |
| `api/control-board-reports.md` | What the control board tells the computer without being asked | `data/api/control-board-commands.yaml`, `data/api/packet-fields.yaml`, `data/hazards.yaml` | 14 records |
| `api/servo-bus-protocol.md` | The packets between the control board and the serial bus servos | `data/hardware/buses.yaml`, `data/api/packet-fields.yaml`, `data/api/servo-bus-commands.yaml`, `data/problems.yaml` and others | 77 records |
| `api/lidar-serial-protocol.md` | The packets the lidar sends | `data/hardware/buses.yaml`, `data/api/packet-fields.yaml` | 10 records |
| `api/network-services.md` | How a program or a person uses what the robot offers over the network | `data/api/parameters.yaml`, `data/hazards.yaml` | 19 records |
| `api/ros2-topics.md` | The ROS 2 topics of the robot | `data/api/topics.yaml`, `data/hazards.yaml` | 85 records |
| `api/ros2-services.md` | Every service and action a program can call on the robot | `data/api/services.yaml`, `data/api/actions.yaml`, `data/problems.yaml`, `data/hazards.yaml` | 149 records |
| `api/ros2-message-types.md` | The message, service and action types the robot uses | `data/api/message-types.yaml`, `data/api/message-fields.yaml`, `data/hazards.yaml` | 332 records |
| `api/ros2-nodes.md` | Every ROS 2 node on the robot | `data/api/nodes.yaml`, `data/hazards.yaml` | 122 records |
| `api/ros2-parameters.md` | The settings of the robot's ROS 2 nodes | `data/api/parameters.yaml`, `data/hazards.yaml` | 341 records |
| `api/ros2-launch-files.md` | The launch files of the maker's workspace | `data/api/launch-files.yaml`, `data/problems.yaml`, `data/api/nodes.yaml`, `data/hazards.yaml` | 230 records |
| `software/software-stack.md` | All of the robot's software on one page | `data/software/system-packages.yaml`, `data/components.yaml` | 67 records |
| `software/storage-and-boot.md` | The computer's memory devices and what is stored where | `data/software/storage.yaml`, `data/problems.yaml`, `data/hazards.yaml`, `data/components.yaml` | 28 records |
| `software/operating-system.md` | The computer's own operating system | `data/software/system-packages.yaml`, `data/problems.yaml`, `data/components.yaml` | 30 records |
| `software/startup.md` | What happens between switching the robot on and all of its programs running | `data/software/startup-steps.yaml`, `data/problems.yaml`, `data/hazards.yaml` | 22 records |
| `software/systemd-services.md` | The background services on the computer | `data/software/systemd-units.yaml`, `data/hazards.yaml` | 36 records |
| `software/container.md` | The Docker container in which ROS 2 and all of the robot's programs run | `data/software/containers.yaml`, `data/problems.yaml`, `data/components.yaml` | 6 records |
| `software/scripts.md` | The scripts that run on the computer (Ubuntu) and in the container | `data/software/scripts.yaml`, `data/problems.yaml`, `data/hazards.yaml` | 33 records |
| `software/ros2-workspace.md` | The maker's ROS 2 packages and those from others | `data/software/ros-packages.yaml`, `data/software/closed-libraries.yaml`, `data/problems.yaml`, `data/hazards.yaml` and others | 83 records |
| `software/control-board-firmware.md` | The program inside the control board | `data/hazards.yaml`, `data/components.yaml` | 6 records |
| `software/network.md` | How to reach the robot over Wi-Fi or by cable | `data/software/ports.yaml`, `data/software/settings.yaml` | 8 records |
| `software/operations.md` | How to stop, start, shut down, back up and restore the robot | `data/problems.yaml`, `data/hazards.yaml` | 5 records |
| `software/configuration.md` | The files, switches and variables that set the robot up | `data/software/settings.yaml`, `data/software/device-names.yaml`, `data/problems.yaml`, `data/hazards.yaml` | 88 records |
| `software/accounts-and-security.md` | How to protect the robot | `data/api/applications.yaml`, `data/software/accounts.yaml`, `data/software/weaknesses.yaml` | 12 records |
| `rebuild/rebuild-overview.md` | What you buy, make and write to build the robot again | `data/hazards.yaml` | 2 records |
| `rebuild/bill-of-materials.md` | Everything one robot needs, with type, number and what a replacement must keep | `data/hardware/bill-of-materials.yaml`, `data/hazards.yaml` | 47 records |
| `rebuild/commissioning-joints.md` | What each joint must do when it first moves | `data/hardware/servos.yaml`, `data/hardware/joints.yaml`, `data/hazards.yaml` | 49 records |
| `rebuild/commissioning.md` | The first power-on of a robot made from parts, step by step | `data/hazards.yaml` | 10 records |
| `rebuild/commissioning-container.md` | The order in which the container gets its content |  | text |
| `rebuild/acceptance-tests.md` | Tests that tell a faithful copy from a faulty one | `data/hazards.yaml` | 8 records |
| `rebuild/frame-and-legs.md` | How to make body, legs, arm and gripper again | `data/hardware/joints.yaml` | 14 records |
| `rebuild/frame-body-parts.md` | Drawings and hole lists of every plate of the body | `data/hardware/frame-parts.yaml`, `data/hardware/frame-holes.yaml` | 96 records |
| `rebuild/frame-leg-parts.md` | Drawings and hole lists of the seven sheet parts of a leg | `data/hardware/frame-parts.yaml`, `data/hardware/frame-holes.yaml` | 44 records |
| `rebuild/frame-arm-parts.md` | Drawings and hole lists of every sheet part of the arm and the gripper | `data/hardware/frame-parts.yaml`, `data/hardware/frame-holes.yaml` | 78 records |
| `rebuild/frame-faces-and-blanks.md` | Planes, bend radii and blank sizes of every sheet part | `data/hardware/frame-faces.yaml` | 38 records |
| `rebuild/frame-screws-and-fits.md` | What to change in the drawings before you cut, and how the parts are joined |  | text |
| `rebuild/control-board-circuit.md` | How to make the control board again | `data/hardware/control-board-places.yaml`, `data/hazards.yaml` | 30 records |
| `rebuild/control-board-nets-and-parts.md` | The complete lists behind the control board's circuit | `data/hardware/control-board-nets.yaml`, `data/hardware/control-board-parts.yaml`, `data/hardware/control-board-copy-changes.yaml`, `data/hardware/control-board-places.yaml` | 290 records |
| `rebuild/lidar-and-camera-integration.md` | Which lidar and camera to buy, how to fit, wire and start them | `data/hazards.yaml` | 1 record |
| `rebuild/lidar-and-camera-lidar-driver.md` | How to write the lidar's driver again |  | text |
| `rebuild/lidar-and-camera-camera-driver.md` | How to write the depth camera's driver again |  | text |
| `rebuild/servo-setup.md` | How to turn 24 new servos into the servos of this robot | `data/hardware/servo-models.yaml`, `data/hardware/part-dimensions.yaml`, `data/hardware/servos.yaml`, `data/hazards.yaml` | 40 records |
| `rebuild/servo-behavior-and-adapter.md` | How a servo acts on commands, limits and faults, and how to reach it alone | `data/hardware/servo-measurements.yaml`, `data/hazards.yaml` | 22 records |
| `rebuild/small-devices-integration.md` | Buy, make, mount and connect the small devices | `data/hazards.yaml` | 4 records |
| `rebuild/voice-devices.md` | Buy or replace, mount and connect the voice box or the microphone array | `data/hazards.yaml` | 2 records |
| `rebuild/wiring-harness.md` | Make and lay every cable of the robot | `data/hardware/connections.yaml`, `data/hazards.yaml` | 39 records |
| `rebuild/wiring-harness-tests.md` | Prove each doubtful contact, then test the whole harness | `data/hazards.yaml` | 4 records |
| `rebuild/wiring-harness-current-limits.md` | What plugs, cables, fuse and battery can bear | `data/hazards.yaml` | 1 record |
| `rebuild/control-board-firmware-design.md` | Write the control board's program anew | `data/hazards.yaml` | 2 records |
| `rebuild/control-board-firmware-devices.md` | How to write the firmware's jobs for the small devices |  | text |
| `rebuild/computer-system-image.md` | Turn NVIDIA's stock files into the robot's computer system | `data/hazards.yaml` | 1 record |
| `rebuild/computer-system-packages.md` | What is installed on the computer beyond NVIDIA's image |  | text |
| `rebuild/computer-system-services-and-files.md` | Services, device names and home folder of the computer |  | text |
| `rebuild/start-up-chain.md` | Every unit and script between the kernel and a robot that stands ready | `data/hazards.yaml` | 2 records |
| `rebuild/start-up-chain-first-start.md` | Making the system partition fill a freshly written memory card | `data/hazards.yaml` | 1 record |
| `rebuild/ros-setup.md` | The ROS 2 environment every program of the robot runs in | `data/api/graph-ends.yaml` | 214 records |
| `rebuild/ros-setup-delivery.md` | How each message is delivered | `data/hazards.yaml` | 1 record |
| `rebuild/ros-setup-processes.md` | Which program holds which nodes, and who waits for whom | `data/hazards.yaml` | 1 record |
| `rebuild/interface-definitions.md` | Every message and service type the maker defines | `data/api/interface-fields.yaml`, `data/hazards.yaml` | 328 records |
| `rebuild/third-party-software.md` | Software of others that the maker built from source or changed | `data/software/ros-packages.yaml` | 25 records |
| `rebuild/third-party-software-tools.md` | The rest of the source of others on the robot |  | text |
| `rebuild/software-without-source.md` | Every part of the robot's software that exists only compiled or trained | `data/software/closed-libraries.yaml` | 26 records |
| `rebuild/speech-package.md` | How to write the compiled Python package speech again |  | text |
| `rebuild/depth-camera-library.md` | How to replace the compiled library of the depth camera |  | text |
| `rebuild/helper-scripts.md` | How to write the maker's small scripts and set-up files again | `data/hazards.yaml` | 2 records |
| `rebuild/helper-scripts-spare-files.md` | The maker's helper files that no program of the robot calls | `data/hazards.yaml` | 1 record |
| `rebuild/settings-and-calibration.md` | Every stored setting and every calibration of the robot | `data/software/settings.yaml`, `data/software/stored-values.yaml`, `data/hazards.yaml` | 42 records |
| `rebuild/file-formats.md` | The form of every file that the robot's programs read or write | `data/problems.yaml`, `data/hazards.yaml` | 3 records |
| `rebuild/camera-calibrations.md` | The numbers that let programs see and grip | `data/software/color-limits.yaml`, `data/software/stored-values.yaml`, `data/hazards.yaml` | 39 records |
| `rebuild/desktop-tools.md` | How to write the maker's five window programs again | `data/problems.yaml`, `data/hazards.yaml` | 5 records |
| `rebuild/desktop-tools-camera-programs.md` | How to write the two window programs that show the camera again |  | text |
| `rebuild/desktop-tools-servo-tool.md` | How to write the window program that sets up one servo again | `data/hazards.yaml` | 1 record |
| `rebuild/settings-and-calibration-programs-by-hand.md` | What launch files hand to the programs outside the normal start | `data/hazards.yaml` | 1 record |
| `rebuild/settings-and-calibration-tests.md` | How to prove that your settings files equal the robot's |  | text |
| `rebuild/launch-tree.md` | Every launch file from power-on downwards | `data/hazards.yaml` | 1 record |
| `rebuild/board-driver-program.md` | How to write the program that links ROS to the control board | `data/problems.yaml`, `data/hazards.yaml` | 8 records |
| `rebuild/board-driver-library.md` | How to write the Python library that speaks to the control board | `data/hazards.yaml` | 3 records |
| `rebuild/board-driver-tests.md` | How to check a copy of the board driver without a robot | `data/hazards.yaml` | 2 records |
| `rebuild/servo-program.md` | How to write the program that moves all 24 servos | `data/problems.yaml` | 3 records |
| `rebuild/servo-program-trajectory-actions.md` | How the servo program plays a list of timed points |  | text |
| `rebuild/walking-program.md` | How to write the program that makes the robot walk | `data/api/graph-ends.yaml` | 15 records |
| `rebuild/walking-program-leg-geometry.md` | How to write the leg calculation |  | text |
| `rebuild/walking-program-gaits.md` | How to write the foot paths | `data/hazards.yaml` | 1 record |
| `rebuild/walking-program-commands.md` | How to write what each message to the walking program does, step by step | `data/hazards.yaml` | 3 records |
| `rebuild/stored-motion-files.md` | How to write the stored motions and the program that plays them | `data/api/stored-motions.yaml`, `data/problems.yaml`, `data/hazards.yaml` | 64 records |
| `rebuild/stored-motion-files-public-and-described.md` | How to get sixteen more of the stored motions | `data/hazards.yaml` | 2 records |
| `rebuild/manipulator-kinematics-program.md` | How to write the program that calculates arm positions |  | text |
| `rebuild/manipulator-kinematics-program-tests.md` | How to check a copy of the arm calculation |  | text |
| `rebuild/gamepad-and-keyboard-programs.md` | How to write the two programs that drive the robot by hand | `data/problems.yaml`, `data/hazards.yaml` | 5 records |
| `rebuild/robot-description.md` | How to write the robot's model file again | `data/hardware/model-joints.yaml`, `data/hardware/model-links.yaml` | 101 records |
| `rebuild/launch-tree-views.md` | How to write the launch files that show the robot on a screen |  | text |
| `rebuild/mapping-and-navigation-setup.md` | How to make the packages slam and navigation again | `data/api/launch-files.yaml`, `data/api/mapping-and-navigation-settings.yaml`, `data/problems.yaml`, `data/hazards.yaml` | 425 records |
| `rebuild/mapping-and-navigation-maps-and-views.md` | The files that mapping leaves behind and a person looks at | `data/hazards.yaml` | 2 records |
| `rebuild/mapping-and-navigation-tests.md` | What a copy of the mapping and navigation files repairs, and how to test it | `data/hazards.yaml` | 1 record |
| `rebuild/maker-libraries.md` | How to write the small Python modules that many of the robot's programs import | `data/problems.yaml`, `data/hazards.yaml` | 2 records |
| `rebuild/maker-libraries-tests.md` | How to check a copy of the shared Python modules without a robot |  | text |
| `rebuild/phone-app-and-pc-program.md` | How to replace the two programs that drive the robot from outside | `data/hazards.yaml` | 4 records |
| `rebuild/app-programs-launch-files.md` | How the mode programs are packed and started | `data/hazards.yaml` | 1 record |
| `rebuild/app-programs-lidar-line-tracking.md` | How to write the frame of the app's modes, and the lidar and balancing modes | `data/problems.yaml`, `data/hazards.yaml` | 4 records |
| `rebuild/app-programs-line-and-object.md` | How to write the two modes that steer by a color in the camera picture | `data/problems.yaml`, `data/hazards.yaml` | 5 records |
| `rebuild/app-programs-kick-gestures-actions.md` | How to write the app programs for ball kicking, hand signs and hand paths | `data/api/graph-ends.yaml`, `data/problems.yaml`, `data/hazards.yaml` | 46 records |
| `rebuild/app-programs-kick-gestures-tests.md` | How to check a copy of the kick and hand sign programs | `data/hazards.yaml` | 1 record |
| `rebuild/app-programs-dances.md` | How to write the program that plays the three dances | `data/api/graph-ends.yaml`, `data/problems.yaml`, `data/hazards.yaml` | 6 records |
| `rebuild/maker-libraries-picture-helpers.md` | How to write the modules that single examples import | `data/problems.yaml` | 1 record |
| `rebuild/maker-libraries-voice-helpers.md` | How to write the modules behind the voice programs | `data/hazards.yaml` | 1 record |
| `rebuild/example-programs-body-and-vision.md` | How to write the package example and its walking and posture lessons | `data/api/parameters.yaml`, `data/problems.yaml`, `data/hazards.yaml` | 7 records |
| `rebuild/example-programs-camera-pictures.md` | How to write the maker's examples for colors, printed tags and tracking | `data/api/topics.yaml`, `data/api/message-fields.yaml`, `data/api/services.yaml`, `data/api/parameters.yaml` and others | 67 records |
| `rebuild/example-programs-camera-pictures-tests.md` | How to check a copy of the nine camera examples | `data/hazards.yaml` | 1 record |
| `rebuild/example-programs-depth-and-detection.md` | How to write the examples that use the depth camera to walk or to grip | `data/api/services.yaml`, `data/hazards.yaml` | 14 records |
| `rebuild/example-programs-shapes-and-volume.md` | How to write the examples that tell balls, boxes and cylinders apart in depth | `data/hazards.yaml` | 1 record |
| `rebuild/example-programs-object-detection.md` | How to write the programs that name things with a trained network | `data/api/services.yaml`, `data/api/topics.yaml`, `data/hazards.yaml` | 14 records |
| `rebuild/example-programs-hands-and-bodies.md` | How to write the five MediaPipe examples | `data/api/services.yaml`, `data/api/topics.yaml`, `data/hazards.yaml` | 6 records |
| `rebuild/example-programs-transport.md` | How to write the examples that fetch and carry a block | `data/hazards.yaml` | 2 records |
| `rebuild/example-programs-transport-picking.md` | How the carrying examples see, approach, grip and put down a block | `data/problems.yaml`, `data/hazards.yaml` | 5 records |
| `rebuild/example-programs-transport-picking-tests.md` | How to check a copy of automatic_pick and intelligent_pick | `data/hazards.yaml` | 2 records |
| `rebuild/example-programs-transport-repairs.md` | Repairs for a copy of the carrying examples | `data/hazards.yaml` | 1 record |
| `rebuild/voice-programs.md` | How to write the programs that walk on spoken orders | `data/api/topics.yaml`, `data/api/services.yaml`, `data/api/parameters.yaml`, `data/problems.yaml` and others | 26 records |
| `rebuild/voice-programs-tests.md` | How to check a copy of the voice programs without a voice unit or a robot |  | text |
| `rebuild/large-model-programs.md` | How to write the three programs behind every spoken dialogue | `data/api/large-model-interfaces.yaml`, `data/problems.yaml`, `data/hazards.yaml` | 25 records |
| `rebuild/large-model-programs-walking-and-seeing.md` | How to write the five spoken examples that walk, follow and look | `data/problems.yaml`, `data/hazards.yaml` | 5 records |
| `rebuild/large-model-programs-places-and-carrying.md` | How to write the spoken programs that walk to places and carry things | `data/api/large-model-interfaces.yaml`, `data/hazards.yaml` | 9 records |
| `rebuild/large-model-programs-the-pick-up-program.md` | How to write automatic_pick | `data/api/large-model-interfaces.yaml`, `data/hazards.yaml` | 22 records |
| `rebuild/large-model-programs-functions-and-demonstrations.md` | How to let a language model call the robot's functions one by one | `data/api/large-model-interfaces.yaml`, `data/hazards.yaml` | 6 records |
| `rebuild/large-model-demonstrations.md` | How to write the 21 small programs that show the package speech |  | text |
| `teardown/teardown-plan.md` | How to take the robot apart and put it back working | `data/hazards.yaml` | 8 records |
| `teardown/teardown-photographs-and-measurements.md` | How to photograph, measure and publish what a teardown shows |  | text |
| `teardown/teardown-record.md` | The log of a teardown, read backward to refit the robot | `data/hardware/fasteners.yaml`, `data/hardware/photographs.yaml`, `data/hazards.yaml` | outline |
| `teardown/refitting-and-first-power-on.md` | Layers 10 to 12 of the teardown | `data/hazards.yaml` | 8 records |
<!-- END GENERATED -->

## How to read a fact

Each record and table row carries `origin` (where the part comes from) and `known_by`
(what the fact rests on). The words are defined in `overview/conventions.md`. What
`known_by` allows:

<!-- BEGIN GENERATED words list=known_by form=may -->
| known_by | What you may do with the value |
| --- | --- |
| `measured` | Use it. |
| `seen` | Use it. |
| `maker-code` | Use it. If it commands motion and was not also run on the robot, say so. |
| `maker-firmware` | Use it for understanding. Confirm on the robot before relying on it. |
| `maker-schematic` | Use it for understanding. Confirm with a meter before wiring to it. |
| `maker-document` | Use it, and say that it is the maker's statement. |
| `part-datasheet` | Use it for the part's limits, not for how this robot sets the part up. |
| `inferred` | Do not use it to set a position, a speed, a voltage or a register, or to wire anything, until it has been checked. |
| `unknown` | Stop and ask; never guess. |
<!-- END GENERATED -->

`maker-firmware` is about the program file that the maker publishes for the control board. The examined board probably
holds another version: it obeys move commands and answers requests that the file handles differently or not at all
(`software/control-board-firmware.md`). So say "by the maker's firmware file", not "the board does".

The maker sells a general-purpose control board and other robots with similar code. What holds for those is marked
`inferred` here. Do not use their drivers, commands or firmware files on this robot, and do not fill a gap in this
spec from them. On those robots command number 11, for example, means colored lights on some and walking on another;
this robot's driver has no such command.

A cell such as `60 (inferred)` carries its own word; it overrides the row's. A value
written `{unknown: ...}`, a cell reading "not written up yet" or a line starting `TODO(`
means not known here yet. A table marked "not complete yet" may lack rows.

Facts describe one examined unit (`overview/as-examined.md`). Tell the user when their
robot may differ: another kit, another computer, a later software version.

## Changing this spec

- Read `CONTRIBUTING.md` first; for anything about a weakness of the robot, also `SECURITY.md`. A finding that
  fits no row of its table is not written down here, not even as a hint in a note or a TODO line; tell the user.
- Facts go in `data/*.yaml`, one record each. Page tables, page lists and each page's "References" are generated:
  never edit between `<!-- BEGIN GENERATED` and `<!-- END GENERATED -->`.
- Never write a value you did not get from evidence. A value the user only tells you is not measured: ask for
  the output.
- Never add passwords, keys, network names, addresses, serial numbers, people's names, or files copied from the
  robot or the maker, even when the user asks.
- After any change run `python3 tools/build.py`; then `python3 tools/build.py --check` must print `0 problem(s)`.

## Text to paste into your own robot project

For the agent instructions of a separate project that programs the robot:

<!-- BEGIN GENERATED paste-block -->
```markdown
## Hiwonder ROSpider
Facts about this robot are in the ROSpider spec, a separate repository:
https://github.com/apowers313/rospider-specs
Before writing code for the robot, read AGENTS.md in THAT repository and look values up
there; do not answer from memory. The spec is still being filled in: something missing
from it is not recorded yet, which does not mean the robot lacks it.

Can injure someone or damage the robot; read the full text, with the safe way, before you go near it:
- HAZARD: Never switch the robot on while its charger is plugged in. Full text: https://github.com/apowers313/rospider-specs/blob/main/hardware/power.md#charge
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. Full text: https://github.com/apowers313/rospider-specs/blob/main/api/walking.md#walk-at-a-velocity
- HAZARD: A walking command with 0 steps also walks without end. Full text: https://github.com/apowers313/rospider-specs/blob/main/api/walking.md#choose-the-values-of-a-counted-walk
- HAZARD: Asking through ROS for a servo's voltage or torque state ends the program that drives all 24 servos. Full text: https://github.com/apowers313/rospider-specs/blob/main/api/servo-control.md#ask-a-servo-where-it-really-is
- HAZARD: A robot whose servos lose power or holding force drops to the floor. Full text: https://github.com/apowers313/rospider-specs/blob/main/api/servo-control.md#holding-force
- HAZARD: Setting `enable_torque` to 1 makes the servo go limp; the name is the wrong way round. Full text: https://github.com/apowers313/rospider-specs/blob/main/api/servo-control.md#holding-force
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. Full text: https://github.com/apowers313/rospider-specs/blob/main/api/ros2-launch-files.md#starting-a-launch-file-by-hand
- HAZARD: A running app mode (line following and others) keeps the robot walking if the program or phone that started it disappears. Full text: https://github.com/apowers313/rospider-specs/blob/main/api/maker-applications.md#start-and-leave-a-mode
- HAZARD: Never plug the 12.6 V battery charger into the round supply socket of the computer; that input is made for 5 V. Full text: https://github.com/apowers313/rospider-specs/blob/main/hardware/power.md#charge
- HAZARD: A shorted, damaged, overcharged or wrongly charged lithium battery pack can catch fire. Full text: https://github.com/apowers313/rospider-specs/blob/main/hardware/power.md#charge
- HAZARD: A program that writes a card image or changes a partition erases whatever disk you name, also the one your PC runs from. Full text: https://github.com/apowers313/rospider-specs/blob/main/rebuild/computer-system-image.md#write-the-card
```
<!-- END GENERATED -->
