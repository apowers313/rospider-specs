<!--
title: "Helper scripts: files the robot works without"
description: "The maker's helper files that no program of the robot calls -- the USB sound script, the list of commands, the starters for a robot without a container, and two scripts not to run."
part: rebuild
status: draft
order: 39
group: The computer and its software base
-->
# Helper scripts: files the robot works without

Some of the maker's small files serve a person, or another robot, and not this robot's programs. One chooses a USB sound device, and one is a list of commands to copy from. Two are starters for a robot without a Docker container, and two belong to the maker's own work on the system. They lie in the container beside the
[helper scripts](helper-scripts.md) that matter. A rebuild is complete without them, so read this page only if you want the sound script or the list of commands, or if you wonder what a file is for. Do not run the ones that you find on a robot without reading their section first.

This page rests on the files, read on the examined robot and not run. Not all of them were read, and what is said about those is marked. Read first: [helper scripts](helper-scripts.md#how-the-scripts-work-together), which explains the container and the stop script.

## How a command from the list reaches the robot

You open the file `command` in the container and look for the heading of what you want to try. Under it stand the lines to type. You first copy the line that ends the robot's programs, `~/.stop_ros.sh`, and then the line that starts the example, usually a `ros2 launch`. That starts a launch file, a list of ROS 2 programs that start together. Nothing reads the file for you, so it can hold lines that no
longer work, and two of them do not.

The other files are not joined to this path, or to each other. The sound script talks only to the sound service of the desktop, and the rest should stay where they are.

How this is known: the files read in the container.

## The sound device script

This is the one script here that you may want to write. `/home/ubuntu/ros2_ws/.set_default_device.sh` chooses a USB sound device for PulseAudio, the sound service of the desktop session, so that programs play to it and record from it. Nothing calls it: you run it by hand. It is a zsh script that uses `pactl`, PulseAudio's command, from the package `pulseaudio-utils` (15.99.1 in the container).

1. Set `XDG_RUNTIME_DIR` to `/run/user/` and the account's number, and `PULSE_SERVER` to `unix:` and `pulse/native` in that folder.
2. Go through the output of `pactl list sinks`. For each output keep the name that begins with `alsa_output` and the text of its section. The first one in whose text, in small letters, `usb` is followed later by `audio device` is the choice.
3. If one was found, print `set output: <name>`, make it the default (`pactl set-default-sink`), set its volume to 80 percent (`pactl set-sink-volume`) and print `set volume: 80%`. Otherwise print `cannot find output device`.
4. Go through `pactl list short sources`, without names that contain `.monitor`. The first name with `XFM-DP` is the choice. Without one, take the first name that holds `usb` and later `audio`, in any case.
5. If one was found, print `set input: <name>` and make it the default (`pactl set-default-source`). Otherwise print `cannot find input device`.

The second test of step 4 is given here as a copy should do it. In the original it is written with a mark for "ignore case" that awk does not know, and in effect it accepts the first name that holds the digit 0. Names of PulseAudio inputs nearly always hold one, so the first input is taken. The maker meant `usb`, later followed by `audio device`, in any case. That would not work either, because PulseAudio writes `_` instead of blanks in its names.

You can check the two choices of your copy without any sound device, by feeding them made-up lists. Only the first row tells a repaired copy from the original:

| Test | Expected result |
|---|---|
| Inputs `alsa_input.platform-sound-0` and `alsa_input.usb-X_USB_Audio_Device-00.mono` | the second; the original takes the first |
| Inputs `alsa_input.usb-X_USB_Audio_Device-00.mono` and `alsa_input.usb-Y_XFM-DP-00.mono` | the second, although the first is a USB device too |
| Two outputs, of which only the second has `USB Audio Device` in its description | the second |
| One output `alsa_output.usb-Z` with the description `USB Speaker` | none: `cannot find output device` |

How this is known: the script read in the container and not run there; no USB sound device was connected. The results in the table, and the test with the digit 0, come from its two choices run off the robot with made-up lists.

## The command file

`/home/ubuntu/ros2_ws/command` is the maker's crib sheet: a text file with the commands of the manual under Chinese headings. Never run it as a script, because its lines would start one program after the other, most of which move the robot. The same holds for a single line that you copy from it:

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

To rebuild the file, write down the build commands and the start commands of [the maker's applications](../api/maker-applications.md) in the order of the table. Leave out two entries that do not work on the robot: `competition.launch.py`, and `intelligent_kick.launch.py` in the package `example` (the program is in the package `app`). Word the headings as you like, because no program reads the file. The original's 9577 bytes are more than yours will have: it writes each line out in full, repeats whole groups, and holds a few lines that are switched off, among them a map saver call for a second robot and a test message for the voice programs.

<details>
<summary>The entries of the command file, heading by heading</summary>

| Heading, translated | What stands there |
|---|---|
| Stop, build | `~/.stop_ros.sh`; in `~/ros2_ws`: `colcon build --event-handlers console_direct+ --cmake-args -DCMAKE_BUILD_TYPE=Release --symlink-install`, and the same with `--packages-select <package>` |
| Look at sensors | `depth_camera.launch.py` and `rviz2`; `lidar_view.launch.py`; `imu_view.launch.py` (all package `peripherals`) |
| Calibrate the motion sensor | `ros2 launch ros_robot_controller ros_robot_controller.launch.py`; `ros2 run imu_calib do_calib --ros-args -r imu:=/ros_robot_controller/imu_raw --param output_file:=/home/ubuntu/ros2_ws/src/peripherals/config/imu_calib.yaml` |
| App modes | `ros2 launch app <file> debug:=true` for `self_balancing_node.launch.py` (alone), and for the five files named below, each with its service calls |
| Walking and body examples | `ros2 launch example <name>.launch.py` for `forward_and_rorate`, `left_and_right`, `diagonally`, `speed_control`, `broken_line_walk`, `square_walk`, `oled`; `body_ik`, `height_adjustment`, `posture_adjustment`, `body_wave`, `body_circle`; self balancing once more |
| Mapping | package `slam`: `slam.launch.py`, `rviz_slam.launch.py`; `ros2 launch peripherals teleop_key_control.launch.py`; the map saver, as below; then `rtabmap_slam.launch.py`, `rviz_rtabmap.launch.py` and the keyboard again |
| Navigation | package `navigation`: `rviz_navigation.launch.py`, `navigation.launch.py map:=<name>`; `rtabmap_navigation.launch.py`, `rviz_rtabmap_navigation.launch.py` |
| Vision examples | `ros2 launch example <name>.launch.py` for `color_recognition_node`, `apriltag_recognition`, `ar`, `color_position`, object tracking of `app` once more, `apriltag_position`, `apriltag_track`, line following of `app` once more, `kcf` |
| Vision with neural networks | `yolo_detect` with `model_name:=` `best_garbage_11` or `best_garbage_26`; `garbage_classification` with `yolo:=` `yolo11` or `yolo26`; `finger_trajectory`, `hand_detect`, `hand_gesture`, `face_track`, `pose_control` |
| Depth camera examples | `track_and_grab`, `prevent_falling`, `cross_bridge`, `color_track_node`, `intelligent_kick`, `object_classification`, `object_volume_measurement` |
| Transport | `automatic_pick.launch.py debug:=pick` or `debug:=place`, its services `/automatic_pick/pick` and `/automatic_pick/place`; `navigation_transport.launch.py map:=map_01` |
| Voice, model, tools | `voice_control_move.launch.py`; `rospider_description display.launch.py`; the four tools `lab_tool`, `collect_picture`, `servo_tool`, `actionset_editor` with `python3` |
| Large models, online | `ros2 launch large_models_examples <name>.launch.py` for the names below |
| Large models, offline | `llm_control_move`, `llm_color_track`, `llm_visual_patrol` |
| Competition | `competition.launch.py` of the package `competition`, which is not on the robot, and five calls of type `std_srvs/srv/Trigger`: `/narrow_slit_traversal/enter`, `/cross_bridge/enter`, `/automatic_pick/pick`, `/automatic_pick/place`, `/automatic_pick/is_up_steps` |

Three rows need more room:

- The five app modes with service calls are `lidar_node.launch.py`, `intelligent_kick_node.launch.py`, `object_tracking_node.launch.py`, `line_following_node.launch.py` and `hand_gesture.launch.py`. After each stand the calls `ros2 service call /<node>/enter std_srvs/srv/Trigger {}` and `/<node>/set_running std_srvs/srv/SetBool "{data: True}"`, with the node names `lidar_app`, `intelligent_kick`, `object_tracking`, `line_following`, `hand_gesture`. For `lidar_app` the second call is of type `interfaces/srv/SetInt64` and stands there three times, with 1 (avoid), 2 (follow) and 3 (guard). Between the two calls of kick, tracking and line stands a remark to click on the color in the picture.
- The map saver is `cd ~/ros2_ws/src/slam/maps && ros2 run nav2_map_server map_saver_cli -f "map_01" --ros-args -p map_subscribe_transient_local:=true`.
- The online examples with large models are, in this order, `llm_control_move`, `llm_color_track`, `llm_visual_patrol`, `vllm_with_camera`, `vllm_track`, `vllm_navigation` with `map:=map_01`, `automatic_pick` with `debug:=pick` or `debug:=place`, `vllm_navigation_transport` with `map:=map_01`, and `llm_control_progress`, plain and with `function:=navigation`.

</details>

How this is known: read in the container; which launch files exist was measured on 2026-12-29.

## The starters for a robot without a container

The workspace, the folder `/home/ubuntu/ros2_ws` with the maker's packages, holds a second pair of starters for mapping and navigation: `src/bringup/scripts/slam.sh` and `navigation.sh`. They are for a robot whose ROS 2 runs on the computer itself, so they do not work here. They stop `start_app_node.service`, the service that starts the robot's programs, where this robot's [SLAM starter](helper-scripts.md#the-slam-starter) calls the stop script.

Each tab runs `zsh -c` with one chain of commands that begins with `source $HOME/.zshrc`. The table gives the rest of each chain; a time is a wait.

| Starter, tab | Then |
|---|---|
| SLAM, 1 | `sudo systemctl stop start_app_node.service`, `ros2 launch slam slam.launch.py enable_save:=false` |
| SLAM, 2 | 10 s, `ros2 launch peripherals teleop_key_control.launch.py` |
| SLAM, 3 | 10 s, `rviz2 rviz2 -d /home/ubuntu/ros2_ws/src/slam/rviz/slam_desktop.rviz` |
| SLAM, 4 | 10 s, `ros2 run slam map_save` |
| Navigation, 1 | the same stop, 10 s, `rviz2 rviz2 -d /home/ubuntu/ros2_ws/src/navigation/rviz/navigation_desktop.rviz` |
| Navigation, 2 | `ros2 launch navigation navigation.launch.py map:=map_01`, at once |

Four more files lie in the same folder:

- `slam.desktop` and `navigation.desktop` are the [icons](helper-scripts.md#desktop-icons) of the two, with Terminal `true` and Exec `bash /home/ubuntu/ros2_ws/src/bringup/scripts/slam.sh` or `navigation.sh`, else as on the desktop.
- `start_app_node.service` runs the launch file directly: its ExecStart is `/bin/zsh -c` with one text in single quotes that reads the account's `.zshrc` and then runs `ros2 launch bringup bringup.launch.py`, with a `;` after each of the two commands. The path stands there as `home/ubuntu/.zshrc`, without its first stroke. That works only because systemd starts a unit in the folder `/` when it names no other; write the whole path in yours. Two more lines, `StandardOutput=null` and `StandardError=null`, are switched off with a `#`. It is not the unit for this robot; that one is on [the start-up chain](start-up-chain.md#the-unit-that-starts-the-robots-programs).
- `expand_rootfs.service` is the installed unit of that name with another ExecStart, `/home/ubuntu/ros2_ws/.expand_rootfs.sh`.

How this is known: the maker's code, not tried.

## Scripts a rebuild does not need

The last two scripts change the system itself. Do not run them on a robot. An upgrade of all packages can break the fit between ROS 2 and the maker's compiled packages, and a changed partition table can cost you everything on the card.

| Script in `/home/ubuntu/ros2_ws` | What it does |
|---|---|
| `.update.sh` | `apt-get` `update`, `upgrade`, `autoremove`, `autoclean` and `clean`, each with `-y`, which answers apt's questions with yes; `upgrade` runs only if `update` worked, and `autoclean` and `clean` only if the step before them did (inferred) |
| `.expand_rootfs.sh` | not read; by its name an older edition of the [partition script](start-up-chain-first-start.md), which rewrites the partition table |

How this is known: names from the robot. The content of `.update.sh` is that of a file with the same name and size in the maker's [public code for the JetRover](../overview/references.md#maker-jetrover-code-ros2).

**Next:** [helper scripts](helper-scripts.md) for the files that a rebuilt robot does need, or [the maker's applications](../api/maker-applications.md) for what the programs in the command file do.

## Open questions

Nothing here stops a rebuild. The files that were not read are not used by the robot, or are only tools for training a detector.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Scripts a rebuild does not need:** print `.update.sh` and `.expand_rootfs.sh` in `/home/ubuntu/ros2_ws` and compare them with this page.
- TODO(robot-on): Read the Python programs in `/home/ubuntu/third_party_ros2/data` (among them `converter_obb.py`, `create_folders.py`, `dota_to_txt.py`, `roxml_to_dota.py`, `split_data.py`, `trans_xml.py`, `xml2yolo.py`) and `/home/ubuntu/third_party_ros2/yolo` (`detect.py`, `detect_openvino.py`, `video_detect.py`, `xml2yolo.py`, `xml2yolo_obb.py`, `train.py`, `export.py`) in the container and record their arguments, inputs and outputs. Only their names are recorded; no program of the robot starts them.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
- [JetRover code, ROS 2](https://github.com/Hiwonder/JetRover/tree/Jetson_nano_ros2) ([details](../overview/references.md#maker-jetrover-code-ros2))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
