<!--
title: "ROS 2 set-up: delivery settings"
description: "How each message is delivered -- which ends repeat a lost message, how many wait, what ROS 2 sets by itself, the public programs, and more shared memory for the pictures."
part: rebuild
status: draft
order: 33
group: The computer and its software base
-->
# ROS 2 set-up: delivery settings

Delivery settings decide whether a message of the robot is sent again when it gets lost, and how many wait for a busy program. Each program sets them for itself, at both ends of every topic, and ROS 2 joins two ends only if their settings fit. The maker's programs nearly all use the same one, so a rebuild has to know one rule and about a dozen exceptions. Remember that a mismatch is silent: the two programs see each other, but no message arrives.

This page rests on the running graph of the examined robot (all nodes with their connections), read on 2026-12-29, on the maker's code and on the sources of the public programs. No setting was changed to see what happens, except the size of the shared memory.

Read first: [ROS 2 set-up](ros-setup.md), for the messaging library and the names. The words "reliable" and "volatile" are explained on [ROS 2 basics](../api/ros2-basics.md#delivery-settings).

## How two ends agree

Follow one walking command. Your program, the *publisher*, offers a kind of delivery on `/controller/traveling`: reliable, so a lost message is sent again, and volatile, so nothing is kept for later listeners. The walking program (`/controller`), the *subscriber*, asks for the same. The two fit, and ROS 2 joins them.

The command arrives while the walking program is still busy. It waits in a queue at the subscriber, and the length of this queue is the *depth*. Here the depth is 1. If a second command comes before the first is taken, it replaces the first.

This has two consequences:

- A subscriber may ask for less than the publisher offers, but not for more. If it asks for more, it gets nothing.
- The depth is a matter of each end alone and is never compared, so a wrong depth breaks no connection. It changes which messages survive.

How this is known: the settings of this topic are measured, and the depth is from the maker's code. How ROS 2 compares two ends is from its [documentation](../overview/references.md#ros2-humble-documentation).

## The maker's programs

The settings of the walking command are the pattern for all of the maker's programs: reliable, volatile, keep last 1. The programs write only the number 1, the depth, into the call that makes the publisher or subscriber, and ROS 2 fills in the rest. Your copy does the same, with these exceptions:

| Where | Setting |
|---|---|
| `/ros_robot_controller`, subscribers `set_led`, `set_buzzer`, `set_oled` | keep last 5 |
| `/ros_robot_controller`, subscribers `set_motor`, `bus_servo/set_position`, `bus_servo/set_state`, `pwm_servo/set_state` | keep last 10 |
| `/joystick_control`, subscriber to `/controller_manager/servo_states` | keep last 10 |
| `/lidar_app` and `/line_following`, subscribers to `/scan` | best effort, keep last 1 |
| example `yolo`, subscriber to the picture topic | keep last 10 |
| `voice_control`, both publishers (`~/voice_words` and `/ros_robot_controller/set_buzzer`) | keep last 10 |
| `llm_control`, subscriber to `/controller/cmd_vel` and publisher of its result picture | keep last 10 |
| `llm_control`, subscriber to `/amcl_pose` | transient local, keep last 10, so that it gets the last place on the map at once |
| programs that pair color and depth pictures (`object_classification`, `object_volume_measurement`, `track_and_grab`, `llm_control`) | each of the three subscribers keep last 10, the default of ROS 2's message filters; the pairing holds a queue of 3 and allows at most 0.02 s between the messages (0.03 s in `track_and_grab`) |

The depth of 1 is a choice with an effect: a command that arrives while the program is still busy with the one before replaces any that waits. Two commands sent without a pause to `/controller/traveling` or `/servo_controller` can therefore become one.

The depth of each single end is in the tables of [the graph](ros-setup.md#every-end-of-the-graph).

How this is known: whether an end is reliable or best effort, volatile or transient local, was measured for every end in the running graph. The depths are from the maker's code, because Fast DDS does not tell them to others. The programs that do not run after power-on were read only.

## What ROS 2 sets by itself

The maker's code gives no number for services and actions, and some topics ROS 2 makes alone. A program written with `rclpy` or `rclcpp`, ROS 2's libraries for Python and C++, gets the settings below without doing anything. You need them only to compare, or to write a client library of your own:

| Connection | Setting |
|---|---|
| `/rosout`, the log lines of every node | reliable, transient local, keep last 1000, each line for 10 s at most |
| `/parameter_events`, both ends | reliable, volatile, keep last 1000 |
| the six parameter services of a node | reliable, volatile, keep last 1000 |
| all other services, and the three services of an action (a longer job that ends with a result) | reliable, volatile, keep last 10 |
| the topic `_action/feedback` of an action | reliable, volatile, keep last 10 |
| the topic `_action/status` of an action | reliable, transient local, keep last 1 |

How this is known: the sources of [rmw](../overview/references.md#ros2-rmw-source) topic "qos_profiles.h", [rcl](../overview/references.md#ros2-rcl-source) topic "logging_rosout.h at 5.3.8" and [rclpy](../overview/references.md#ros2-rclpy-source) topic "class ActionServer". What the running graph shows of the topics agrees.

## The public programs

The public programs bring their settings with them, so you need this part only if you put a program of your own in place of one. Most are reliable and volatile too. Best effort, where a lost message stays lost, is what these ask for: `/ekf_filter_node` (for `/imu` and `/odom_rf2o`), `/imu_filter`, `/robot_state_publisher` and `/scan_to_scan_filter_chain`.

Transient local, where a late subscriber still gets the last message, are only `/tf_static`, `/robot_description`, `/client_count`, `/connected_clients`, `/rosout` and the state topics of the three actions. If you replace the publisher of one of these, keep this setting, or a subscriber that asks for it gets nothing.

<details>
<summary>How many messages wait at each public program (11 rows)</summary>

"Keep last" is the depth, in messages. A dash means that no such end is listed.

| Node | Publishes, keep last | Subscribes, keep last |
|---|---|---|
| `/aurora/aurora` | 1 for all pictures, calibrations and points | -- |
| `/LD19` | 10 | -- |
| `/scan_to_scan_filter_chain` | 1000 | 5 |
| `/imu_calib` | 5, by its parameter `queue_size` | the same 5 |
| `/imu_filter` | 5 | 5 |
| `/ekf_filter_node` | `/odom` 10, `/diagnostics` 1 | `/imu` and `/odom_rf2o` 10 by the settings file, `/set_pose` 1 |
| `/joint_state_publisher` | 10 | `/controller_manager/joint_states` 10, `/robot_description` 1 |
| `/robot_state_publisher` | `/robot_description` 1 | `/joint_states` 5 |
| `/rosbridge_websocket` | `/client_count` and `/connected_clients` 1 | -- |
| `/transform_listener_impl_<random>` | -- | 100 |
| all that send coordinate frames | `/tf` 100, `/tf_static` 1 | -- |

</details>

How this is known: all but the depths was measured in the running graph. Seven depths were read from the running programs too, because C++ programs show them as parameters ([ros-parameters.txt](../evidence/2026-12-29-computer-and-container/ros-parameters.txt), the names that begin with `qos_overrides`). They are `/odom` 10, `/joint_states` 5 at `/robot_state_publisher`, `/tf` 100 at `/ekf_filter_node`, `/imu_filter` and `/robot_state_publisher`, and `/tf_static` 1 at the camera driver, `/robot_state_publisher` and the two static publishers; the same reading gives `/parameter_events` 1000 at every C++ program that answered. All depths are from the programs' sources, in the installed version where the source has a tag for it: [robot_localization](../overview/references.md#cra-robot-localization-source) topic "ros_filter.cpp at 3.5.3", [imu_tools](../overview/references.md#ccny-imu-tools-source) topic "imu_filter_ros.cpp at 2.1.4", [laser_filters](../overview/references.md#ros-laser-filters-source) topic "scan_to_scan_filter_chain.cpp at 2.0.7", [joint_state_publisher](../overview/references.md#ros-joint-state-publisher-source), [robot_state_publisher](../overview/references.md#ros-robot-state-publisher-source), [rosbridge](../overview/references.md#robotwebtools-rosbridge-source) topic "client_manager.py", [tf2](../overview/references.md#ros2-geometry2-source) topic "tf2_ros/qos.hpp", [the lidar driver](../overview/references.md#ldrobot-ldlidar-ros2-source) topic "demo.cpp" and [the camera driver](../overview/references.md#deptrum-aurora-930-ros2-driver-source) topic "aurora900_ros2_device.cc" of version 0.2.1001; that of `/imu_calib` from the robot's copy.

## More shared memory for the pictures

Settings that fit do not help if a message finds no room on its way, and this happens to the largest messages of the robot. [Camera pictures can stop arriving](../overview/known-problems.md#camera-pictures-stop-arriving-after-some-minutes) after some minutes. Programs on one computer pass messages through shared memory, and that of each program holds only about 0.5 MB. But one color picture has 768 000 bytes and one point cloud 8 million. That this is the cause is inferred: with a larger block all pictures arrived.

A rebuild that wants to be better than the original therefore gives the camera program a profile, a file with settings for Fast DDS, that asks for a larger block. Only the program that sends the pictures needs it. The same profile given by hand worked on the examined robot; having it at every start, as here, was not tried.

Step 3 moves the joints, so rest the body and the arm on a support first.

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

1. Save the profile text of [operations](../software/operations.md#restart-the-camera-program-with-larger-shared-memory) in a place that stays, for example `/home/ubuntu/ros2_ws/src/peripherals/config/camera-64mb.xml`.
2. In `peripherals/launch/include/aurora930_launch.py` give the action that starts `aurora930_node` the argument `additional_env`, a dictionary with `FASTRTPS_DEFAULT_PROFILES_FILE` and that path. ROS 2's launch then sets the variable for this program only.
3. [Start the robot's programs again](../software/operations.md#start-the-robots-programs-again). `ls -l /dev/shm` in the container shows a file of more than 60 MB.

To undo it, take the argument out and start the programs again. Do not export the variable in the shell files instead: every one of the 26 programs would then ask for 64 MB of the computer's 4 GB (inferred).

How this is known: the size of the pictures and the effect of the larger block were measured on 2026-12-28; the cause is inferred.

## Check your copy

Two checks tell a wrong delivery setting from a right one, and two more a wrong depth of a public program. All only read, and the robot's programs must run. Type them in [a shell of the container](../api/ros2-basics.md#get-a-shell):

| Check | Expected |
|---|---|
| `ros2 topic info -v /servo_controller` | 18 publishers and 1 subscriber, all reliable and volatile |
| `ros2 topic info -v /scan_raw` | the publisher `/LD19` reliable, the subscriber `/scan_to_scan_filter_chain` best effort |
| `ros2 param get /ekf_filter_node qos_overrides./odom.publisher.depth` | 10 |
| `ros2 param get /robot_state_publisher qos_overrides./joint_states.subscription.depth` | 5 |

The [comparison of the whole graph](acceptance-tests.md#compare-the-names) checks every end in the same way, but not the depth, because the messaging library does not tell it to others. Only a program itself can tell it. Some programs in C++ do so for some of their topics, in parameters whose names begin with `qos_overrides`. The maker's programs are in Python and show none. For all others hold your code against the tables.

How this is known: the expected values are from the graph read on 2026-12-29; the commands were not run on a rebuilt robot.

**Next:** [processes and start order](ros-setup-processes.md), for the programs that hold these ends.

## Open questions

All settings that can be read from outside are known. Nothing else is open here.

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>14 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](../overview/references.md#ldrobot-ldlidar-ros2-source)): topic "demo.cpp"
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-ros2-driver-source)): topic "aurora900_ros2_device.cc"
- [ROS 2 Humble documentation](https://github.com/ros2/ros2_documentation/tree/humble) ([details](../overview/references.md#ros2-humble-documentation))
- [rcl](https://github.com/ros2/rcl/tree/humble) ([details](../overview/references.md#ros2-rcl-source)): topic "logging_rosout.h at 5.3.8"
- [rmw](https://github.com/ros2/rmw/tree/6.1.2) ([details](../overview/references.md#ros2-rmw-source)): topic "qos_profiles.h"
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source)): topic "class ActionServer"
- [tf2](https://github.com/ros2/geometry2/tree/0.25.6) ([details](../overview/references.md#ros2-geometry2-source)): topic "tf2_ros/qos.hpp"
- [joint_state_publisher](https://github.com/ros/joint_state_publisher/tree/2.4.0) ([details](../overview/references.md#ros-joint-state-publisher-source))
- [robot_state_publisher](https://github.com/ros/robot_state_publisher/tree/3.0.3) ([details](../overview/references.md#ros-robot-state-publisher-source))
- [rosbridge_suite](https://github.com/RobotWebTools/rosbridge_suite) ([details](../overview/references.md#robotwebtools-rosbridge-source)): topic "client_manager.py"
- [robot_localization](https://github.com/cra-ros-pkg/robot_localization/tree/humble-devel) ([details](../overview/references.md#cra-robot-localization-source)): topic "ros_filter.cpp at 3.5.3"
- [imu_tools](https://github.com/CCNYRoboticsLab/imu_tools/tree/humble) ([details](../overview/references.md#ccny-imu-tools-source)): topic "imu_filter_ros.cpp at 2.1.4"
- [laser_filters](https://github.com/ros-perception/laser_filters/tree/ros2) ([details](../overview/references.md#ros-laser-filters-source)): topic "scan_to_scan_filter_chain.cpp at 2.0.7"

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
