<!--
title: Settings of programs started by hand
description: "What launch files hand to the programs outside the normal start -- the parameters of the examples, the voice and language model programs and mapping in one place, the node name of each, and a way to check yours."
part: rebuild
status: draft
order: 45
group: Settings, files and tools
-->
# Settings of programs started by hand

Most of the maker's programs do not run after power-on: the camera examples, the spoken programs, mapping and navigation. You start each with a launch file, a script that starts programs and hands them their *parameters*, which are named settings. Most of these programs have no values of their own. So a parameter that your launch file forgets is missing in the program, and the program ends or does nothing. This page gathers those parameters, because each stands on the page of its program and nowhere side by side.

This page rests on the maker's launch files and programs on the examined robot, read and not run. None of these programs was running when the robot printed its parameters, so no value here was measured.

Read first: [settings and calibration](settings-and-calibration.md), which has the form of a settings file and the rule which value wins.

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

## How a launch argument becomes a parameter

Follow the color for `track_and_grab`, an example that grips a colored thing. You type `ros2 launch example track_and_grab.launch.py color:=blue`. The word `color` is an *argument* of the launch file, with `red` as its default. The launch file hands the value to the program as the parameter `color`. The program reads it once, at its start, and looks for blue.

Three things follow for a rebuild:

- **An argument and a parameter are two things.** Most have the same name, but not all: the detector's argument `model_name` arrives as the parameter `model`. Tables below give the parameter.
- **Some launch files fix a parameter** and offer no argument for it. You change it only in the file.
- **The type is made from the text.** `debug:=true` arrives as a truth value and `debug:=pick` as text. `place_position:=[1,1,0,0,0]` arrives as whole numbers, which the program cannot use, so write `1.0`.

How this is known: Hiwonder's code; the rule for types from the source of [launch_ros](../overview/references.md#ros2-launch-ros-source).

## Look up a program by its node name

Before you compare parameters you must find the program among the running nodes. A node is a program as ROS 2 knows it. Most programs started by hand carry the name of their command, such as `track_and_grab` and `/track_and_grab`. The table has all of the maker's programs that do not; every other one follows the pattern:

| Command | Node name | So it is easily taken for |
|---|---|---|
| `apriltag_track` | `/object_tracking` | the mode `object_tracking` of the phone app |
| `apriltag_recognition` | `/apriltag_detect` | -- |
| `face_track` | `/face_tracking` | -- |
| `kcf` | `/kcf_track` | -- |
| `pose_control` | `/pose_control_node` | -- |
| `yolo_node` | `/yolo` | -- |
| `object_volume_measurement` | `/object_classification` | the sorting example |
| `intelligent_pick` | `/automatic_pick` | the other two programs of that name |
| `intelligent_transport` | `/navigation_transport` | the program of that name |
| `llm_visual_patrol` | `/llm_line_following` | -- |
| `llm_control` | `/llm_control_move` | the program of that name |
| `vllm_navigation_transport` | `/vllm_navigation` | the program of that name |
| `wonder_echo_pro_node.py` | `/asr_node` | the program `asr_node.py` for the ring of six microphones |
| `map_save` | `/map_save_node` | -- |

A program that asks for `/automatic_pick/pick` reaches whichever of the three runs, so never run two of them together. Keep the names in a rebuild, because other programs call them: the transport programs ask for `/automatic_pick/pick`, and the waste example for `/yolo/start`.

Two programs get their name from the launch file. Started with `ros2 run`, `yolo_detect_demo` is called `/yolo_node`, and `teleop_key_control` is called `/teleop_control`. The public programs of the next sections also get theirs there: `usb_cam_node_exe` is `/usb_cam`, `rf2o_laser_odometry_node` is `/rf2o_laser_odometry`, and `sync_slam_toolbox_node` is `/slam_toolbox`.

How this is known: Hiwonder's code: the name that every program gives itself, and every launch file that gives another.

## Parameters of the examples

Look up the example, and compare your launch file with the row. A file named in the third column is handed over first, and the values come after it. The value is what the program gets if you type no argument.

| Program of the package `example` | Parameters and values | Settings file | More on |
|---|---|---|---|
| `diagonally` | `direction` 45 | -- | [walking examples](example-programs-body-and-vision.md#parameters-of-the-walking-examples) |
| `speed_control` | `period` 1, `stride` 15 | -- | the same |
| `apriltag_recognition` | `enable_display` true; false when `apriltag_position`, `apriltag_track` or `intelligent_transport` starts it | -- | [camera examples](example-programs-camera-pictures.md#parameters) |
| `apriltag_track` | `target_tag` 1 | -- | the same |
| `ar` | `model` `bicycle` | -- | the same |
| `color_detect` | `enable_display` false, but true from `color_track`; `enable_roi_display` false; `use_depth_cam` true | `config/roi.yaml` | the same |
| `color_position` | `color` `red` | -- | the same |
| `color_track` | `start` true | -- | the same |
| `prevent_falling` | `debug` false | `config/plane_distance.yaml` | [depth examples](example-programs-depth-and-detection.md#launch-files) |
| `cross_bridge` | `debug` false | `config/bridge_plane_distance.yaml` | the same |
| `track_and_grab` | `start` true, `color` `red` | -- | the same |
| `object_classification` | `start` true, `category` `shape`, `debug` false | `config/object_classification_plane_distance.yaml` | the same |
| `object_volume_measurement` | `start` true, `debug` false | the same file; [yours should name](camera-calibrations.md#the-files-and-who-reads-them) `config/object_volume_measurement_plane_distance.yaml` | the same |
| `yolo_node`, by `yolo_detect.launch.py` | `model` `yolo26n`, `conf` 0.8, `task` and `classes` by the model's name, `display` true, `image_topic` `/depth_cam/rgb/image_raw`, `model_size` 320 | -- | [object detection](example-programs-object-detection.md#commands-and-launch-files) |
| `yolo_node`, by `garbage_classification.launch.py` | `model` `best_garbage_26`, `conf` 0.7, `task` `obb`, the twelve waste `classes`, `display` false, `model_size` 320 | -- | the same |
| `yolo_detect_demo` | `start` true, `image_topic` `/depth_cam/rgb/image_raw`, `model_name` `yolo26n`, `conf_threshold` 0.5, `model_size` 320 | -- | the same |
| `garbage_classification` | `start` true, `debug` false, `broadcast` false | `config/garbage_classification_roi.yaml` | the same |
| `automatic_pick` | `debug` false, `broadcast` false, `enable_display` true, `place_without_color` true, `place_position` [1.0, 1.0, 0.0, 0.0, 0.0] | `config/automatic_pick_roi.yaml` | [carrying](example-programs-transport.md#the-launch-files) |
| `intelligent_pick` | the same, but `place_without_color` false | the same file | the same |
| `navigation_transport`, `intelligent_transport` | `map_frame` `map`, `nav_goal` `/nav_goal` | -- | the same |

When one of the two transport files starts the picking program, it changes some values: `enable_display` is then false, and `navigation_transport.launch.py` gives `place_position` [0.2, 0.0, 0.0, 0.0, 0.0]. The other examples get no parameter at all.

One program adds values of its own. `yolo_node` declares what its launch file leaves out: `start` false, so it detects nothing until somebody calls `/yolo/start`, and for the waste example `image_topic` `/depth_cam/rgb/image_raw`.

Some parameters mislead, because launch file and program do not agree:

- **`broadcast` and `place_position` do nothing in `intelligent_pick`.** The launch file hands them over, but the program never reads them. Its places [stand in the program](example-programs-transport-picking.md#places-on-the-map-and-the-tag). `garbage_classification` reads `broadcast` and does nothing with it.
- **`use_depth_cam` does nothing in `color_detect`.** The program decides by the switch `DEPTH_CAMERA_TYPE`.
- **`start` is missing for the picking programs.** All three and `automatic_transport` ask for it, get nothing, and go on, because they never use it.
- **`debug` is missing for the example `hand_gesture`.** The program asks for it and takes the missing value as "no".

How this is known: Hiwonder's code, every launch file of the package on the examined robot.

## Parameters of the voice and language model programs

These programs declare defaults of their own, so most of them also work without a launch file. The table gives what the launch file sets; a value in brackets is the program's own default where it differs.

| Program | Parameters and values | More on |
|---|---|---|
| `awake_node` | `port` `/dev/ring_mic`, `mic_type` `mic6_circle`, `awake_word` `hello hi wonder`, or `xiao3 huan4 xiao3 huan4` for Chinese; `enable_setting` false, but true at power-on | [voice programs](voice-programs.md#topics-services-and-parameters-of-the-package) |
| `asr_node` | `confidence` 18, `seconds_per_order` 15 (3) | the same |
| `voice_control` | `source_path` `/home/ubuntu/ros2_ws/src/xf_mic_asr_offline` (empty). Hand over your own number as well, as the text `appid` | the same; [how to get a number and its speech model](software-without-source.md#getting-iflyteks-library-and-speech-model), or [do without both](software-without-source.md#a-replacement-without-iflytek) |
| `wonder_echo_pro_node`, in place of these three with a WonderEcho Pro | `port` `/dev/ring_mic` | the same |
| `voice_control_move` | started by hand `move` true (false), and `delay` stays at the program's own 0; at power-on `delay` 0, and `move` stays false | the same |
| `vocal_detect` | `awake_method`: the value of `MIC_TYPE` (`xf`); `mic_type` `mic6_circle`, `port` `/dev/ring_mic`, `enable_wakeup` true, `enable_setting` false, `mode` 1; `awake_word` `xiao3 huan4 xiao3 huan4` (`hello hi wonder`) | [listening](large-model-programs.md#its-parameters) |
| `agent_process` | `camera_topic` `/depth_cam/rgb/image_raw` (`depth_cam/rgb/image_raw`); without the first slash also from `vllm_with_camera.launch.py`, which is the same topic | [asking the model](large-model-programs.md#asking-the-model-agent_process) |
| `vllm_with_camera` | `camera_topic` `depth_cam/rgb/image_raw` (`/depth_cam/rgb/image_raw`) | [walking and seeing](large-model-programs-walking-and-seeing.md#launch-files) |
| `vllm_track` | none from the launch file; own: `kp1` 0.1, `kp2` 0.002, `ki1`, `kd1`, `ki2` and `kd2` 0.0, which count at once when changed | [the follower](large-model-programs-walking-and-seeing.md#start-of-the-follower) |
| `llm_control` | `use_depth_cam` true when started by the outer launch file, `transport_debug` `none`; own: `kp1` 0.01, `kp2` 0.002, the other four 0.0 | [functions](large-model-programs-functions-and-demonstrations.md#the-launch-files) |
| `automatic_pick` of `large_models_examples` | `debug` false, `enable_display` true, but false from `navigation_transport.launch.py`; file `config/automatic_pick_roi.yaml` | [picking up](large-model-programs-the-pick-up-program.md#settings-and-start) |
| `automatic_transport` | `debug` false, `enable_display` true, but false from `transport_dietitianl.launch.py`; file `config/automatic_transport_roi.yaml` | written for another robot; [do not start it](large-model-programs-places-and-carrying.md#the-basket-programs-for-another-robot) |
| `navigation_controller` | `map_frame` `map`, `nav_goal` `/nav_goal`; it uses both values fixed and ignores the parameters | [places](large-model-programs-places-and-carrying.md) |

One more parameter shows in a print although no launch file names it. The three picking programs and `automatic_transport` declare `status` with the value `start` themselves. The two of the package `example` write into it how far they are; in the other two it stays `start`.

The app's programs get `debug` false. It is true when `llm_visual_patrol.launch.py` starts `line_following` or `llm_color_track.launch.py` starts `object_tracking`, and then those launch files bring up the robot's base programs too.

How this is known: Hiwonder's code, every launch file of the packages `xf_mic_asr_offline`, `large_models` and `large_models_examples` on the examined robot.

## Parameters of mapping and navigation

These programs are public ones, and their settings fill files of their own. Only the way to them stands here:

| Program | Parameters |
|---|---|
| `rf2o_laser_odometry_node` | eight, [set in the launch file](mapping-and-navigation-setup.md#movement-from-the-lidar-and-the-position-filter) |
| `slam_toolbox` | [`slam.yaml`](mapping-and-navigation-setup.md#settings-of-slam_toolbox) |
| `rgbd_sync` and `rtabmap` | [set in two launch files](mapping-and-navigation-setup.md#rtab-map), 28 for mapping and 20 for navigation |
| the programs of Nav2 | [`nav2_params.yaml` and one file for the path follower](mapping-and-navigation-setup.md#settings-of-nav2) |
| `joystick_control` | the same program as at power-on, but with `slam` true, and `rtabmap` false unless RTAB-Map maps |
| the two `lifecycle_manager` nodes, which switch the programs of Nav2 on | [set in the launch files](mapping-and-navigation-setup.md): `use_sim_time` false, `autostart` true and the list `node_names` |

How this is known: Hiwonder's code.

## Parameters of drivers and helpers

Four more programs are started by a person or only on another robot of this kind. Three of them get parameters, so compare these too:

| Program | Parameters and values | More on |
|---|---|---|
| `usb_cam_node_exe`, only when `DEPTH_CAMERA_TYPE` is not `aurora` | file `peripherals/config/usb_cam_param.yaml`, then `pixel_format` `yuyv2rgb`, which wins over the file | [USB camera](launch-tree.md#usb-camera-includeusb_camlaunchpy) |
| `tf_broadcaster_imu`, by `imu_view.launch.py` | `imu_topic` `imu`, `imu_frame` `imu_frame`, `imu_link` `imu_link` | [views](launch-tree-views.md#the-program-tf_broadcaster_imu) |
| `ros_robot_controller`, by the same file | `imu_frame` `imu_frame` instead of `imu_link` | the same |
| `teleop_key_control` | none | [keyboard](gamepad-and-keyboard-programs.md#the-keyboard-program) |

A fifth, `odom_publisher`, has six parameters and a launch line, but that line is [switched off](launch-tree.md#the-odometry-program-that-is-switched-off).

How this is known: Hiwonder's code.

## Check your copy

A wrong parameter shows no error, so look at the running program. Start it on a support or with free space, as its own page says, because most of these programs move the robot at once. Then print its parameters from a second [shell in the container](../api/ros2-basics.md#get-a-shell) (not tried on the robot):

```sh
ros2 param dump /track_and_grab
```

You should see every parameter of its row, with that value and type. Besides them only these may stand there: `use_sim_time`, the keys of the settings file, `status` and the values of `yolo_node` where they are named above, and for a program in C++ names that begin with `qos_overrides.`.

Do not compare the files with `ros2 launch <package> <file> --show-args`. Most of the original's launch files declare their arguments only while they start, so that command finds none in them (inferred). A copy that declares them openly is no worse.

How this is known: worked out from the launch files; not tried.

## What a rebuild should not copy

The original's programs trust the launch file so fully that a start with `ros2 run` fails or behaves otherwise. In your copy declare every parameter in the program, with the value of the tables above as its default. A launch file still wins over it, so original launch files go on working.

**Next:** [camera calibrations](camera-calibrations.md), which makes the numbers in the settings files named here, or [parameters](../api/ros2-parameters.md) for the programs that run at power-on.

## Open questions

Nothing is missing that a rebuild needs. What is open is whether the running programs show these values, which costs one start of each.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Parameters of the examples:** with the robot on a support and its normal programs stopped, start `color_detect_node.launch.py` and `apriltag_recognition.launch.py`, which start only the camera beside themselves and move nothing, print their parameters with `ros2 param dump`, and compare them with the table.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
- [launch_ros](https://github.com/ros2/launch_ros/tree/humble) ([details](../overview/references.md#ros2-launch-ros-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
