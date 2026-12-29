<!--
title: ROS 2 parameters
description: "The settings of the robot's ROS 2 nodes -- value on the running robot, allowed values, whether a change takes effect at once, default in the code, value as shipped, and how to read and change one."
part: api
status: draft
order: 20
group: ROS 2 reference
-->
# ROS 2 parameters

A parameter is a named setting of a node, a running program of ROS 2, the software that joins the robot's programs. Parameters decide which pictures the depth camera sends, which part of a lidar
scan is blanked, and which motion the legs and the arm make at every start. Get to know five first: `ir_enable` and `exposure_enable` of the camera, `enable_angle_crop_func`
of the lidar, `gain` of the orientation filter and `action.action_name` of the start pose. `ros2 param dump <node>` prints all that a node has. Remember one thing: nearly
every node reads its parameters once, when it starts. So a change needs a new start, and starting all the robot's programs again moves the legs and the arm.

Two kinds of setting are not parameters, so they are not here. The maker's switches and other environment variables are on [configuration](../software/configuration.md). Speed and gait stand in the
message that makes the robot [walk](walking.md).

This page rests on the parameters that the nodes of the examined robot printed after a normal start on 2026-12-29, on Hiwonder's code and on the source or documents of the
public programs. Changing a parameter was not tried, except for the camera's `ir_enable`. If nodes are new to you, read first: [ROS 2 basics](ros2-basics.md).

## How a value reaches a node

The drawing shows the places a value can come from. Read it from the top. Only `ros2 param set`, the dotted arrow, reaches a node that already runs.

```mermaid
flowchart TB
  code["Default in the<br/>program's code"]
  file["Settings file<br/>(YAML)"]
  arg["Launch argument"]
  launch["Launch file:<br/>collects the values"]
  node["Node: reads its<br/>parameters at its start"]
  set["ros2 param set"]
  file -- "value" --> launch
  arg -- "replaces the file's value" --> launch
  code -- "used only if nothing<br/>else sets the parameter" --> node
  launch -- "handed over at the start" --> node
  set -. "running node only,<br/>lost when it ends" .-> node
```

Follow the name of the motion that the robot makes at every start. The settings file `init_pose.yaml` names the [stored motion](stored-motions.md) `01`. But the
robot's programs are started by a *launch file*, a script that starts nodes and hands them their settings. This one, `bringup.launch.py`, calls a second launch file,
`init_pose.launch.py`, and passes it a *launch argument*, a value given at the call: `action_name` with the value `init`. The second file reads `init_pose.yaml`, puts `init` in the
place of `01`, and hands this changed copy to the node `/init_pose`. The node reads the parameter `action.action_name` once, plays that motion, and reports `init` when it is asked.

This has three consequences:

- A settings file does not always hold the value in use: here it says `01`, and the robot plays `init`. Ask the running node.
- The default in the code applies only if neither a settings file nor a launch file sets the parameter.
- A new value in a file does nothing until the node starts again, and a value set in the running node is gone after its end.

Not every value has a settings file of its own: the launch files of the camera and the lidar hold the values themselves. Which settings file belongs to which launch file is on
[launch files](ros2-launch-files.md#what-each-one-starts).

How this is known: Hiwonder's code (`src/bringup/launch/bringup.launch.py`, `src/driver/controller/launch/init_pose.launch.py`); the running value `init` is measured.

## Reading and changing a parameter

Because a file can be overruled, look at the running node first and at the files second. These are standard ROS 2 commands. Type them in
[a shell in the container](../software/container.md#getting-a-shell-with-ros-ready), the Docker container that holds ROS 2. The first three change nothing. `ros2 param dump` was run on the
examined robot; `ros2 param set` was not.

| Task | Command |
|---|---|
| List a node's parameters | `ros2 param list <node>` |
| Read one | `ros2 param get <node> <parameter>` |
| Read all of a node, as YAML | `ros2 param dump <node>` |
| Change one until the node ends | `ros2 param set <node> <parameter> <value>` |

Several nodes share a name, and these commands cannot tell them apart; [nodes](ros2-nodes.md#nodes-that-share-a-name) says which.

### Change a value in a running node

This is the quick way to try a value, but it works for few. Of the parameters listed on this page, only ten take a new value while the node runs (not tried on the robot):

- `/imu_filter`: `gain`, `zeta`, `orientation_stddev`, `mag_bias_x`, `mag_bias_y` and `mag_bias_z`
- `/robot_state_publisher`: `robot_description`, `publish_frequency`, `ignore_timestamp` and `frame_prefix`

For every other one `ros2 param set` can report success although nothing changes. Note the old value before you set a new one, because setting it again is the undo. The next start
brings the shipped value back in any case.

### Change a value for good

Do this for all the other parameters, and for a change that must last. On the examined robot only the camera's `ir_enable` was changed; no other change was tried. Before you change a node that commands
motion, read [hazards](../overview/hazards.md).

**The legs and the arm move to the start pose in step 3.** Rest the body and the arm on a support, not in your hands, before you begin.

1. Find the file that sets the value, in the column "Set in" of the [table of values](#where-each-value-comes-from). It is a path in the folder `/home/ubuntu/ros2_ws/src` in the
   container. If the column also names an argument, change the value that the file gives this argument. If it says that nothing sets the parameter, as for `gain`, there is no line to
   change, and where to add one is not described here yet. Keep a copy of the file; putting it back and starting again is the undo.
2. Change the value, and keep its [form and type](../rebuild/settings-and-calibration.md#keys-and-types), because a program can refuse the wrong type. You need not build the workspace,
   the folder with the maker's programs, again: as shipped the switch `need_compile` is `False`, so launch files and settings files are taken straight from `src`
   ([configuration](../software/configuration.md)).
3. [Start the robot's programs again](../software/operations.md#start-the-robots-programs-again). For a parameter of the camera it is enough to
   [start the camera's program again](../software/operations.md#restart-one-program), which moves nothing.
4. Check the new value with `ros2 param get`. If the old one is still there, the node was not started again, or another file replaces your value.

How this is known: Hiwonder's code, and for the public programs their source or documents. How parameters work in general is in the
[ROS 2 Humble documentation](../overview/references.md#ros2-humble-documentation).

## Parameters worth changing

Which of the many should you change at all? These are the few that an owner is most likely to want to change; the choice is this spec's. Find what you want to change in the column Effect. Only `gain` takes a new value while
its node runs. Angles are in degrees, the distances of the lidar's range filter in meters and the camera's in millimeters; `exposure_time` counts in steps of 0.1 ms, `ir_fps` in pictures per
second and `frequency` in Hz.

**HAZARD: the two parameters of `/init_pose` decide where the legs and the arm move at the start.**

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,node,effect,shipped_value where=worth_changing:yes sort=node notes=no -->
| Parameter | Node | Effect | Value as shipped |
|---|---|---|---|
| enable_angle_crop_func | /LD19 | If true, the readings between angle_crop_min and angle_crop_max are blanked: distance and intensity become NaN, not zero. | true (Hiwonder's code) |
| angle_crop_min | /LD19 | The angle, as the lidar itself counts it, at which the blanked part of the scan begins. Used only if enable_angle_crop_func is true. | 120.0 (Hiwonder's code) |
| angle_crop_max | /LD19 | The angle, as the lidar itself counts it, at which the blanked part of the scan ends. Used only if enable_angle_crop_func is true. | 240.0 (Hiwonder's code) |
| rgb_enable | /aurora/aurora | Whether the driver opens the color picture topics and publishes on them. (part maker's document) | true |
| depth_enable | /aurora/aurora | Whether the driver opens the depth picture topic and publishes on it. (part maker's document) | true |
| ir_enable | /aurora/aurora | Whether the driver opens the infrared picture topic and publishes on it. (part maker's document) | false |
| point_cloud_enable | /aurora/aurora | Whether the driver opens the point cloud topic and publishes on it. (part maker's document) | true |
| ir_fps | /aurora/aurora | The rate of the infrared and depth pictures; the color pictures follow it. Pictures that arrive can be fewer. (part maker's document) | 15 |
| exposure_enable | /aurora/aurora | If true, automatic exposure is switched off and exposure_time is used; if false, the camera chooses the exposure. (part maker's document) | true |
| exposure_time | /aurora/aurora | Exposure of the infrared camera, from which the depth is worked out. Used only if exposure_enable is true. (part maker's document) | 10 |
| laser_power | /aurora/aurora | Sets the camera for its surroundings: 1 automatic, 2 indoor, 3 outdoor. (part maker's document) | 1.0 |
| minimum_filter_depth_value | /aurora/aurora | Depth values below this one are left out. (part maker's document) | 150 |
| maximum_filter_depth_value | /aurora/aurora | Depth values above this one are left out. (part maker's document) | 4000 |
| resolution_mode_index | /aurora/aurora | Which of the camera's three picture sizes is used: 0 is 320x200, 1 is 480x300 and 2 is 640x400. (measured) | 2 |
| frequency | /ekf_filter_node | How often the filter puts out an estimate. It starts only after its first input message. | 30.0 (Hiwonder's code) |
| gain | /imu_filter | How strongly the acceleration corrects the orientation. A higher value settles faster and is noisier; a lower one is slower and smoother. | 0.1 |
| type | /init_pose | Chooses what the program does once when it starts, which moves the robot: 'action' plays the stored motion named in action.action_name; 'servo' moves the arm to the six positions servo.id19 to servo.id24 and puts the legs in the stance DEFAULT_POSE. | action |
| action.action_name | /init_pose | The name of the stored motion that is played at the start when type is 'action'. The program looks for it in /home/ubuntu/software/actionset_editor/ActionGroups. | init |
| filter1.params.lower_threshold | /scan_to_scan_filter_chain | Distances below this value are replaced by lower_replacement_value; so is one exactly at it, except where rounding saves it, as at the shipped 0.2. | 0.2 (Hiwonder's code) |
| filter1.params.upper_threshold | /scan_to_scan_filter_chain | Distances at or above this value are replaced by upper_replacement_value. | 15.0 (Hiwonder's code) |
<!-- END GENERATED -->

Two shipped values surprise people who use the sensors. The lidar's crop blanks a third of every scan, from 120 to 240 degrees, which is behind the robot. And the exposure of the infrared camera, from which the
depth is worked out, is fixed at 1.0 ms, whatever the light. How to change them is on [lidar](../hardware/lidar.md#change-what-is-taken-out) and [depth camera](../hardware/depth-camera.md#settings).

How this is known: the shipped values from Hiwonder's code; what they do from the source or documents of the public programs, and for `/init_pose` and `/voice_control` from Hiwonder's code. That the exposure is fixed was read on the examined robot.

## All parameters

The rest of the page goes through the parameters by job: first what moves, then the sensors, then the programs around them. The value shown is the one on the running robot, or the shipped one where a node
was not read or does not run after a normal start. Wherever both are recorded, they are the same. Every change needs a new start of the node, unless the text or a column says otherwise.

Four kinds of parameter stand elsewhere:

- those that [change nothing](#parameters-that-change-nothing), at the end of this page
- those of [mapping and navigation](../rebuild/mapping-and-navigation-setup.md)
- those of the examples for the [depth camera](../rebuild/example-programs-depth-and-detection.md#launch-files) and for [object detection](../rebuild/example-programs-object-detection.md#what-you-need)
- those that every node has, `use_sim_time` and the `qos_overrides` entries, which are only in [the list as the robot printed it](#the-list-as-the-robot-printed-it)

How this is known, for all sections: running values are measured. What a parameter does is from Hiwonder's code for the maker's nodes, and from the source or documents for the public
ones. A mark in a cell names an exception, and the [reference tables](#where-each-value-comes-from) give the mark of each single parameter.

### Start pose

The first thing that moves is the start pose, which the node `/init_pose` sends once at every start. As shipped `type` is `action`, so it plays a stored motion and only `action.action_name` counts.
To start in another pose, name another stored motion there, and look first at [what it does](stored-motions.md), because legs and arm play it at every start (not tried on the robot). The other parameters serve the second way, `servo`, which moves the arm to six
positions and puts the legs in their standard stance. `servo.duration` is in seconds, and the positions are in counts, the servo's unit of position from 0 to 1000 ([position units](../hardware/servos.md#position-units)). The arm is explained on [its own page](manipulator.md).

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,effect,running_value where=node:/init_pose,has_effect:yes sort=name -->
| Parameter | Effect | Value on the running robot |
|---|---|---|
| action.action_name | The name of the stored motion that is played at the start when type is 'action'. The program looks for it in /home/ubuntu/software/actionset_editor/ActionGroups. | init (measured) |
| servo.duration | The time given to the arm to reach the six positions, used only when type is 'servo'. | 1 (measured) |
| servo.id19 | The position to which servo 19 is sent at the start, used only when type is 'servo'; as shipped it is not used. | 500 (measured) |
| servo.id20 | The position to which servo 20 is sent at the start, used only when type is 'servo'; as shipped it is not used. | 650 (measured) |
| servo.id21 | The position to which servo 21 is sent at the start, used only when type is 'servo'; as shipped it is not used. | 40 (measured) |
| servo.id22 | The position to which servo 22 is sent at the start, used only when type is 'servo'; as shipped it is not used. | 215 (measured) |
| servo.id23 | The position to which servo 23 is sent at the start, used only when type is 'servo'; as shipped it is not used. | 500 (measured) |
| servo.id24 | The position to which servo 24 is sent at the start, used only when type is 'servo'; as shipped it is not used. | 500 (measured) |
| type | Chooses what the program does once when it starts, which moves the robot: 'action' plays the stored motion named in action.action_name; 'servo' moves the arm to the six positions servo.id19 to servo.id24 and puts the legs in the stance DEFAULT_POSE. | action (measured) |

- **action.action_name:** The settings file init_pose.yaml holds the name 01; the launch file of the normal start replaces it with init.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

### Joints and servos

After the start, every angle for a joint passes the servo program (`/controller_manager`), which turns it into servo counts. Four of its parameters name a frame and the joints of its three trajectory
actions (an action is a long request that reports its progress):

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,effect,running_value where=node:/controller_manager,page:api/servo-control.md,has_effect:yes sort=name -->
| Parameter | Effect | Value on the running robot |
|---|---|---|
| arm_controller.joint_controllers | The joints that the action /arm_controller/follow_joint_trajectory moves. A goal that does not name every one of them is accepted and then aborted; joints in the goal that are not in the list are ignored. | [joint1, joint2, joint3, joint4, joint4] (measured) |
| base_frame | The frame name written into the header of the messages on /controller_manager/joint_states and /controller_manager/servo_states. | base_footprint (measured) |
| gripper_controller.joint_controllers | The joints that the action /gripper_controller/follow_joint_trajectory moves. A goal that does not name every one of them is accepted and then aborted; joints in the goal that are not in the list are ignored. | [r_joint] (measured) |
| leg_controller.joint_controllers | The joints that the action /leg_controller/follow_joint_trajectory moves. A goal that does not name every one of them is accepted and then aborted; joints in the goal that are not in the list are ignored. | [coxa_LF_joint, femur_LF_joint, tibla_LF_joint, coxa_LM_joint, femur_LM_joint, tibla_LM_joint, coxa_LR_joint, femur_LR_joint, tibla_LR_joint, coxa_RF_joint, femur_RF_joint, tibla_RF_joint, coxa_RM_joint, femur_RM_joint, tibla_RM_joint, coxa_RR_joint, femur_RR_joint, tibla_RR_joint] (measured) |

- **arm_controller.joint_controllers:** The list names joint4 twice and leaves out joint5, so by the code this action does not move joint5 (servo 23).
<!-- END GENERATED -->

Look at the row of the arm: its list leaves out `joint5`. So move that joint [in another way](manipulator.md#the-arm-trajectory-action-does-not-move-joint5), not with the arm's action.

The other parameters are the same four for each of the 24 joints. `id` is the servo's number, `init` the count that stands for angle zero, and `min` and `max` are the counts at the lowest and the highest angle. `init` is 500 everywhere, and
the limits always span the full 0 to 1000. They cut off only commands given as an angle, not those given in counts.

Where `max` is 0 and `min` is 1000, the counts fall as the angle grows. That is so for all nine joints of the left legs and for the right hips `coxa_RF_joint` and `coxa_RR_joint`. The right middle hip, `coxa_RM_joint`, is set the other way round,
which most likely makes its [reported angle wrong](../overview/known-problems.md#the-reported-angle-of-the-right-middle-hip-has-the-wrong-sign) (inferred). Which servo moves which joint is on [servos](../hardware/servos.md#servo-map).

<details>
<summary>ID, start value and limits of each of the 24 joints</summary>

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,effect,running_value,unit,live_change,known_by where=node:/controller_manager,page:hardware/servos.md,has_effect:yes sort=name -->
| Parameter | Effect | Value on the running robot | Unit | Can change while running | Known by |
|---|---|---|---|---|---|
| coxa_LF_joint.id | The ID of the servo that moves coxa_LF_joint. | 5 (measured) | does not apply | no | Hiwonder's code |
| coxa_LF_joint.init | The servo position that stands for angle zero of coxa_LF_joint when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| coxa_LF_joint.max | The servo position at the highest angle of coxa_LF_joint. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 0 (measured) | counts | no | Hiwonder's code |
| coxa_LF_joint.min | The servo position at the lowest angle of coxa_LF_joint; see the max of the same joint. | 1000 (measured) | counts | no | Hiwonder's code |
| coxa_LM_joint.id | The ID of the servo that moves coxa_LM_joint. | 11 (measured) | does not apply | no | Hiwonder's code |
| coxa_LM_joint.init | The servo position that stands for angle zero of coxa_LM_joint when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| coxa_LM_joint.max | The servo position at the highest angle of coxa_LM_joint. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 0 (measured) | counts | no | Hiwonder's code |
| coxa_LM_joint.min | The servo position at the lowest angle of coxa_LM_joint; see the max of the same joint. | 1000 (measured) | counts | no | Hiwonder's code |
| coxa_LR_joint.id | The ID of the servo that moves coxa_LR_joint. | 17 (measured) | does not apply | no | Hiwonder's code |
| coxa_LR_joint.init | The servo position that stands for angle zero of coxa_LR_joint when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| coxa_LR_joint.max | The servo position at the highest angle of coxa_LR_joint. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 0 (measured) | counts | no | Hiwonder's code |
| coxa_LR_joint.min | The servo position at the lowest angle of coxa_LR_joint; see the max of the same joint. | 1000 (measured) | counts | no | Hiwonder's code |
| coxa_RF_joint.id | The ID of the servo that moves coxa_RF_joint. | 6 (measured) | does not apply | no | Hiwonder's code |
| coxa_RF_joint.init | The servo position that stands for angle zero of coxa_RF_joint when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| coxa_RF_joint.max | The servo position at the highest angle of coxa_RF_joint. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 0 (measured) | counts | no | Hiwonder's code |
| coxa_RF_joint.min | The servo position at the lowest angle of coxa_RF_joint; see the max of the same joint. | 1000 (measured) | counts | no | Hiwonder's code |
| coxa_RM_joint.id | The ID of the servo that moves coxa_RM_joint. | 12 (measured) | does not apply | no | Hiwonder's code |
| coxa_RM_joint.init | The servo position that stands for angle zero of coxa_RM_joint when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| coxa_RM_joint.max | The servo position at the highest angle of coxa_RM_joint. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 1000 (measured) | counts | no | Hiwonder's code |
| coxa_RM_joint.min | The servo position at the lowest angle of coxa_RM_joint; see the max of the same joint. | 0 (measured) | counts | no | Hiwonder's code |
| coxa_RR_joint.id | The ID of the servo that moves coxa_RR_joint. | 18 (measured) | does not apply | no | Hiwonder's code |
| coxa_RR_joint.init | The servo position that stands for angle zero of coxa_RR_joint when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| coxa_RR_joint.max | The servo position at the highest angle of coxa_RR_joint. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 0 (measured) | counts | no | Hiwonder's code |
| coxa_RR_joint.min | The servo position at the lowest angle of coxa_RR_joint; see the max of the same joint. | 1000 (measured) | counts | no | Hiwonder's code |
| femur_LF_joint.id | The ID of the servo that moves femur_LF_joint. | 3 (measured) | does not apply | no | Hiwonder's code |
| femur_LF_joint.init | The servo position that stands for angle zero of femur_LF_joint when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| femur_LF_joint.max | The servo position at the highest angle of femur_LF_joint. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 0 (measured) | counts | no | Hiwonder's code |
| femur_LF_joint.min | The servo position at the lowest angle of femur_LF_joint; see the max of the same joint. | 1000 (measured) | counts | no | Hiwonder's code |
| femur_LM_joint.id | The ID of the servo that moves femur_LM_joint. | 9 (measured) | does not apply | no | Hiwonder's code |
| femur_LM_joint.init | The servo position that stands for angle zero of femur_LM_joint when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| femur_LM_joint.max | The servo position at the highest angle of femur_LM_joint. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 0 (measured) | counts | no | Hiwonder's code |
| femur_LM_joint.min | The servo position at the lowest angle of femur_LM_joint; see the max of the same joint. | 1000 (measured) | counts | no | Hiwonder's code |
| femur_LR_joint.id | The ID of the servo that moves femur_LR_joint. | 15 (measured) | does not apply | no | Hiwonder's code |
| femur_LR_joint.init | The servo position that stands for angle zero of femur_LR_joint when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| femur_LR_joint.max | The servo position at the highest angle of femur_LR_joint. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 0 (measured) | counts | no | Hiwonder's code |
| femur_LR_joint.min | The servo position at the lowest angle of femur_LR_joint; see the max of the same joint. | 1000 (measured) | counts | no | Hiwonder's code |
| femur_RF_joint.id | The ID of the servo that moves femur_RF_joint. | 4 (measured) | does not apply | no | Hiwonder's code |
| femur_RF_joint.init | The servo position that stands for angle zero of femur_RF_joint when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| femur_RF_joint.max | The servo position at the highest angle of femur_RF_joint. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 1000 (measured) | counts | no | Hiwonder's code |
| femur_RF_joint.min | The servo position at the lowest angle of femur_RF_joint; see the max of the same joint. | 0 (measured) | counts | no | Hiwonder's code |
| femur_RM_joint.id | The ID of the servo that moves femur_RM_joint. | 10 (measured) | does not apply | no | Hiwonder's code |
| femur_RM_joint.init | The servo position that stands for angle zero of femur_RM_joint when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| femur_RM_joint.max | The servo position at the highest angle of femur_RM_joint. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 1000 (measured) | counts | no | Hiwonder's code |
| femur_RM_joint.min | The servo position at the lowest angle of femur_RM_joint; see the max of the same joint. | 0 (measured) | counts | no | Hiwonder's code |
| femur_RR_joint.id | The ID of the servo that moves femur_RR_joint. | 16 (measured) | does not apply | no | Hiwonder's code |
| femur_RR_joint.init | The servo position that stands for angle zero of femur_RR_joint when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| femur_RR_joint.max | The servo position at the highest angle of femur_RR_joint. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 1000 (measured) | counts | no | Hiwonder's code |
| femur_RR_joint.min | The servo position at the lowest angle of femur_RR_joint; see the max of the same joint. | 0 (measured) | counts | no | Hiwonder's code |
| joint1.id | The ID of the servo that moves joint1. | 19 (measured) | does not apply | no | Hiwonder's code |
| joint1.init | The servo position that stands for angle zero of joint1 when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| joint1.max | The servo position at the highest angle of joint1. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 1000 (measured) | counts | no | Hiwonder's code |
| joint1.min | The servo position at the lowest angle of joint1; see the max of the same joint. | 0 (measured) | counts | no | Hiwonder's code |
| joint2.id | The ID of the servo that moves joint2. | 20 (measured) | does not apply | no | Hiwonder's code |
| joint2.init | The servo position that stands for angle zero of joint2 when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| joint2.max | The servo position at the highest angle of joint2. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 1000 (measured) | counts | no | Hiwonder's code |
| joint2.min | The servo position at the lowest angle of joint2; see the max of the same joint. | 0 (measured) | counts | no | Hiwonder's code |
| joint3.id | The ID of the servo that moves joint3. | 21 (measured) | does not apply | no | Hiwonder's code |
| joint3.init | The servo position that stands for angle zero of joint3 when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| joint3.max | The servo position at the highest angle of joint3. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 1000 (measured) | counts | no | Hiwonder's code |
| joint3.min | The servo position at the lowest angle of joint3; see the max of the same joint. | 0 (measured) | counts | no | Hiwonder's code |
| joint4.id | The ID of the servo that moves joint4. | 22 (measured) | does not apply | no | Hiwonder's code |
| joint4.init | The servo position that stands for angle zero of joint4 when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| joint4.max | The servo position at the highest angle of joint4. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 1000 (measured) | counts | no | Hiwonder's code |
| joint4.min | The servo position at the lowest angle of joint4; see the max of the same joint. | 0 (measured) | counts | no | Hiwonder's code |
| joint5.id | The ID of the servo that moves joint5. | 23 (measured) | does not apply | no | Hiwonder's code |
| joint5.init | The servo position that stands for angle zero of joint5 when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| joint5.max | The servo position at the highest angle of joint5. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 1000 (measured) | counts | no | Hiwonder's code |
| joint5.min | The servo position at the lowest angle of joint5; see the max of the same joint. | 0 (measured) | counts | no | Hiwonder's code |
| r_joint.id | The ID of the servo that moves r_joint. | 24 (measured) | does not apply | no | Hiwonder's code |
| r_joint.init | The servo position that stands for angle zero of r_joint when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| r_joint.max | The servo position at the highest angle of r_joint. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 1000 (measured) | counts | no | Hiwonder's code |
| r_joint.min | The servo position at the lowest angle of r_joint; see the max of the same joint. | 0 (measured) | counts | no | Hiwonder's code |
| tibla_LF_joint.id | The ID of the servo that moves tibla_LF_joint. | 1 (measured) | does not apply | no | Hiwonder's code |
| tibla_LF_joint.init | The servo position that stands for angle zero of tibla_LF_joint when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| tibla_LF_joint.max | The servo position at the highest angle of tibla_LF_joint. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 0 (measured) | counts | no | Hiwonder's code |
| tibla_LF_joint.min | The servo position at the lowest angle of tibla_LF_joint; see the max of the same joint. | 1000 (measured) | counts | no | Hiwonder's code |
| tibla_LM_joint.id | The ID of the servo that moves tibla_LM_joint. | 7 (measured) | does not apply | no | Hiwonder's code |
| tibla_LM_joint.init | The servo position that stands for angle zero of tibla_LM_joint when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| tibla_LM_joint.max | The servo position at the highest angle of tibla_LM_joint. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 0 (measured) | counts | no | Hiwonder's code |
| tibla_LM_joint.min | The servo position at the lowest angle of tibla_LM_joint; see the max of the same joint. | 1000 (measured) | counts | no | Hiwonder's code |
| tibla_LR_joint.id | The ID of the servo that moves tibla_LR_joint. | 13 (measured) | does not apply | no | Hiwonder's code |
| tibla_LR_joint.init | The servo position that stands for angle zero of tibla_LR_joint when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| tibla_LR_joint.max | The servo position at the highest angle of tibla_LR_joint. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 0 (measured) | counts | no | Hiwonder's code |
| tibla_LR_joint.min | The servo position at the lowest angle of tibla_LR_joint; see the max of the same joint. | 1000 (measured) | counts | no | Hiwonder's code |
| tibla_RF_joint.id | The ID of the servo that moves tibla_RF_joint. | 2 (measured) | does not apply | no | Hiwonder's code |
| tibla_RF_joint.init | The servo position that stands for angle zero of tibla_RF_joint when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| tibla_RF_joint.max | The servo position at the highest angle of tibla_RF_joint. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 1000 (measured) | counts | no | Hiwonder's code |
| tibla_RF_joint.min | The servo position at the lowest angle of tibla_RF_joint; see the max of the same joint. | 0 (measured) | counts | no | Hiwonder's code |
| tibla_RM_joint.id | The ID of the servo that moves tibla_RM_joint. | 8 (measured) | does not apply | no | Hiwonder's code |
| tibla_RM_joint.init | The servo position that stands for angle zero of tibla_RM_joint when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| tibla_RM_joint.max | The servo position at the highest angle of tibla_RM_joint. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 1000 (measured) | counts | no | Hiwonder's code |
| tibla_RM_joint.min | The servo position at the lowest angle of tibla_RM_joint; see the max of the same joint. | 0 (measured) | counts | no | Hiwonder's code |
| tibla_RR_joint.id | The ID of the servo that moves tibla_RR_joint. | 14 (measured) | does not apply | no | Hiwonder's code |
| tibla_RR_joint.init | The servo position that stands for angle zero of tibla_RR_joint when a position is given or reported as an angle. | 500 (measured) | counts | no | Hiwonder's code |
| tibla_RR_joint.max | The servo position at the highest angle of tibla_RR_joint. Commands given as an angle are cut off at min and max; commands given in counts are not. If max is below min, the counts fall as the angle grows. | 1000 (measured) | counts | no | Hiwonder's code |
| tibla_RR_joint.min | The servo position at the lowest angle of tibla_RR_joint; see the max of the same joint. | 0 (measured) | counts | no | Hiwonder's code |

- **coxa_LF_joint.init:** The program also reports the init values as servo positions until the first command. By the code it then pairs them with the servos in the order of the joint list, not by joint, so changing one joint's init would change the first report of another servo. All 24 are 500, so nothing shows as shipped. (servo_controller.py, class ServoManager)
<!-- END GENERATED -->

</details>

### Walking program

The walking program (`/controller`) sends the leg joints their positions. It has two parameters, and neither concerns gait or speed. Leave `odom_enable` at false, because true
[ends the walking program](walking.md#the-setting-odom_enable-ends-the-walking-program).

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,effect,running_value where=node:/controller,has_effect:yes sort=name -->
| Parameter | Effect | Value on the running robot |
|---|---|---|
| odom_enable | Meant to publish a position worked out from the commanded velocities, as a transform on the topic /middle_tf every 0.02 s. By the code true ends the walking program instead, with its first such message. Leave it at false. It also opens the topic /odom/raw, on which the code never publishes anything. | false (measured) |
| tf_prefix | Text put before the frame names odom and base_link in the transform on /middle_tf, followed by a slash. It has an effect only if odom_enable is true. | '' (measured) |
<!-- END GENERATED -->

### Gamepad and phone app programs

Some programs command the walking program for you. The one for the gamepad, `/joystick_control`, has two parameters for mapping; with `slam` true the legs move as soon as it starts.

Each phone app program below has one parameter, `debug`. In all but `/self_balancing` it opens a window with the camera picture on the robot's own screen. Leave it at false unless you want that window: setting it with
`debug:=true` in the program's launch file also starts the programs that drive the servos, a second time if they still run. So [stop the robot's programs](../software/operations.md#stop-the-robots-programs) first.

**HAZARD: with `debug` true, `/self_balancing` starts balancing by itself, so the robot moves without a further command** (not tried on the robot). And in the window of `/line_following` or `/object_tracking`, do not press
a key while the robot walks: the key ends the program without a stop, and the robot walks on.

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=node,name,effect,running_value where=page:api/maker-applications.md,has_effect:yes sort=node -->
| Node | Parameter | Effect | Value on the running robot |
|---|---|---|---|
| /hand_trajectory | debug | If true, the program opens a window on the robot's own screen that shows the camera picture with its markings. | false (measured) |
| /intelligent_kick | debug | If true, the program can open a window on the robot's own screen that shows the camera picture with its markings. | false (measured) |
| /joystick_control | slam | If true, the legs move to the stance DEFAULT_POSE_M as soon as the program starts, and the gamepad's Start button puts legs and arm in the pose for mapping instead of the normal one. | false (measured) |
| /joystick_control | rtabmap | Chooses between two arm poses for the gamepad's Start button; it has an effect only if slam is true. | true (measured) |
| /line_following | debug | If true, the program opens a window on the robot's own screen that shows the camera picture, in place of publishing it on /line_following/image_result. A click in the window chooses the color to follow; any key pressed in it ends the program. | false (measured) |
| /object_tracking | debug | If true, the program opens a window on the robot's own screen that shows the camera picture, in place of publishing it on /object_tracking/image_result. A click in the window chooses the color to follow; any key pressed in it ends the program. | does not apply |
| /self_balancing | debug | If true, the balancing starts by itself when the program starts: the legs and the arm move to a stance, and about 2 seconds later the robot moves to keep itself level. | false (measured) |

- **/hand_trajectory, /intelligent_kick:** Setting it with the launch argument debug:=true also starts controller.launch.py, and with it the servo, walking and control board programs, a second time if the robot's own programs still run. Stop those first.
- **/joystick_control:** The program also sets gait 2, a step height of 20 and a step time of 1.0 s for later walking. The launch file for mapping sets the parameter to true.
- **/line_following:** HAZARD: do not end the program with a key while the robot follows a line; by the code it sends no stop, so the last velocity goes on and the robot walks on. Setting it with the launch argument debug:=true also starts controller.launch.py, and with it the servo, walking and control board programs, a second time if the robot's own programs still run. Stop those first.
- **/object_tracking:** HAZARD: do not end the program with a key while the robot walks; by the code it sends no stop, so the robot walks on. The launch argument debug:=true also starts the camera, servo, walking and control board programs, a second time if the robot's own programs still run. Stop those first.
- **/self_balancing:** Setting debug to true here makes the robot move without any further command. Setting it with the launch argument debug:=true also starts controller.launch.py, and with it the servo, walking and control board programs, a second time if the robot's own programs still run. Stop those first.
<!-- END GENERATED -->

### Lidar and its filter

The next four sections shape what the robot senses, not how it moves. The [lidar](../hardware/lidar.md), the distance sensor that turns in a circle, comes first. Its driver, `/LD19`, publishes the raw scans on `/scan_raw`. The driver did not answer when the parameters were read, so these are the shipped values. Its serial port
and speed are on [lidar serial protocol](lidar-serial-protocol.md#link-settings).

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,effect,shipped_value where=node:/LD19,has_effect:yes sort=name -->
| Parameter | Effect | Value as shipped |
|---|---|---|
| angle_crop_max | The angle, as the lidar itself counts it, at which the blanked part of the scan ends. Used only if enable_angle_crop_func is true. | 240.0 (Hiwonder's code) |
| angle_crop_min | The angle, as the lidar itself counts it, at which the blanked part of the scan begins. Used only if enable_angle_crop_func is true. | 120.0 (Hiwonder's code) |
| enable_angle_crop_func | If true, the readings between angle_crop_min and angle_crop_max are blanked: distance and intensity become NaN, not zero. | true (Hiwonder's code) |
| frame_id | The frame name in the header of the scans. | lidar_frame (Hiwonder's code) |
| laser_scan_dir | True puts the readings of a scan in counterclockwise order; false, in clockwise order. | true (Hiwonder's code) |
| port_baudrate | The speed of the lidar's serial line. The speed is in data/hardware/buses.yaml. | does not apply |
| port_name | The device path of the lidar's serial line. The path is in data/hardware/buses.yaml. | does not apply |
| product_name | Tells the driver which model is connected. The driver ends with an error on any other name. | LDLiDAR_LD19 (Hiwonder's code) |
| topic_name | The name of the topic on which the driver publishes. | scan (Hiwonder's code) |

- **enable_angle_crop_func:** This blanks a third of every scan. The driver's own README says that blanked readings become 0; its code writes NaN.
- **frame_id:** The launch file accepts an argument lidar_frame and does not use it: the name is written fixed.
- **topic_name:** The launch file renames the topic scan to scan_raw, so the raw scans appear on /scan_raw; /scan carries the scans after the lidar filter.
<!-- END GENERATED -->

The range filter (`/scan_to_scan_filter_chain`) then takes each raw scan and publishes it on `/scan`, with distances that are too short or too long replaced. Its distances are in meters.

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,effect,running_value where=node:/scan_to_scan_filter_chain,has_effect:yes sort=name -->
| Parameter | Effect | Value on the running robot |
|---|---|---|
| filter1.name | A label for the first filter of the chain. It chooses nothing. (part maker's document) | box_filter (measured) |
| filter1.params.lower_replacement_value | What a distance at or below lower_threshold is replaced by. | -.inf (measured) |
| filter1.params.lower_threshold | Distances below this value are replaced by lower_replacement_value; so is one exactly at it, except where rounding saves it, as at the shipped 0.2. | 0.2 (measured) |
| filter1.params.upper_replacement_value | What a distance at or above upper_threshold is replaced by. | .inf (measured) |
| filter1.params.upper_threshold | Distances at or above this value are replaced by upper_replacement_value. | 15.0 (measured) |
| filter1.params.use_message_range_limits | If true, the limits range_min and range_max of each scan message are used in place of lower_threshold and upper_threshold. | false (measured) |
| filter1.type | Which filter is the first of the chain. The one named here replaces every distance outside two limits. (part maker's document) | laser_filters/LaserScanRangeFilter (measured) |
| filter2.name | The label of a second filter in the chain. It is not set, so the chain has one filter. (part maker's document) | not set (measured) |
| filter2.type | The kind of a second filter in the chain. It is not set, so the chain has one filter. (part maker's document) | not set (measured) |

- **filter1.name:** The label is box_filter, but the filter is a distance filter, not a box filter.
- **filter1.params.lower_replacement_value:** A program that reads /scan must expect minus infinity, plus infinity and NaN among the distances.
<!-- END GENERATED -->

### Depth camera and its coordinate frames

The second sensor, the depth camera, has the most settings. Those of its driver, `/aurora/aurora`, decide which pictures are sent, how large and how often, and which distances are kept. As shipped it sends color, depth and points, but no
infrared pictures. The settings you are most likely to need stand under [parameters worth changing](#parameters-worth-changing), and the folded table has them all. Two small programs named
`/static_transform_publisher_<random>` publish where the camera's coordinate frames sit. The part itself is on [depth camera](../hardware/depth-camera.md).

One parameter must stay empty, as the maker's launch file leaves it:

<!-- BEGIN GENERATED hazards id=camera-firmware-parameter form=short -->
- HAZARD: The depth camera's parameter `update_file_path` makes its driver write that file into the camera as firmware. ([full text](../hardware/depth-camera.md#settings))
<!-- END GENERATED -->

<details>
<summary>Every parameter of the camera driver and the frames</summary>

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,node,effect,running_value,unit,live_change,known_by where=page:hardware/depth-camera.md,has_effect:yes sort=node -->
| Parameter | Node | Effect | Value on the running robot | Unit | Can change while running | Known by |
|---|---|---|---|---|---|---|
| rgb_enable | /aurora/aurora | Whether the driver opens the color picture topics and publishes on them. (part maker's document) | true (measured) | does not apply | no (part maker's document) | Hiwonder's code |
| depth_enable | /aurora/aurora | Whether the driver opens the depth picture topic and publishes on it. (part maker's document) | true (measured) | does not apply | no (part maker's document) | Hiwonder's code |
| ir_enable | /aurora/aurora | Whether the driver opens the infrared picture topic and publishes on it. (part maker's document) | false (measured) | does not apply | no (part maker's document) | Hiwonder's code |
| point_cloud_enable | /aurora/aurora | Whether the driver opens the point cloud topic and publishes on it. (part maker's document) | true (measured) | does not apply | no (part maker's document) | Hiwonder's code |
| rgbd_enable | /aurora/aurora | If true, color, depth and infrared pictures are taken from the camera as one combined stream and the points carry color; if false, as separate streams, and the points have no color. (part maker's document) | true (measured) | does not apply | no (part maker's document) | Hiwonder's code |
| boot_order | /aurora/aurora | With several cameras (device_numbers above 1), the place of this program in the order in which the cameras are opened; above 1 it is also added to the frame names. (part maker's document) | 1 (measured) | does not apply | no (part maker's document) | Hiwonder's code |
| ir_fps | /aurora/aurora | The rate of the infrared and depth pictures; the color pictures follow it. Pictures that arrive can be fewer. (part maker's document) | 15 (measured) | pictures per second (part maker's document) | no (part maker's document) | Hiwonder's code |
| exposure_enable | /aurora/aurora | If true, automatic exposure is switched off and exposure_time is used; if false, the camera chooses the exposure. (part maker's document) | true (measured) | does not apply | no (part maker's document) | Hiwonder's code |
| exposure_time | /aurora/aurora | Exposure of the infrared camera, from which the depth is worked out. Used only if exposure_enable is true. (part maker's document) | 10 (measured) | 0.1 ms (part maker's document) | no (part maker's document) | Hiwonder's code |
| gain_enable | /aurora/aurora | If true, gain_value is set in the camera when the driver starts. (part maker's document) | true (measured) | does not apply | no (part maker's document) | Hiwonder's code |
| gain_value | /aurora/aurora | Gain of the infrared camera: a higher value gives a brighter picture with more noise. Used only if gain_enable is true. (part maker's document) | 10 (measured) | does not apply | no (part maker's document) | Hiwonder's code |
| usb_port_number | /aurora/aurora | Chooses the camera by the USB port it is plugged into. Empty: not used. (part maker's document) | '' (measured) | does not apply | no (part maker's document) | Hiwonder's code |
| threshold_size | /aurora/aurora | Threshold for the removal of noise points from the picture. (part maker's document) | 110 (measured) | unknown (ask Hiwonder) | no (part maker's document) | Hiwonder's code |
| depth_correction | /aurora/aurora | Switches on the camera's own correction of errors in the depth values. By the driver's document it makes sense only with align_mode true and equal sizes of infrared and color picture. (part maker's document) | true (measured) | does not apply | no (part maker's document) | Hiwonder's code |
| align_mode | /aurora/aurora | If true, color, depth and infrared pictures are brought into line with each other. (part maker's document) | true (measured) | does not apply | no (part maker's document) | Hiwonder's code |
| laser_power | /aurora/aurora | Sets the camera for its surroundings: 1 automatic, 2 indoor, 3 outdoor. (part maker's document) | 1.0 (measured) | does not apply | no (part maker's document) | Hiwonder's code |
| minimum_filter_depth_value | /aurora/aurora | Depth values below this one are left out. (part maker's document) | 150 (measured) | mm (part maker's document) | no (part maker's document) | Hiwonder's code |
| maximum_filter_depth_value | /aurora/aurora | Depth values above this one are left out. (part maker's document) | 4000 (measured) | mm (part maker's document) | no (part maker's document) | Hiwonder's code |
| resolution_mode_index | /aurora/aurora | Which of the camera's three picture sizes is used: 0 is 320x200, 1 is 480x300 and 2 is 640x400. (measured) | 2 (measured) | does not apply | no (part maker's document) | Hiwonder's code |
| log_dir | /aurora/aurora | The folder in which the driver writes its own log and that of the camera's library, deptrum-stream.log. It must end with a slash. (part maker's document) | /tmp/ (measured) | does not apply | no (part maker's document) | Hiwonder's code |
| stream_sdk_log_enable | /aurora/aurora | Whether the camera's library writes its log file. (part maker's document) | true (measured) | does not apply | no (part maker's document) | Hiwonder's code |
| heart_enable | /aurora/aurora | Whether driver and camera exchange a regular sign of life. If it fails, the driver only writes a warning to its log. (part maker's document) | false (measured) | does not apply | no (part maker's document) | Hiwonder's code |
| update_file_path | /aurora/aurora | Leave it empty. With the path of a file, the driver writes this file into the camera as firmware when it starts, and then ends. (part maker's document) | '' (measured) | does not apply | no (part maker's document) | Hiwonder's code |
| device_numbers | /aurora/aurora | How many cameras are opened by programs that wait for each other; with 1 the program does not wait. (part maker's document) | 1 | does not apply | no (part maker's document) | measured |
| serial_number | /aurora/aurora | Chooses the camera by its serial number. Empty: the first camera that can be opened is used. (part maker's document) | '' | does not apply | no (part maker's document) | measured |
| frame_id | /static_transform_publisher_&lt;random> | The frame in which the position and turn below are given: the camera as named in the robot model. (part maker's document) | depth_cam_link | does not apply | no (part maker's document) | measured |
| child_frame_id | /static_transform_publisher_&lt;random> | The name of the frame that this node adds, for the depth camera. (part maker's document) | depth_camera_link | does not apply | no (part maker's document) | measured |
| translation.x | /static_transform_publisher_&lt;random> | How far the added frame is shifted along x. (part maker's document) | 0.0 | m | no (part maker's document) | measured |
| translation.y | /static_transform_publisher_&lt;random> | How far the added frame is shifted along y. (part maker's document) | 0.0 | m | no (part maker's document) | measured |
| translation.z | /static_transform_publisher_&lt;random> | How far the added frame is shifted along z. (part maker's document) | 0.0 | m | no (part maker's document) | measured |
| rotation.x | /static_transform_publisher_&lt;random> | The x part of the turn of the added frame, as a quaternion. (part maker's document) | -0.49999984146591736 | does not apply | no (part maker's document) | measured |
| rotation.y | /static_transform_publisher_&lt;random> | The y part of the turn of the added frame, as a quaternion. (part maker's document) | 0.49960183664463337 | does not apply | no (part maker's document) | measured |
| rotation.z | /static_transform_publisher_&lt;random> | The z part of the turn of the added frame, as a quaternion. (part maker's document) | -0.49999984146591736 | does not apply | no (part maker's document) | measured |
| rotation.w | /static_transform_publisher_&lt;random> | The w part of the turn of the added frame, as a quaternion. (part maker's document) | 0.5003981633553667 | does not apply | no (part maker's document) | measured |
| frame_id | /static_transform_publisher_&lt;random> | The frame in which the position and turn below are given: the camera as named in the robot model. (part maker's document) | depth_cam_link | does not apply | no (part maker's document) | measured |
| child_frame_id | /static_transform_publisher_&lt;random> | The name of the frame that this node adds, for the color camera. (part maker's document) | rgb_camera_link | does not apply | no (part maker's document) | measured |
| translation.x | /static_transform_publisher_&lt;random> | How far the added frame is shifted along x. (part maker's document) | 0.0 | m | no (part maker's document) | measured |
| translation.y | /static_transform_publisher_&lt;random> | How far the added frame is shifted along y. (part maker's document) | 0.0 | m | no (part maker's document) | measured |
| translation.z | /static_transform_publisher_&lt;random> | How far the added frame is shifted along z. (part maker's document) | 0.0 | m | no (part maker's document) | measured |
| rotation.x | /static_transform_publisher_&lt;random> | The x part of the turn of the added frame, as a quaternion. (part maker's document) | -0.49999984146591736 | does not apply | no (part maker's document) | measured |
| rotation.y | /static_transform_publisher_&lt;random> | The y part of the turn of the added frame, as a quaternion. (part maker's document) | 0.49960183664463337 | does not apply | no (part maker's document) | measured |
| rotation.z | /static_transform_publisher_&lt;random> | The z part of the turn of the added frame, as a quaternion. (part maker's document) | -0.49999984146591736 | does not apply | no (part maker's document) | measured |
| rotation.w | /static_transform_publisher_&lt;random> | The w part of the turn of the added frame, as a quaternion. (part maker's document) | 0.5003981633553667 | does not apply | no (part maker's document) | measured |

- **ir_enable:** Another source says: the maker's public code (aurora930.launch.py) sets it to true; the launch file on the examined robot sets false
- **exposure_enable:** On the examined robot this is true, so the exposure is fixed at 1.0 ms whatever the light.
- **minimum_filter_depth_value:** With the values of the maker's launch file, distances from 0.15 m to 4 m are kept. The driver's document says that camera firmware 1.7.3 does not follow values from 150 to 300; the examined camera has 2.0.8.
- **frame_id:** The end of this node's name is random and is new after every start; ask for the node by the frame it publishes.
- **rotation.x:** The launch file gives the turn as yaw -1.57, pitch 0 and roll -1.57 rad. That is a little less than a quarter turn, so the four parts are not exactly 0.5.
<!-- END GENERATED -->

</details>

### Motion sensor

A reading of the [motion sensor](../hardware/imu.md) passes three nodes. The board driver (`/ros_robot_controller`) writes the frame name `imu_link` into it. `/imu_calib` corrects the acceleration with the values of a stored
calibration. It also works out the resting value of the turning rates from its first 100 readings, so [keep the robot still](../hardware/imu.md#how-a-turn-reaches-your-program) while its programs start.

`/imu_filter` then works out the orientation, that is, how the body is turned and tilted. Its `gain`, 0.1 as shipped, is the one to try: raise it and the orientation settles faster but is noisier, lower it and it is slower but smoother.

<details>
<summary>Every parameter from the motion sensor's reading to the orientation</summary>

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,node,effect,running_value,unit,live_change,known_by where=page:hardware/imu.md,has_effect:yes sort=node -->
| Parameter | Node | Effect | Value on the running robot | Unit | Can change while running | Known by |
|---|---|---|---|---|---|---|
| calib_file | /imu_calib | The file with the corrections (a 3 by 3 matrix and three offsets) that the program applies to the acceleration. (part maker's document) | /home/ubuntu/ros2_ws/src/peripherals/config/imu_calib.yaml | does not apply | no (part maker's document) | measured |
| calibrate_gyros | /imu_calib | If true, the program works out the resting value of the turning rates from its first readings and subtracts it from then on, so the robot must stand still when the program starts. (part maker's document) | true | does not apply | no (part maker's document) | measured |
| gyro_calib_samples | /imu_calib | The number of readings at the start from which the resting value of the turning rates is worked out. (part maker's document) | 100 | messages | no (part maker's document) | measured |
| queue_size | /imu_calib | How many messages the program's input and output queues hold. (part maker's document) | 5 | messages | no (part maker's document) | measured |
| constant_dt | /imu_filter | The time step between two readings that the filter assumes; 0.0 means that it is taken from the time stamps of the messages. | 0.0 (measured) | s | no | part maker's document |
| declination | /imu_filter | The angle between magnetic and true north, subtracted from the heading. | 0.0 (measured) | rad | no | part maker's document |
| fixed_frame | /imu_filter | The name of the fixed frame in the transform that the filter publishes if publish_tf is true. | imu_link (measured) | does not apply | no | part maker's document |
| gain | /imu_filter | How strongly the acceleration corrects the orientation. A higher value settles faster and is noisier; a lower one is slower and smoother. | 0.1 (measured) | does not apply | yes | part maker's document |
| mag_bias_x | /imu_filter | The offset subtracted from the x value of a compass reading. It has no effect while use_mag is false. | 0.0 (measured) | unknown (look it up in the part maker's documents) | yes | part maker's document |
| mag_bias_y | /imu_filter | The offset subtracted from the y value of a compass reading. It has no effect while use_mag is false. | 0.0 (measured) | unknown (look it up in the part maker's documents) | yes | part maker's document |
| mag_bias_z | /imu_filter | The offset subtracted from the z value of a compass reading. It has no effect while use_mag is false. | 0.0 (measured) | unknown (look it up in the part maker's documents) | yes | part maker's document |
| orientation_stddev | /imu_filter | The standard deviation of the orientation that the filter reports; its square goes into the orientation covariance of the messages on /imu. It does not change the orientation itself. | 0.05 (measured) | rad | yes | part maker's document |
| publish_debug_topics | /imu_filter | If true, the filter publishes extra topics for finding faults. | false (measured) | does not apply | no | part maker's document |
| publish_tf | /imu_filter | If true, the filter also publishes the orientation as a transform. | false (measured) | does not apply | no | part maker's document |
| remove_gravity_vector | /imu_filter | If true, gravity is taken out of the acceleration in the messages on /imu. False means that the acceleration on /imu includes gravity. | false (measured) | does not apply | no | part maker's document |
| reverse_tf | /imu_filter | If true, the transform is published in the opposite direction; it matters only if publish_tf is true. | false (measured) | does not apply | no | part maker's document |
| stateless | /imu_filter | If true, each orientation is worked out from one reading alone, without the filter. | false (measured) | does not apply | no | part maker's document |
| use_mag | /imu_filter | If true, the filter waits for and uses compass readings. False means that the heading is not a compass direction. | false (measured) | does not apply | no | part maker's document |
| world_frame | /imu_filter | Which way the axes of the world point: enu is east, north, up; ned is north, east, down; nwu is north, west, up. | enu (measured) | does not apply | no | part maker's document |
| yaw_offset | /imu_filter | An angle added to the heading. | 0.0 (measured) | rad | no | part maker's document |
| zeta | /imu_filter | How strongly the filter corrects a slow drift of the turning-rate sensor. | 0.0 (measured) | rad/s | yes | part maker's document |
| imu_frame | /ros_robot_controller | The name of the coordinate frame written into the header of every message on /ros_robot_controller/imu_raw. | imu_link (measured) | does not apply | no | Hiwonder's code |

- **calib_file:** If the file cannot be read, the program ends.
- **calibrate_gyros:** Until the resting value has been worked out, the program publishes nothing.
<!-- END GENERATED -->

</details>

### Position filter

The orientation goes on to the position filter, `/ekf_filter_node`, which publishes an estimate of the robot's movement on `/odom`. As shipped the filter takes only the heading and the turning rate from the motion sensor. Its second input, `odom0`, gets nothing after a normal start, so
[`/odom` does not follow the walking](sensor-interfaces.md#the-odometry-topic-does-not-follow-the-walking). Because `two_d_mode` is true, `/odom` never shows the body's height, roll or pitch either; take the tilt from `/imu`.

<details>
<summary>Every parameter of the position filter</summary>

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,effect,running_value,unit,live_change,known_by where=node:/ekf_filter_node,has_effect:yes sort=name -->
| Parameter | Effect | Value on the running robot | Unit | Can change while running | Known by |
|---|---|---|---|---|---|
| base_link_frame | The name of the frame fixed to the robot. | base_footprint (measured) | does not apply | no | part maker's document |
| base_link_frame_output | The name of the robot's frame in what the filter puts out, if it is to differ from base_link_frame. | base_footprint (measured) | does not apply | no | part maker's document |
| control_timeout | After this time without a velocity command the filter stops using the last one. It has an effect only if use_control is true. | 0.2 (measured) | s | no | part maker's document |
| debug | If true, the filter writes a very large amount of detail to a file. | false (measured) | does not apply | no | part maker's document |
| diagnostic_updater.period | The time between two diagnostic messages. (part maker's document) | 1.0 | s (part maker's document) | no (part maker's document) | measured |
| disabled_at_startup | If true, the filter does not run until it is switched on. | false (measured) | does not apply | no | part maker's document |
| dynamic_process_noise_covariance | If true, process_noise_covariance is scaled with the robot's speed, so that the uncertainty stops growing while the robot stands. | false (measured) | does not apply | no | part maker's document |
| frequency | How often the filter puts out an estimate. It starts only after its first input message. | 30.0 (measured) | Hz | no | part maker's document |
| gravitational_acceleration | The gravity that is subtracted if imu0_remove_gravitational_acceleration is true. | 9.80665 (measured) | m/s^2 | no | part maker's document |
| history_length | How far back the filter can go; used only if smooth_lagged_data is true. | 0.0 (measured) | s | no | part maker's document |
| imu0 | The topic from which the filter takes IMU messages: /imu, the output of the orientation filter. | imu (measured) | does not apply | no | part maker's document |
| imu0_config | Which values of the IMU messages the filter uses: here the heading and the turning rate about the vertical axis. The 15 places are x, y, z, roll, pitch, yaw, their six rates in the same order, and the three accelerations. | [false, false, false, false, false, true, false, false, false, false, false, true, false, false, false] (measured) | does not apply | no | part maker's document |
| imu0_differential | If true, the orientation from the IMU is turned into turning rates before it is used. | false (measured) | does not apply | no | part maker's document |
| imu0_linear_acceleration_rejection_threshold | An acceleration from the IMU that is farther than this from the estimate is thrown away. The default is the largest number there is, so nothing is thrown away. | 1.7976931348623157e+308 (measured) | Mahalanobis distance | no | part maker's document |
| imu0_pose_rejection_threshold | An orientation from the IMU that is farther than this from the estimate is thrown away. The default is the largest number there is, so nothing is thrown away. | 1.7976931348623157e+308 (measured) | Mahalanobis distance | no | part maker's document |
| imu0_queue_size | How many IMU messages can wait between two steps of the filter. | 10 (measured) | messages | no | part maker's document |
| imu0_relative | If true, the heading is taken relative to the first IMU message, so the heading of /odom starts near 0. | true (measured) | does not apply | no | part maker's document |
| imu0_remove_gravitational_acceleration | If true, gravity is subtracted from the acceleration before the filter uses it. As shipped imu0_config uses no acceleration, so this changes nothing. | true (measured) | does not apply | no | part maker's document |
| imu0_twist_rejection_threshold | A turning rate from the IMU that is farther than this from the estimate is thrown away. The default is the largest number there is, so nothing is thrown away. | 1.7976931348623157e+308 (measured) | Mahalanobis distance | no | part maker's document |
| imu1 | The topic of a second IMU. The filter looks for the next free name of each kind; as shipped there is none. | not set (measured) | does not apply | no | part maker's document |
| initial_estimate_covariance | How uncertain the starting state is. Small values make the filter slow to move away from its start. The 15 places are x, y, z, roll, pitch, yaw, their six rates in the same order, and the three accelerations. | a 15 by 15 matrix, zero except for its diagonal: 1e-09 everywhere (measured) | does not apply | no | part maker's document |
| initial_state | The state the filter starts from. The 15 places are x, y, z, roll, pitch, yaw, their six rates in the same order, and the three accelerations. Not set means that it starts at zero. | not set (measured) | does not apply | no | part maker's document |
| map_frame | The name of the frame of a map. The filter publishes it only if world_frame has the same name, which is not so as shipped. | map (measured) | does not apply | no | part maker's document |
| odom0 | The topic from which the filter takes odometry. After a normal start nothing publishes on it. | odom_rf2o (measured) | does not apply | no | part maker's document |
| odom0_config | Which values of the odometry messages the filter uses: here the forward speed and the turning rate. The 15 places are x, y, z, roll, pitch, yaw, their six rates in the same order, and the three accelerations. | [false, false, false, false, false, false, true, false, false, false, false, true, false, false, false] (measured) | does not apply | no | part maker's document |
| odom0_differential | If true, positions from this input are turned into speeds before they are used. | false (measured) | does not apply | no | part maker's document |
| odom0_pose_rejection_threshold | A position from this input that is farther than this from the estimate is thrown away. The default is the largest number there is, so nothing is thrown away. | 1.7976931348623157e+308 (measured) | Mahalanobis distance | no | part maker's document |
| odom0_queue_size | How many messages of this input can wait between two steps of the filter. | 10 (measured) | messages | no | part maker's document |
| odom0_relative | If true, positions from this input are taken relative to its first message. | false (measured) | does not apply | no | part maker's document |
| odom0_twist_rejection_threshold | A speed from this input that is farther than this from the estimate is thrown away. The default is the largest number there is, so nothing is thrown away. | 1.7976931348623157e+308 (measured) | Mahalanobis distance | no | part maker's document |
| odom1 | The topic of a second odometry input. The filter looks for the next free name of each kind; as shipped there is none. | not set (measured) | does not apply | no | part maker's document |
| odom_frame | The name of the frame in which positions are smooth but drift over time. | odom (measured) | does not apply | no | part maker's document |
| permit_corrected_publication | If true, the filter publishes a corrected estimate for a time it has already reported when a late message arrives. | false (measured) | does not apply | no | part maker's document |
| pose0 | The topic of an input that gives only a position. The filter looks for the next free name of each kind; as shipped there is none. | not set (measured) | does not apply | no | part maker's document |
| predict_to_current_time | If true, each estimate is carried forward to the present; if false, only to the time of the newest message. | false (measured) | does not apply | no | part maker's document |
| print_diagnostics | If true, the filter adds messages about its settings and inputs to what it publishes on /diagnostics. With false it still reports there how often it puts out an estimate. | false (measured) | does not apply | no | part maker's document |
| process_noise_covariance | How uncertain the filter's own prediction becomes with time. The larger a value is compared with the uncertainty of an input, the faster the estimate follows that input. The 15 places are x, y, z, roll, pitch, yaw, their six rates in the same order, and the three accelerations. | a 15 by 15 matrix, zero except for its diagonal: [0.05, 0.05, 0.06, 0.03, 0.03, 0.06, 0.025, 0.025, 0.04, 0.01, 0.01, 0.2, 0.01, 0.01, 0.015] (measured) | does not apply | no | part maker's document |
| publish_acceleration | If true, the filter also publishes its estimate of the acceleration. | false (measured) | does not apply | no | part maker's document |
| publish_tf | If true, the filter publishes the transform from world_frame to base_link_frame on /tf. | true (measured) | does not apply | no | part maker's document |
| reset_on_time_jump | If true, the filter starts afresh when the time in its messages jumps back; made for replaying recordings. | false (measured) | does not apply | no | part maker's document |
| sensor_timeout | After this time without an input the filter goes on by prediction alone. | 0.1 (measured) | s | no | part maker's document |
| smooth_lagged_data | If true, the filter goes back in time when a late message arrives and works its way forward again. | false (measured) | does not apply | no | part maker's document |
| tf_prefix | Text put before every frame name of the filter. | not set (measured) | does not apply | no | part maker's document |
| transform_time_offset | Time added to the stamp of the published transform. | 0.0 (measured) | s | no | part maker's document |
| transform_timeout | How long the filter waits for a transform that it needs; 0.0 means it takes the newest one and does not wait. | 0.0 (measured) | s | no | part maker's document |
| twist0 | The topic of an input that gives only speeds. The filter looks for the next free name of each kind; as shipped there is none. | not set (measured) | does not apply | no | part maker's document |
| two_d_mode | If true, height, roll and pitch and their rates are held at zero, so the filter follows only movement on a flat floor. | true (measured) | does not apply | no | part maker's document |
| use_control | If true, the filter also uses the velocity commands on /controller/cmd_vel to predict the movement. | false (measured) | does not apply | no | part maker's document |
| world_frame | The frame against which the estimate is given; it decides which transform the filter publishes. As shipped that is odom to base_footprint. | odom (measured) | does not apply | no | part maker's document |

- **debug:** The settings file names a debug file whose path is only a placeholder, /path/to/debug/file.txt; name a real one before setting this to true.
- **odom0:** The maker's mapping launch file starts the program that publishes /odom_rf2o, rf2o_laser_odometry; the normal start does not. On 2026-12-29 the topic had one subscriber and no publisher.
- **print_diagnostics:** The filter's document reads as if false gave no messages. On 2026-12-29 the value was false and /diagnostics still carried one message a second.
- **process_noise_covariance:** Only the twelfth place, the turning rate about the vertical axis, differs from the program's default: 0.2 in place of 0.02.
- **two_d_mode:** Because of this setting /odom never shows the body's height, roll or pitch; take the tilt from /imu.
- **use_control:** The settings file also gives control_config and the limits and gains of acceleration; the filter reads those only if use_control is true, so the running node does not list them.
<!-- END GENERATED -->

</details>

### Robot model

To know where a sensor or a foot is, a program needs more than the sensors: it needs the place of every body part. Two public nodes work it out from the last commanded joint angles, not from measured ones. The first, `/joint_state_publisher`, publishes the positions of the model's joints; its `rate` is in Hz.

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,effect,running_value where=node:/joint_state_publisher,has_effect:yes sort=name -->
| Parameter | Effect | Value on the running robot |
|---|---|---|
| delta | If above 0, the node moves every joint by this much in each message, for a demonstration without a robot. (part maker's document) | 0.0 |
| publish_default_efforts | If true, a default force is published for every joint. (part maker's document) | false |
| publish_default_positions | If true, joints for which no position has arrived are published too, at a default position. (part maker's document) | true |
| publish_default_velocities | If true, a default speed is published for every joint. (part maker's document) | false |
| rate | How often the node publishes on /joint_states. (part maker's document) | 20.0 |
| source_list | The topics from which the node takes joint positions. It joins them into the messages on /joint_states. (part maker's document) | [/controller_manager/joint_states] |
| use_mimic_tags | If true, joints that the robot model marks as following another joint are moved with it. (part maker's document) | true |
| use_smallest_joint_limits | If true, the narrower limits in the robot model's safety entries are respected. (part maker's document) | true |
<!-- END GENERATED -->

The second, `/robot_state_publisher`, works out the frames from them. All four of its parameters take a new value while it runs; `publish_frequency` is in Hz.

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,effect,running_value where=node:/robot_state_publisher,has_effect:yes sort=name -->
| Parameter | Effect | Value on the running robot |
|---|---|---|
| frame_prefix | Text put before every frame name that the node publishes. (part maker's document) | '' |
| ignore_timestamp | If true, joint positions are used even if their time stamp is not newer than the last. (part maker's document) | false |
| publish_frequency | The highest rate at which the transforms of the moving joints are published on /tf. (part maker's document) | 20.0 |
| robot_description | The robot model from which the node works out where every part of the robot is. A changed model is published again on /robot_description. (part maker's document) | the whole robot model as XML text |

- **robot_description:** The launch file makes the text from rospider_description/urdf/rospider.xacro when the robot starts. Joints and links of the model are on the mechanical page.
<!-- END GENERATED -->

### Bridge for programs without ROS 2

All programs so far speak ROS 2. For web pages and programs that do not, `/rosbridge_websocket` passes messages on, on port 9090, and `/rosapi` tells them what exists. As shipped the bridge answers service calls one after the other, so a slow service holds up the next call.
How to use the bridge is on [network services](network-services.md).

<details>
<summary>Parameters of the bridge and of `/rosapi`</summary>

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,node,effect,running_value,unit,live_change,known_by where=page:api/network-services.md,has_effect:yes sort=node -->
| Parameter | Node | Effect | Value on the running robot | Unit | Can change while running | Known by |
|---|---|---|---|---|---|---|
| params_timeout | /rosapi | How long the node waits for another node's answer about a parameter. | 5.0 (measured) | s | no | part maker's document |
| use_private_service_names | /rosapi | If true, the node's services are named after the node itself; if false, their names begin with /rosapi/. | false (measured) | does not apply | no | part maker's document |
| port | /rosbridge_websocket | The port that the server asks for. | 9090 (measured) | does not apply | no | part maker's document |
| url_path | /rosbridge_websocket | The path in the address that a client opens. | / (measured) | does not apply | no | part maker's document |
| retry_startup_delay | /rosbridge_websocket | How long the server waits before it tries again when it cannot open its port. | 5.0 (measured) | s | no | part maker's document |
| fragment_timeout | /rosbridge_websocket | How long the server keeps the parts of a message that arrives in pieces and is not complete. | 600 (measured) | s | no | part maker's document |
| delay_between_messages | /rosbridge_websocket | A pause after every message that the server sends to a client. | 0 (measured) | s | no | part maker's document |
| max_message_size | /rosbridge_websocket | The size above which a message to a client is cut into pieces. | 10000000 (measured) | bytes | no | part maker's document |
| unregister_timeout | /rosbridge_websocket | How long the server keeps a topic open for publishing after the last client that published on it has gone. | 10.0 (measured) | s | no | part maker's document |
| use_compression | /rosbridge_websocket | If true, messages to clients are compressed. | false (measured) | does not apply | no | part maker's document |
| call_services_in_new_thread | /rosbridge_websocket | If true, several service calls can run at once; if false, one waits for the other. | false (measured) | does not apply | no | part maker's document |
| default_call_service_timeout | /rosbridge_websocket | The time allowed for a service call that names none itself; 0.0 means no limit. | 0.0 (measured) | s | no | part maker's document |
| send_action_goals_in_new_thread | /rosbridge_websocket | If true, several action goals can run at once; if false, one waits for the other. | false (measured) | does not apply | no | part maker's document |
| bson_only_mode | /rosbridge_websocket | If true, every message is sent as BSON, a binary form of JSON, in place of text. | false (measured) | does not apply | no | part maker's document |
| websocket_ping_interval | /rosbridge_websocket | How often the server sends a ping to a client to see whether the connection still stands; 0 means never. (inferred) | 0 (measured) | s | no | part maker's document |
| websocket_ping_timeout | /rosbridge_websocket | How long the server waits for the answer to a ping before it closes the connection. (inferred) | 30 (measured) | s | no | part maker's document |

- **call_services_in_new_thread:** While a slow service is being answered, a second service call through the bridge waits.
<!-- END GENERATED -->

</details>

### Example programs

The nodes so far run after a normal start; the maker's examples run only when you start them. You set most of their parameters with the launch argument of the same name, so no file has to change.

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

The first table is for the [walking examples](../rebuild/example-programs-body-and-vision.md), which begin to walk without being asked.

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,node,effect,shipped_value,unit where=page:rebuild/example-programs-body-and-vision.md,has_effect:yes sort=node -->
| Parameter | Node | Effect | Value as shipped | Unit |
|---|---|---|---|---|
| direction | /diagonally | The direction of the walk, from straight ahead to the left. | 45 | degrees |
| period | /speed_control | The time of one step. | 1 | s |
| stride | /speed_control | The stride of the walk. | 15 | mm |

- **direction, period, stride:** Give a whole number: the program declares it as one, and rclpy refuses any other type, which ends the program (read in the code of rclpy; not tried).
<!-- END GENERATED -->

The [camera examples](../rebuild/example-programs-camera-pictures.md) look for a color or a tag in the picture. Know `start` of `/color_track` before you run it: as shipped it is true, so the arm follows a red object at once.
The settings under `roi_circle` and `roi_rect` choose the part of the picture that is searched, and come from the file `example/config/roi.yaml`. As shipped they reach from 0 to 640 and from 0 to 480 pixels, which is more than the camera's whole picture of 640 x 400.

<details>
<summary>Every parameter of the color and tag examples</summary>

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,node,effect,shipped_value,unit,known_by where=page:rebuild/example-programs-camera-pictures.md,has_effect:yes sort=node -->
| Parameter | Node | Effect | Value as shipped | Unit | Known by |
|---|---|---|---|---|---|
| enable_display | /apriltag_detect | If true, the program opens a window with its picture. | true | does not apply | Hiwonder's code |
| model | /ar | What is drawn on the tag. | bicycle | does not apply | Hiwonder's code |
| enable_display | /color_detect | If true, the program opens a window with its picture. | false | does not apply | Hiwonder's code |
| enable_roi_display | /color_detect | If true, the searched part is drawn into the picture as a thin yellow box, for the kinds rect and circle. | false | does not apply | Hiwonder's code |
| roi_circle.x_min | /color_detect | One edge of the part of the picture searched for colors of the kind circle. | 0 | pixels | Hiwonder's code |
| roi_circle.x_max | /color_detect | One edge of the part of the picture searched for colors of the kind circle. | 640 | pixels | Hiwonder's code |
| roi_circle.y_min | /color_detect | One edge of the part of the picture searched for colors of the kind circle. | 0 | pixels | Hiwonder's code |
| roi_circle.y_max | /color_detect | One edge of the part of the picture searched for colors of the kind circle. | 480 | pixels | Hiwonder's code |
| roi_rect.x_min | /color_detect | One edge of the part of the picture searched for colors of the kind rect. | 0 | pixels | Hiwonder's code |
| roi_rect.x_max | /color_detect | One edge of the part of the picture searched for colors of the kind rect. | 640 | pixels | Hiwonder's code |
| roi_rect.y_min | /color_detect | One edge of the part of the picture searched for colors of the kind rect. | 0 | pixels | Hiwonder's code |
| roi_rect.y_max | /color_detect | One edge of the part of the picture searched for colors of the kind rect. | 480 | pixels | Hiwonder's code |
| color | /color_position | The color to look for. | red | does not apply | Hiwonder's code |
| start | /color_track | If true, the program chooses red and follows it at once; if false, it waits for /color_track/set_color and /color_track/start. | true | does not apply | Hiwonder's code |
| target_tag | /object_tracking | The number of the tag to follow. | 1 | does not apply | Hiwonder's code |

- **enable_display:** The launch files of apriltag_position and apriltag_track pass false.
- **model:** Any other name ends the program at its start.
- **enable_display:** color_track_node.launch.py passes true.
<!-- END GENERATED -->

</details>

### Voice programs

The voice programs let the robot obey spoken orders. They run only when a voice device of the maker's is connected, or when you start them.

<!-- BEGIN GENERATED hazards id=voice-device-moves-robot form=short -->
- HAZARD: If the maker's voice device is plugged in, every start of the robot also starts a program that walks on spoken words. ([full text](using-display-and-controls.md#spoken-orders))
<!-- END GENERATED -->

The parameter to know is `appid` of `/voice_control`: it takes your own application number from the speech service iFLYTEK, and the speech model must be made for the same number.
The one that moves something is `move`: if it is true, `/voice_control_move` puts the legs in the standard stance once when it starts. It is true when you start its launch file by hand, and false when the robot starts it at power-on. What the programs do is on [voice programs](../rebuild/voice-programs.md).

<details>
<summary>The other parameters of the voice programs</summary>

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,node,effect,shipped_value,unit,known_by where=page:rebuild/voice-programs.md,has_effect:yes sort=node -->
| Parameter | Node | Effect | Value as shipped | Unit | Known by |
|---|---|---|---|---|---|
| confidence | /asr_node | With the six-microphone array: how sure the recognition must be before an order counts. | 18 | does not apply | Hiwonder's code |
| seconds_per_order | /asr_node | With the six-microphone array: how long the program listens for one order at most. | 15 | s | Hiwonder's code |
| port | /asr_node | With the WonderEcho Pro: its serial port. | /dev/ring_mic | does not apply | Hiwonder's code |
| mic_type | /awake_node | The kind of microphones named to the array when enable_setting is true. | mic6_circle | does not apply | Hiwonder's code |
| port | /awake_node | The serial port of the array. | /dev/ring_mic | does not apply | Hiwonder's code |
| enable_setting | /awake_node | If true, the program sets the kind of microphones and the wake word in the array at its start, which takes more than 30 s. | false | does not apply | Hiwonder's code |
| awake_word | /awake_node | The wake word written into the array when enable_setting is true. | hello hi wonder | does not apply | Hiwonder's code |
| source_path | /voice_control | The folder that holds the folders config and audio. | /home/ubuntu/ros2_ws/src/xf_mic_asr_offline | does not apply | Hiwonder's code |
| move | /voice_control_move | If true, the program takes the standard stance once at its start. From the first word on it acts as if it were true. | true | does not apply | Hiwonder's code |
| delay | /voice_control_move | A wait after the voice unit is ready and before the program obeys. | 0 | s | Hiwonder's code |

- **enable_setting:** The start at power-on, startup_test.launch.py, sets enable_setting to true.
<!-- END GENERATED -->

</details>

## Reference

The sections above say what each parameter does. The tables here answer the other questions: who sets it, what it may be, and where its own documentation is.

### Where each value comes from

For one parameter this table sets three different facts side by side: the default in the code, the value as shipped with the file that sets it, and the value read from the running node. Use it
to find the file to change; where the last two values differ from the default, a file or a launch argument has replaced it.

<details>
<summary>Default, shipped value, file and running value of the parameters on this page</summary>

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=node,name,default_in_code,shipped_value,set_in,running_value,known_by sort=node notes=no -->
| Node | Parameter | Default in code | Value as shipped | Set in | Value on the running robot | Known by |
|---|---|---|---|---|---|---|
| /LD19 | product_name | '' | LDLiDAR_LD19 (Hiwonder's code) | peripherals/launch/include/ld19.launch.py | unknown (read it from the robot while it is switched on) | part maker's document |
| /LD19 | topic_name | '' | scan (Hiwonder's code) | peripherals/launch/include/ld19.launch.py | unknown (read it from the robot while it is switched on) | part maker's document |
| /LD19 | frame_id | base_laser | lidar_frame (Hiwonder's code) | peripherals/launch/include/ld19.launch.py | unknown (read it from the robot while it is switched on) | part maker's document |
| /LD19 | port_name | '' | does not apply | peripherals/launch/include/ld19.launch.py | does not apply | part maker's document |
| /LD19 | port_baudrate | unknown (read it from the robot while it is switched on) | does not apply | peripherals/launch/include/ld19.launch.py | does not apply | part maker's document |
| /LD19 | laser_scan_dir | true | true (Hiwonder's code) | peripherals/launch/include/ld19.launch.py | unknown (read it from the robot while it is switched on) | part maker's document |
| /LD19 | enable_angle_crop_func | false | true (Hiwonder's code) | peripherals/launch/include/ld19.launch.py | unknown (read it from the robot while it is switched on) | part maker's document |
| /LD19 | angle_crop_min | 0.0 | 120.0 (Hiwonder's code) | peripherals/launch/include/ld19.launch.py | unknown (read it from the robot while it is switched on) | part maker's document |
| /LD19 | angle_crop_max | 0.0 | 240.0 (Hiwonder's code) | peripherals/launch/include/ld19.launch.py | unknown (read it from the robot while it is switched on) | part maker's document |
| /apriltag_detect | enable_display | does not apply | true | launch argument enable_display of apriltag_recognition.launch.py | does not apply | Hiwonder's code |
| /ar | model | does not apply | bicycle | launch argument model of ar.launch.py | does not apply | Hiwonder's code |
| /asr_node | confidence | 18 | 18 | xf_mic_asr_offline/launch/mic_init.launch.py, argument confidence | not recorded | Hiwonder's code |
| /asr_node | seconds_per_order | 3 | 15 | xf_mic_asr_offline/launch/mic_init.launch.py, argument seconds_per_order | not recorded | Hiwonder's code |
| /asr_node | port | /dev/ring_mic | /dev/ring_mic | xf_mic_asr_offline/launch/mic_init.launch.py | not recorded | Hiwonder's code |
| /aurora/aurora | rgb_enable | true (part maker's document) | true | peripherals/launch/include/aurora930_launch.py, argument rgb_enable | true (measured) | Hiwonder's code |
| /aurora/aurora | depth_enable | true (part maker's document) | true | peripherals/launch/include/aurora930_launch.py, argument depth_enable | true (measured) | Hiwonder's code |
| /aurora/aurora | ir_enable | true (part maker's document) | false | peripherals/launch/include/aurora930_launch.py, argument ir_enable | false (measured) | Hiwonder's code |
| /aurora/aurora | point_cloud_enable | true (part maker's document) | true | peripherals/launch/include/aurora930_launch.py, argument point_cloud_enable | true (measured) | Hiwonder's code |
| /aurora/aurora | rgbd_enable | false (part maker's document) | true | peripherals/launch/include/aurora930_launch.py, argument rgbd_enable | true (measured) | Hiwonder's code |
| /aurora/aurora | boot_order | 1 (part maker's document) | 1 | peripherals/launch/include/aurora930_launch.py, argument boot_order | 1 (measured) | Hiwonder's code |
| /aurora/aurora | ir_fps | 15 (part maker's document) | 15 | peripherals/launch/include/aurora930_launch.py, argument ir_fps | 15 (measured) | Hiwonder's code |
| /aurora/aurora | rgb_fps | 25 (part maker's document) | 15 | peripherals/launch/include/aurora930_launch.py, argument rgb_fps | 15 (measured) | Hiwonder's code |
| /aurora/aurora | exposure_enable | false (part maker's document) | true | peripherals/launch/include/aurora930_launch.py, argument exposure_enable | true (measured) | Hiwonder's code |
| /aurora/aurora | exposure_time | 1000 (part maker's document) | 10 | peripherals/launch/include/aurora930_launch.py, argument exposure_time | 10 (measured) | Hiwonder's code |
| /aurora/aurora | gain_enable | false (part maker's document) | true | peripherals/launch/include/aurora930_launch.py, argument gain_enable | true (measured) | Hiwonder's code |
| /aurora/aurora | gain_value | 20 (part maker's document) | 10 | peripherals/launch/include/aurora930_launch.py, argument gain_value | 10 (measured) | Hiwonder's code |
| /aurora/aurora | usb_port_number | '' (part maker's document) | '' | peripherals/launch/include/aurora930_launch.py, argument usb_port_number | '' (measured) | Hiwonder's code |
| /aurora/aurora | threshold_size | 110 (part maker's document) | 110 | peripherals/launch/include/aurora930_launch.py, argument threshold_size | 110 (measured) | Hiwonder's code |
| /aurora/aurora | depth_correction | false (part maker's document) | true | peripherals/launch/include/aurora930_launch.py, argument depth_correction | true (measured) | Hiwonder's code |
| /aurora/aurora | align_mode | false (part maker's document) | true | peripherals/launch/include/aurora930_launch.py, argument align_mode | true (measured) | Hiwonder's code |
| /aurora/aurora | laser_power | 1.0 (part maker's document) | 1.0 | peripherals/launch/include/aurora930_launch.py, argument laser_power | 1.0 (measured) | Hiwonder's code |
| /aurora/aurora | minimum_filter_depth_value | 150 (part maker's document) | 150 | peripherals/launch/include/aurora930_launch.py, argument minimum_filter_depth_value | 150 (measured) | Hiwonder's code |
| /aurora/aurora | maximum_filter_depth_value | 4000 (part maker's document) | 4000 | peripherals/launch/include/aurora930_launch.py, argument maximum_filter_depth_value | 4000 (measured) | Hiwonder's code |
| /aurora/aurora | resolution_mode_index | 0 (part maker's document) | 2 | peripherals/launch/include/aurora930_launch.py, argument resolution_mode_index | 2 (measured) | Hiwonder's code |
| /aurora/aurora | log_dir | /tmp/ (part maker's document) | /tmp/ | peripherals/launch/include/aurora930_launch.py, argument log_dir | /tmp/ (measured) | Hiwonder's code |
| /aurora/aurora | stream_sdk_log_enable | true (part maker's document) | true | peripherals/launch/include/aurora930_launch.py, argument stream_sdk_log_enable | true (measured) | Hiwonder's code |
| /aurora/aurora | heart_enable | false (part maker's document) | false | peripherals/launch/include/aurora930_launch.py, argument heart_enable | false (measured) | Hiwonder's code |
| /aurora/aurora | update_file_path | '' (part maker's document) | '' | peripherals/launch/include/aurora930_launch.py, argument update_file_path | '' (measured) | Hiwonder's code |
| /aurora/aurora | depth_frequency_fusion_threshold | 300.0 (part maker's document) | 300.0 | the maker's launch file does not set it | 300.0 | measured |
| /aurora/aurora | device_numbers | 1 (part maker's document) | 1 | the maker's launch file does not set it | 1 | measured |
| /aurora/aurora | enable_imu | true (part maker's document) | true | the maker's launch file does not set it | true | measured |
| /aurora/aurora | ext_rgb_mode | 0 (part maker's document) | 0 | the maker's launch file does not set it | 0 | measured |
| /aurora/aurora | filter_type | 1 (part maker's document) | 1 | the maker's launch file does not set it | 1 | measured |
| /aurora/aurora | flag_enable | true (part maker's document) | true | the maker's launch file does not set it | true | measured |
| /aurora/aurora | heart_timeout_times | 8 (part maker's document) | 8 | the maker's launch file does not set it | 8 | measured |
| /aurora/aurora | ir_frequency_fusion_threshold | 16 (part maker's document) | 16 | the maker's launch file does not set it | 16 | measured |
| /aurora/aurora | mtof_crop_down | 80 (part maker's document) | 80 | the maker's launch file does not set it | 80 | measured |
| /aurora/aurora | mtof_crop_up | 50 (part maker's document) | 50 | the maker's launch file does not set it | 50 | measured |
| /aurora/aurora | mtof_filter_level | 1 (part maker's document) | 1 | the maker's launch file does not set it | 1 | measured |
| /aurora/aurora | outlier_point_removal_flag | false (part maker's document) | false | the maker's launch file does not set it | false | measured |
| /aurora/aurora | ratio_scatter_filter_threshold | 0.04 (part maker's document) | 0.03999999910593033 | the maker's launch file does not set it | 0.03999999910593033 | measured |
| /aurora/aurora | serial_number | '' (part maker's document) | '' | the maker's launch file does not set it | '' | measured |
| /aurora/aurora | shuffle_enable | false (part maker's document) | false | the maker's launch file does not set it | false | measured |
| /aurora/aurora | slam_mode | 0 (part maker's document) | 0 | the maker's launch file does not set it | 0 | measured |
| /aurora/aurora | stof_filter_level | 1 (part maker's document) | 1 | the maker's launch file does not set it | 1 | measured |
| /aurora/aurora | stof_minimum_range | 10 (part maker's document) | 10 | the maker's launch file does not set it | 10 | measured |
| /aurora/aurora | undistortion_enable | false (part maker's document) | false | the maker's launch file does not set it | false | measured |
| /awake_node | mic_type | mic6_circle | mic6_circle | xf_mic_asr_offline/launch/mic_init.launch.py | not recorded | Hiwonder's code |
| /awake_node | port | /dev/ring_mic | /dev/ring_mic | xf_mic_asr_offline/launch/mic_init.launch.py | not recorded | Hiwonder's code |
| /awake_node | enable_setting | false | false | xf_mic_asr_offline/launch/mic_init.launch.py, argument enable_setting | not recorded | Hiwonder's code |
| /awake_node | awake_word | xiao3 huan4 xiao3 huan4 | hello hi wonder | xf_mic_asr_offline/launch/mic_init.launch.py, argument english_awake_words, or chinese_awake_words if ASR_LANGUAGE is Chinese | not recorded | Hiwonder's code |
| /color_detect | enable_display | does not apply | false | launch argument enable_display of color_detect_node.launch.py | does not apply | Hiwonder's code |
| /color_detect | enable_roi_display | does not apply | false | launch argument enable_roi_display of color_detect_node.launch.py | does not apply | Hiwonder's code |
| /color_detect | use_depth_cam | does not apply | true | launch argument use_depth_cam of color_detect_node.launch.py | does not apply | Hiwonder's code |
| /color_detect | roi_line.roi_up | does not apply | [330, 360, 0, 640] | example/config/roi.yaml | does not apply | Hiwonder's code |
| /color_detect | roi_line.roi_center | does not apply | [390, 420, 0, 640] | example/config/roi.yaml | does not apply | Hiwonder's code |
| /color_detect | roi_line.roi_down | does not apply | [450, 480, 0, 640] | example/config/roi.yaml | does not apply | Hiwonder's code |
| /color_detect | roi_line.scale | does not apply | [0.1, 0.2, 0.7] | example/config/roi.yaml | does not apply | Hiwonder's code |
| /color_detect | roi_circle.x_min | does not apply | 0 | example/config/roi.yaml | does not apply | Hiwonder's code |
| /color_detect | roi_circle.x_max | does not apply | 640 | example/config/roi.yaml | does not apply | Hiwonder's code |
| /color_detect | roi_circle.y_min | does not apply | 0 | example/config/roi.yaml | does not apply | Hiwonder's code |
| /color_detect | roi_circle.y_max | does not apply | 480 | example/config/roi.yaml | does not apply | Hiwonder's code |
| /color_detect | roi_rect.x_min | does not apply | 0 | example/config/roi.yaml | does not apply | Hiwonder's code |
| /color_detect | roi_rect.x_max | does not apply | 640 | example/config/roi.yaml | does not apply | Hiwonder's code |
| /color_detect | roi_rect.y_min | does not apply | 0 | example/config/roi.yaml | does not apply | Hiwonder's code |
| /color_detect | roi_rect.y_max | does not apply | 480 | example/config/roi.yaml | does not apply | Hiwonder's code |
| /color_position | color | does not apply | red | launch argument color of color_position.launch.py | does not apply | Hiwonder's code |
| /color_track | start | does not apply | true | launch argument start of color_track_node.launch.py | does not apply | Hiwonder's code |
| /controller | odom_enable | false | false | nothing sets it; the program's default applies | false (measured) | Hiwonder's code |
| /controller | tf_prefix | '' | '' | nothing sets it; the program's default applies | '' (measured) | Hiwonder's code |
| /controller_manager | base_frame | does not apply | base_footprint | driver/controller/launch/controller.launch.py, argument base_frame, handed to servo_controller.launch.py | base_footprint (measured) | Hiwonder's code |
| /controller_manager | leg_controller.joint_controllers | does not apply | [coxa_LF_joint, femur_LF_joint, tibla_LF_joint, coxa_LM_joint, femur_LM_joint, tibla_LM_joint, coxa_LR_joint, femur_LR_joint, tibla_LR_joint, coxa_RF_joint, femur_RF_joint, tibla_RF_joint, coxa_RM_joint, femur_RM_joint, tibla_RM_joint, coxa_RR_joint, femur_RR_joint, tibla_RR_joint] | driver/servo_controller/config/servo_controller.yaml | [coxa_LF_joint, femur_LF_joint, tibla_LF_joint, coxa_LM_joint, femur_LM_joint, tibla_LM_joint, coxa_LR_joint, femur_LR_joint, tibla_LR_joint, coxa_RF_joint, femur_RF_joint, tibla_RF_joint, coxa_RM_joint, femur_RM_joint, tibla_RM_joint, coxa_RR_joint, femur_RR_joint, tibla_RR_joint] (measured) | Hiwonder's code |
| /controller_manager | leg_controller.joint_trajectory_action_node.constraints.goal_time | does not apply | 0.05 | driver/servo_controller/config/servo_controller.yaml | 0.05 (measured) | Hiwonder's code |
| /controller_manager | leg_controller.joint_trajectory_action_node.min_velocity | does not apply | 0.1 | driver/servo_controller/config/servo_controller.yaml | 0.1 (measured) | Hiwonder's code |
| /controller_manager | arm_controller.joint_controllers | does not apply | [joint1, joint2, joint3, joint4, joint4] | driver/servo_controller/config/servo_controller.yaml | [joint1, joint2, joint3, joint4, joint4] (measured) | Hiwonder's code |
| /controller_manager | arm_controller.joint_trajectory_action_node.constraints.goal_time | does not apply | 0.05 | driver/servo_controller/config/servo_controller.yaml | 0.05 (measured) | Hiwonder's code |
| /controller_manager | arm_controller.joint_trajectory_action_node.min_velocity | does not apply | 0.1 | driver/servo_controller/config/servo_controller.yaml | 0.1 (measured) | Hiwonder's code |
| /controller_manager | gripper_controller.joint_controllers | does not apply | [r_joint] | driver/servo_controller/config/servo_controller.yaml | [r_joint] (measured) | Hiwonder's code |
| /controller_manager | gripper_controller.joint_trajectory_action_node.constraints.goal_time | does not apply | 0.05 | driver/servo_controller/config/servo_controller.yaml | 0.05 (measured) | Hiwonder's code |
| /controller_manager | gripper_controller.joint_trajectory_action_node.min_velocity | does not apply | 0.1 | driver/servo_controller/config/servo_controller.yaml | 0.1 (measured) | Hiwonder's code |
| /controller_manager | coxa_LF_joint.id | does not apply | 5 | driver/servo_controller/config/servo_controller.yaml | 5 (measured) | Hiwonder's code |
| /controller_manager | coxa_LF_joint.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | coxa_LF_joint.max | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | coxa_LF_joint.min | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | femur_LF_joint.id | does not apply | 3 | driver/servo_controller/config/servo_controller.yaml | 3 (measured) | Hiwonder's code |
| /controller_manager | femur_LF_joint.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | femur_LF_joint.max | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | femur_LF_joint.min | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | tibla_LF_joint.id | does not apply | 1 | driver/servo_controller/config/servo_controller.yaml | 1 (measured) | Hiwonder's code |
| /controller_manager | tibla_LF_joint.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | tibla_LF_joint.max | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | tibla_LF_joint.min | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | coxa_LM_joint.id | does not apply | 11 | driver/servo_controller/config/servo_controller.yaml | 11 (measured) | Hiwonder's code |
| /controller_manager | coxa_LM_joint.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | coxa_LM_joint.max | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | coxa_LM_joint.min | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | femur_LM_joint.id | does not apply | 9 | driver/servo_controller/config/servo_controller.yaml | 9 (measured) | Hiwonder's code |
| /controller_manager | femur_LM_joint.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | femur_LM_joint.max | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | femur_LM_joint.min | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | tibla_LM_joint.id | does not apply | 7 | driver/servo_controller/config/servo_controller.yaml | 7 (measured) | Hiwonder's code |
| /controller_manager | tibla_LM_joint.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | tibla_LM_joint.max | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | tibla_LM_joint.min | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | coxa_LR_joint.id | does not apply | 17 | driver/servo_controller/config/servo_controller.yaml | 17 (measured) | Hiwonder's code |
| /controller_manager | coxa_LR_joint.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | coxa_LR_joint.max | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | coxa_LR_joint.min | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | femur_LR_joint.id | does not apply | 15 | driver/servo_controller/config/servo_controller.yaml | 15 (measured) | Hiwonder's code |
| /controller_manager | femur_LR_joint.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | femur_LR_joint.max | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | femur_LR_joint.min | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | tibla_LR_joint.id | does not apply | 13 | driver/servo_controller/config/servo_controller.yaml | 13 (measured) | Hiwonder's code |
| /controller_manager | tibla_LR_joint.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | tibla_LR_joint.max | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | tibla_LR_joint.min | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | coxa_RF_joint.id | does not apply | 6 | driver/servo_controller/config/servo_controller.yaml | 6 (measured) | Hiwonder's code |
| /controller_manager | coxa_RF_joint.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | coxa_RF_joint.max | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | coxa_RF_joint.min | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | femur_RF_joint.id | does not apply | 4 | driver/servo_controller/config/servo_controller.yaml | 4 (measured) | Hiwonder's code |
| /controller_manager | femur_RF_joint.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | femur_RF_joint.max | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | femur_RF_joint.min | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | tibla_RF_joint.id | does not apply | 2 | driver/servo_controller/config/servo_controller.yaml | 2 (measured) | Hiwonder's code |
| /controller_manager | tibla_RF_joint.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | tibla_RF_joint.max | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | tibla_RF_joint.min | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | coxa_RM_joint.id | does not apply | 12 | driver/servo_controller/config/servo_controller.yaml | 12 (measured) | Hiwonder's code |
| /controller_manager | coxa_RM_joint.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | coxa_RM_joint.max | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | coxa_RM_joint.min | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | femur_RM_joint.id | does not apply | 10 | driver/servo_controller/config/servo_controller.yaml | 10 (measured) | Hiwonder's code |
| /controller_manager | femur_RM_joint.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | femur_RM_joint.max | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | femur_RM_joint.min | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | tibla_RM_joint.id | does not apply | 8 | driver/servo_controller/config/servo_controller.yaml | 8 (measured) | Hiwonder's code |
| /controller_manager | tibla_RM_joint.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | tibla_RM_joint.max | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | tibla_RM_joint.min | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | coxa_RR_joint.id | does not apply | 18 | driver/servo_controller/config/servo_controller.yaml | 18 (measured) | Hiwonder's code |
| /controller_manager | coxa_RR_joint.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | coxa_RR_joint.max | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | coxa_RR_joint.min | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | femur_RR_joint.id | does not apply | 16 | driver/servo_controller/config/servo_controller.yaml | 16 (measured) | Hiwonder's code |
| /controller_manager | femur_RR_joint.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | femur_RR_joint.max | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | femur_RR_joint.min | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | tibla_RR_joint.id | does not apply | 14 | driver/servo_controller/config/servo_controller.yaml | 14 (measured) | Hiwonder's code |
| /controller_manager | tibla_RR_joint.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | tibla_RR_joint.max | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | tibla_RR_joint.min | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | joint1.id | does not apply | 19 | driver/servo_controller/config/servo_controller.yaml | 19 (measured) | Hiwonder's code |
| /controller_manager | joint1.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | joint1.max | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | joint1.min | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | joint2.id | does not apply | 20 | driver/servo_controller/config/servo_controller.yaml | 20 (measured) | Hiwonder's code |
| /controller_manager | joint2.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | joint2.max | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | joint2.min | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | joint3.id | does not apply | 21 | driver/servo_controller/config/servo_controller.yaml | 21 (measured) | Hiwonder's code |
| /controller_manager | joint3.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | joint3.max | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | joint3.min | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | joint4.id | does not apply | 22 | driver/servo_controller/config/servo_controller.yaml | 22 (measured) | Hiwonder's code |
| /controller_manager | joint4.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | joint4.max | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | joint4.min | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | joint5.id | does not apply | 23 | driver/servo_controller/config/servo_controller.yaml | 23 (measured) | Hiwonder's code |
| /controller_manager | joint5.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | joint5.max | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | joint5.min | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /controller_manager | r_joint.id | does not apply | 24 | driver/servo_controller/config/servo_controller.yaml | 24 (measured) | Hiwonder's code |
| /controller_manager | r_joint.init | does not apply | 500 | driver/servo_controller/config/servo_controller.yaml | 500 (measured) | Hiwonder's code |
| /controller_manager | r_joint.max | does not apply | 1000 | driver/servo_controller/config/servo_controller.yaml | 1000 (measured) | Hiwonder's code |
| /controller_manager | r_joint.min | does not apply | 0 | driver/servo_controller/config/servo_controller.yaml | 0 (measured) | Hiwonder's code |
| /diagonally | direction | 45 | 45 | launch argument direction of diagonally.launch.py | does not apply | Hiwonder's code |
| /ekf_filter_node | frequency | 30.0 | 30.0 (Hiwonder's code) | driver/controller/config/ekf.yaml | 30.0 (measured) | part maker's document |
| /ekf_filter_node | sensor_timeout | 1 / frequency | 0.1 (Hiwonder's code) | driver/controller/config/ekf.yaml | 0.1 (measured) | part maker's document |
| /ekf_filter_node | two_d_mode | false | true (Hiwonder's code) | driver/controller/config/ekf.yaml | true (measured) | part maker's document |
| /ekf_filter_node | odom0 | not set | odom_rf2o (Hiwonder's code) | driver/controller/config/ekf.yaml | odom_rf2o (measured) | part maker's document |
| /ekf_filter_node | odom0_config | 15 times false | [false, false, false, false, false, false, true, false, false, false, false, true, false, false, false] (Hiwonder's code) | driver/controller/config/ekf.yaml | [false, false, false, false, false, false, true, false, false, false, false, true, false, false, false] (measured) | part maker's document |
| /ekf_filter_node | odom0_differential | false | false (Hiwonder's code) | driver/controller/config/ekf.yaml | false (measured) | part maker's document |
| /ekf_filter_node | odom0_relative | false | false (Hiwonder's code) | driver/controller/config/ekf.yaml | false (measured) | part maker's document |
| /ekf_filter_node | odom0_queue_size | 10 | 10 (Hiwonder's code) | driver/controller/config/ekf.yaml | 10 (measured) | part maker's document |
| /ekf_filter_node | odom0_pose_rejection_threshold | 1.7976931348623157e+308 | 1.7976931348623157e+308 | nothing sets it; the program's default applies | 1.7976931348623157e+308 (measured) | part maker's document |
| /ekf_filter_node | odom0_twist_rejection_threshold | 1.7976931348623157e+308 | 1.7976931348623157e+308 | nothing sets it; the program's default applies | 1.7976931348623157e+308 (measured) | part maker's document |
| /ekf_filter_node | imu0 | not set | imu (Hiwonder's code) | driver/controller/config/ekf.yaml | imu (measured) | part maker's document |
| /ekf_filter_node | imu0_config | 15 times false | [false, false, false, false, false, true, false, false, false, false, false, true, false, false, false] (Hiwonder's code) | driver/controller/config/ekf.yaml | [false, false, false, false, false, true, false, false, false, false, false, true, false, false, false] (measured) | part maker's document |
| /ekf_filter_node | imu0_differential | false | false (Hiwonder's code) | driver/controller/config/ekf.yaml | false (measured) | part maker's document |
| /ekf_filter_node | imu0_relative | false | true (Hiwonder's code) | driver/controller/config/ekf.yaml | true (measured) | part maker's document |
| /ekf_filter_node | imu0_queue_size | 10 | 10 (Hiwonder's code) | driver/controller/config/ekf.yaml | 10 (measured) | part maker's document |
| /ekf_filter_node | imu0_remove_gravitational_acceleration | false | true (Hiwonder's code) | driver/controller/config/ekf.yaml | true (measured) | part maker's document |
| /ekf_filter_node | imu0_pose_rejection_threshold | 1.7976931348623157e+308 | 1.7976931348623157e+308 | nothing sets it; the program's default applies | 1.7976931348623157e+308 (measured) | part maker's document |
| /ekf_filter_node | imu0_twist_rejection_threshold | 1.7976931348623157e+308 | 1.7976931348623157e+308 | nothing sets it; the program's default applies | 1.7976931348623157e+308 (measured) | part maker's document |
| /ekf_filter_node | imu0_linear_acceleration_rejection_threshold | 1.7976931348623157e+308 | 1.7976931348623157e+308 | nothing sets it; the program's default applies | 1.7976931348623157e+308 (measured) | part maker's document |
| /ekf_filter_node | odom1 | not set | not set | nothing sets it | not set (measured) | part maker's document |
| /ekf_filter_node | imu1 | not set | not set | nothing sets it | not set (measured) | part maker's document |
| /ekf_filter_node | pose0 | not set | not set | nothing sets it | not set (measured) | part maker's document |
| /ekf_filter_node | twist0 | not set | not set | nothing sets it | not set (measured) | part maker's document |
| /ekf_filter_node | odom_frame | odom | odom (Hiwonder's code) | driver/controller/config/ekf.yaml | odom (measured) | part maker's document |
| /ekf_filter_node | map_frame | map | map (Hiwonder's code) | driver/controller/config/ekf.yaml | map (measured) | part maker's document |
| /ekf_filter_node | base_link_frame | base_link | base_footprint (Hiwonder's code) | driver/controller/config/ekf.yaml | base_footprint (measured) | part maker's document |
| /ekf_filter_node | base_link_frame_output | the value of base_link_frame | base_footprint | nothing sets it; the program's default applies | base_footprint (measured) | part maker's document |
| /ekf_filter_node | world_frame | the value of odom_frame | odom (Hiwonder's code) | driver/controller/config/ekf.yaml | odom (measured) | part maker's document |
| /ekf_filter_node | tf_prefix | not set | not set | nothing sets it | not set (measured) | part maker's document |
| /ekf_filter_node | publish_tf | true | true (Hiwonder's code) | driver/controller/config/ekf.yaml | true (measured) | part maker's document |
| /ekf_filter_node | publish_acceleration | false | false (Hiwonder's code) | driver/controller/config/ekf.yaml | false (measured) | part maker's document |
| /ekf_filter_node | transform_time_offset | 0.0 | 0.0 (Hiwonder's code) | driver/controller/config/ekf.yaml | 0.0 (measured) | part maker's document |
| /ekf_filter_node | transform_timeout | 0.0 | 0.0 (Hiwonder's code) | driver/controller/config/ekf.yaml | 0.0 (measured) | part maker's document |
| /ekf_filter_node | initial_state | not set | not set | nothing sets it | not set (measured) | part maker's document |
| /ekf_filter_node | process_noise_covariance | a 15 by 15 matrix, zero except for its diagonal: [0.05, 0.05, 0.06, 0.03, 0.03, 0.06, 0.025, 0.025, 0.04, 0.01, 0.01, 0.02, 0.01, 0.01, 0.015] | a 15 by 15 matrix, zero except for its diagonal: [0.05, 0.05, 0.06, 0.03, 0.03, 0.06, 0.025, 0.025, 0.04, 0.01, 0.01, 0.2, 0.01, 0.01, 0.015] (Hiwonder's code) | driver/controller/config/ekf.yaml | a 15 by 15 matrix, zero except for its diagonal: [0.05, 0.05, 0.06, 0.03, 0.03, 0.06, 0.025, 0.025, 0.04, 0.01, 0.01, 0.2, 0.01, 0.01, 0.015] (measured) | part maker's document |
| /ekf_filter_node | initial_estimate_covariance | a 15 by 15 matrix, zero except for its diagonal: 1e-09 everywhere | a 15 by 15 matrix, zero except for its diagonal: 1e-09 everywhere (Hiwonder's code) | driver/controller/config/ekf.yaml | a 15 by 15 matrix, zero except for its diagonal: 1e-09 everywhere (measured) | part maker's document |
| /ekf_filter_node | dynamic_process_noise_covariance | false | false | nothing sets it; the program's default applies | false (measured) | part maker's document |
| /ekf_filter_node | use_control | false | false (Hiwonder's code) | driver/controller/config/ekf.yaml | false (measured) | part maker's document |
| /ekf_filter_node | control_timeout | 0.0 | 0.2 (Hiwonder's code) | driver/controller/config/ekf.yaml | 0.2 (measured) | part maker's document |
| /ekf_filter_node | smooth_lagged_data | false | false | nothing sets it; the program's default applies | false (measured) | part maker's document |
| /ekf_filter_node | history_length | 0.0 | 0.0 | nothing sets it; the program's default applies | 0.0 (measured) | part maker's document |
| /ekf_filter_node | permit_corrected_publication | false | false (Hiwonder's code) | driver/controller/config/ekf.yaml | false (measured) | part maker's document |
| /ekf_filter_node | predict_to_current_time | false | false | nothing sets it; the program's default applies | false (measured) | part maker's document |
| /ekf_filter_node | reset_on_time_jump | false | false | nothing sets it; the program's default applies | false (measured) | part maker's document |
| /ekf_filter_node | disabled_at_startup | false | false | nothing sets it; the program's default applies | false (measured) | part maker's document |
| /ekf_filter_node | gravitational_acceleration | 9.80665 | 9.80665 | nothing sets it; the program's default applies | 9.80665 (measured) | part maker's document |
| /ekf_filter_node | print_diagnostics | false | false (Hiwonder's code) | driver/controller/config/ekf.yaml | false (measured) | part maker's document |
| /ekf_filter_node | debug | false | false (Hiwonder's code) | driver/controller/config/ekf.yaml | false (measured) | part maker's document |
| /ekf_filter_node | diagnostic_updater.period | 1.0 (part maker's document) | 1.0 | nothing in the settings file sets it | 1.0 | measured |
| /hand_trajectory | debug | does not apply | false | app/launch/hand_gesture.launch.py, argument debug | false (measured) | Hiwonder's code |
| /imu_calib | calib_file | imu_calib.yaml (part maker's document) | /home/ubuntu/ros2_ws/src/peripherals/config/imu_calib.yaml (Hiwonder's code) | peripherals/launch/imu_filter.launch.py | /home/ubuntu/ros2_ws/src/peripherals/config/imu_calib.yaml | measured |
| /imu_calib | calibrate_gyros | true (part maker's document) | true | nothing sets it; the program's default applies | true | measured |
| /imu_calib | gyro_calib_samples | 100 (part maker's document) | 100 | nothing sets it; the program's default applies | 100 | measured |
| /imu_calib | queue_size | 5 (part maker's document) | 5 | nothing sets it; the program's default applies | 5 | measured |
| /imu_filter | constant_dt | 0.0 | 0.0 | nothing sets it; the program's default applies | 0.0 (measured) | part maker's document |
| /imu_filter | declination | 0.0 | 0.0 | nothing sets it; the program's default applies | 0.0 (measured) | part maker's document |
| /imu_filter | fixed_frame | odom | imu_link (Hiwonder's code) | peripherals/launch/imu_filter.launch.py | imu_link (measured) | part maker's document |
| /imu_filter | gain | 0.1 | 0.1 | nothing sets it; the program's default applies | 0.1 (measured) | part maker's document |
| /imu_filter | mag_bias_x | 0.0 | 0.0 | nothing sets it; the program's default applies | 0.0 (measured) | part maker's document |
| /imu_filter | mag_bias_y | 0.0 | 0.0 | nothing sets it; the program's default applies | 0.0 (measured) | part maker's document |
| /imu_filter | mag_bias_z | 0.0 | 0.0 | nothing sets it; the program's default applies | 0.0 (measured) | part maker's document |
| /imu_filter | orientation_stddev | 0.0 | 0.05 (Hiwonder's code) | peripherals/launch/imu_filter.launch.py | 0.05 (measured) | part maker's document |
| /imu_filter | publish_debug_topics | false | false | nothing sets it; the program's default applies | false (measured) | part maker's document |
| /imu_filter | publish_tf | true | false (Hiwonder's code) | peripherals/launch/imu_filter.launch.py | false (measured) | part maker's document |
| /imu_filter | remove_gravity_vector | false | false | nothing sets it; the program's default applies | false (measured) | part maker's document |
| /imu_filter | reverse_tf | false | false | nothing sets it; the program's default applies | false (measured) | part maker's document |
| /imu_filter | stateless | false | false | nothing sets it; the program's default applies | false (measured) | part maker's document |
| /imu_filter | use_mag | true | false (Hiwonder's code) | peripherals/launch/imu_filter.launch.py | false (measured) | part maker's document |
| /imu_filter | world_frame | enu | enu (Hiwonder's code) | peripherals/launch/imu_filter.launch.py | enu (measured) | part maker's document |
| /imu_filter | yaw_offset | 0.0 | 0.0 | nothing sets it; the program's default applies | 0.0 (measured) | part maker's document |
| /imu_filter | zeta | 0.0 | 0.0 | nothing sets it; the program's default applies | 0.0 (measured) | part maker's document |
| /init_pose | type | does not apply | action | driver/controller/config/init_pose.yaml | action (measured) | Hiwonder's code |
| /init_pose | action.action_name | does not apply | init | bringup/launch/bringup.launch.py, argument action_name of init_pose.launch.py | init (measured) | Hiwonder's code |
| /init_pose | servo.duration | does not apply | 1 | driver/controller/config/init_pose.yaml | 1 (measured) | Hiwonder's code |
| /init_pose | servo.id19 | does not apply | 500 | driver/controller/config/init_pose.yaml | 500 (measured) | Hiwonder's code |
| /init_pose | servo.id20 | does not apply | 650 | driver/controller/config/init_pose.yaml | 650 (measured) | Hiwonder's code |
| /init_pose | servo.id21 | does not apply | 40 | driver/controller/config/init_pose.yaml | 40 (measured) | Hiwonder's code |
| /init_pose | servo.id22 | does not apply | 215 | driver/controller/config/init_pose.yaml | 215 (measured) | Hiwonder's code |
| /init_pose | servo.id23 | does not apply | 500 | driver/controller/config/init_pose.yaml | 500 (measured) | Hiwonder's code |
| /init_pose | servo.id24 | does not apply | 500 | driver/controller/config/init_pose.yaml | 500 (measured) | Hiwonder's code |
| /intelligent_kick | debug | does not apply | false | app/launch/intelligent_kick_node.launch.py, argument debug | false (measured) | Hiwonder's code |
| /joint_state_publisher | source_list | [] (part maker's document) | [/controller_manager/joint_states] (Hiwonder's code) | simulations/rospider_description/launch/robot_description.launch.py | [/controller_manager/joint_states] | measured |
| /joint_state_publisher | rate | 10 (part maker's document) | 20.0 (Hiwonder's code) | simulations/rospider_description/launch/robot_description.launch.py | 20.0 | measured |
| /joint_state_publisher | delta | 0.0 (part maker's document) | 0.0 | nothing sets it; the program's default applies | 0.0 | measured |
| /joint_state_publisher | publish_default_positions | true (part maker's document) | true | nothing sets it; the program's default applies | true | measured |
| /joint_state_publisher | publish_default_velocities | false (part maker's document) | false | nothing sets it; the program's default applies | false | measured |
| /joint_state_publisher | publish_default_efforts | false (part maker's document) | false | nothing sets it; the program's default applies | false | measured |
| /joint_state_publisher | use_mimic_tags | true (part maker's document) | true | nothing sets it; the program's default applies | true | measured |
| /joint_state_publisher | use_smallest_joint_limits | true (part maker's document) | true | nothing sets it; the program's default applies | true | measured |
| /joystick_control | init | does not apply | true | peripherals/launch/joystick_control.launch.py | true (measured) | Hiwonder's code |
| /joystick_control | slam | does not apply | false | peripherals/launch/joystick_control.launch.py | false (measured) | Hiwonder's code |
| /joystick_control | rtabmap | does not apply | true | peripherals/launch/joystick_control.launch.py | true (measured) | Hiwonder's code |
| /line_following | debug | does not apply | false | app/launch/line_following_node.launch.py, argument debug | false (measured) | Hiwonder's code |
| /object_tracking | debug | does not apply | false | app/launch/object_tracking_node.launch.py, argument debug | does not apply | Hiwonder's code |
| /object_tracking | target_tag | does not apply | 1 | launch argument target_tag of apriltag_track.launch.py | does not apply | Hiwonder's code |
| /robot_state_publisher | robot_description | '' (part maker's document) | the whole robot model as XML text (Hiwonder's code) | simulations/rospider_description/launch/robot_description.launch.py | the whole robot model as XML text | measured |
| /robot_state_publisher | publish_frequency | 20.0 (part maker's document) | 20.0 | nothing sets it; the program's default applies | 20.0 | measured |
| /robot_state_publisher | ignore_timestamp | false (part maker's document) | false | nothing sets it; the program's default applies | false | measured |
| /robot_state_publisher | frame_prefix | '' (part maker's document) | '' (Hiwonder's code) | driver/controller/launch/controller.launch.py, argument frame_prefix, handed down to simulations/rospider_description/launch/robot_description.launch.py | '' | measured |
| /ros_robot_controller | imu_frame | imu_link | imu_link | driver/ros_robot_controller/launch/ros_robot_controller.launch.py, argument imu_frame, which driver/controller/launch/controller.launch.py hands down | imu_link (measured) | Hiwonder's code |
| /ros_robot_controller | init_finish | false | false | nothing sets it; the program's default applies | false (measured) | Hiwonder's code |
| /rosapi | params_timeout | 5.0 | 5.0 | rosbridge_server/launch/rosbridge_websocket_launch.xml (the public package's own file, used unchanged) | 5.0 (measured) | part maker's document |
| /rosapi | use_private_service_names | false | false | nothing sets it; the program's default applies | false (measured) | part maker's document |
| /rosbridge_websocket | port | 9090 | 9090 | rosbridge_server/launch/rosbridge_websocket_launch.xml (the public package's own file, used unchanged) | 9090 (measured) | part maker's document |
| /rosbridge_websocket | actual_port | does not apply | 9090 | the program itself, when it has opened the port | 9090 (measured) | part maker's document |
| /rosbridge_websocket | url_path | / | / | rosbridge_server/launch/rosbridge_websocket_launch.xml (the public package's own file, used unchanged) | / (measured) | part maker's document |
| /rosbridge_websocket | retry_startup_delay | 2.0 | 5.0 | rosbridge_server/launch/rosbridge_websocket_launch.xml (the public package's own file, used unchanged) | 5.0 (measured) | part maker's document |
| /rosbridge_websocket | fragment_timeout | 600 | 600 | rosbridge_server/launch/rosbridge_websocket_launch.xml (the public package's own file, used unchanged) | 600 (measured) | part maker's document |
| /rosbridge_websocket | delay_between_messages | 0 | 0 | rosbridge_server/launch/rosbridge_websocket_launch.xml (the public package's own file, used unchanged) | 0 (measured) | part maker's document |
| /rosbridge_websocket | max_message_size | 10000000 | 10000000 | rosbridge_server/launch/rosbridge_websocket_launch.xml (the public package's own file, used unchanged) | 10000000 (measured) | part maker's document |
| /rosbridge_websocket | unregister_timeout | 10.0 | 10.0 | rosbridge_server/launch/rosbridge_websocket_launch.xml (the public package's own file, used unchanged) | 10.0 (measured) | part maker's document |
| /rosbridge_websocket | use_compression | false | false | rosbridge_server/launch/rosbridge_websocket_launch.xml (the public package's own file, used unchanged) | false (measured) | part maker's document |
| /rosbridge_websocket | call_services_in_new_thread | false | false | rosbridge_server/launch/rosbridge_websocket_launch.xml (the public package's own file, used unchanged) | false (measured) | part maker's document |
| /rosbridge_websocket | default_call_service_timeout | 0.0 | 0.0 | rosbridge_server/launch/rosbridge_websocket_launch.xml (the public package's own file, used unchanged) | 0.0 (measured) | part maker's document |
| /rosbridge_websocket | send_action_goals_in_new_thread | false | false | rosbridge_server/launch/rosbridge_websocket_launch.xml (the public package's own file, used unchanged) | false (measured) | part maker's document |
| /rosbridge_websocket | bson_only_mode | false | false | rosbridge_server/launch/rosbridge_websocket_launch.xml (the public package's own file, used unchanged) | false (measured) | part maker's document |
| /rosbridge_websocket | websocket_ping_interval | 0 | 0 | nothing sets it; the program's default applies | 0 (measured) | part maker's document |
| /rosbridge_websocket | websocket_ping_timeout | 30 | 30 | nothing sets it; the program's default applies | 30 (measured) | part maker's document |
| /scan_to_scan_filter_chain | filter1.name | does not apply | box_filter | peripherals/config/lidar_filters_config.yaml | box_filter (measured) | Hiwonder's code |
| /scan_to_scan_filter_chain | filter1.type | does not apply | laser_filters/LaserScanRangeFilter | peripherals/config/lidar_filters_config.yaml | laser_filters/LaserScanRangeFilter (measured) | Hiwonder's code |
| /scan_to_scan_filter_chain | filter1.params.lower_threshold | 0.0 | 0.2 (Hiwonder's code) | peripherals/config/lidar_filters_config.yaml | 0.2 (measured) | part maker's document |
| /scan_to_scan_filter_chain | filter1.params.upper_threshold | 100000.0 | 15.0 (Hiwonder's code) | peripherals/config/lidar_filters_config.yaml | 15.0 (measured) | part maker's document |
| /scan_to_scan_filter_chain | filter1.params.lower_replacement_value | .nan | -.inf (Hiwonder's code) | peripherals/config/lidar_filters_config.yaml | -.inf (measured) | part maker's document |
| /scan_to_scan_filter_chain | filter1.params.upper_replacement_value | .nan | .inf (Hiwonder's code) | peripherals/config/lidar_filters_config.yaml | .inf (measured) | part maker's document |
| /scan_to_scan_filter_chain | filter1.params.use_message_range_limits | false | false (Hiwonder's code) | peripherals/config/lidar_filters_config.yaml | false (measured) | part maker's document |
| /scan_to_scan_filter_chain | filter2.name | does not apply | not set | nothing sets it | not set (measured) | Hiwonder's code |
| /scan_to_scan_filter_chain | filter2.type | does not apply | not set | nothing sets it | not set (measured) | Hiwonder's code |
| /self_balancing | debug | does not apply | false | app/launch/self_balancing_node.launch.py, argument debug | false (measured) | Hiwonder's code |
| /speed_control | period | 1 | 1 | launch argument period of speed_control.launch.py | does not apply | Hiwonder's code |
| /speed_control | stride | 15 | 15 | launch argument stride of speed_control.launch.py | does not apply | Hiwonder's code |
| /static_transform_publisher_&lt;random> | frame_id | /frame (part maker's document) | depth_cam_link | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | depth_cam_link | measured |
| /static_transform_publisher_&lt;random> | child_frame_id | /child (part maker's document) | depth_camera_link | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | depth_camera_link | measured |
| /static_transform_publisher_&lt;random> | translation.x | 0.0 (part maker's document) | 0.0 | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | 0.0 | measured |
| /static_transform_publisher_&lt;random> | translation.y | 0.0 (part maker's document) | 0.0 | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | 0.0 | measured |
| /static_transform_publisher_&lt;random> | translation.z | 0.0 (part maker's document) | 0.0 | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | 0.0 | measured |
| /static_transform_publisher_&lt;random> | rotation.x | 0.0 (part maker's document) | -0.49999984146591736 | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | -0.49999984146591736 | measured |
| /static_transform_publisher_&lt;random> | rotation.y | 0.0 (part maker's document) | 0.49960183664463337 | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | 0.49960183664463337 | measured |
| /static_transform_publisher_&lt;random> | rotation.z | 0.0 (part maker's document) | -0.49999984146591736 | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | -0.49999984146591736 | measured |
| /static_transform_publisher_&lt;random> | rotation.w | 1.0 (part maker's document) | 0.5003981633553667 | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | 0.5003981633553667 | measured |
| /static_transform_publisher_&lt;random> | frame_id | /frame (part maker's document) | depth_cam_link | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | depth_cam_link | measured |
| /static_transform_publisher_&lt;random> | child_frame_id | /child (part maker's document) | rgb_camera_link | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | rgb_camera_link | measured |
| /static_transform_publisher_&lt;random> | translation.x | 0.0 (part maker's document) | 0.0 | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | 0.0 | measured |
| /static_transform_publisher_&lt;random> | translation.y | 0.0 (part maker's document) | 0.0 | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | 0.0 | measured |
| /static_transform_publisher_&lt;random> | translation.z | 0.0 (part maker's document) | 0.0 | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | 0.0 | measured |
| /static_transform_publisher_&lt;random> | rotation.x | 0.0 (part maker's document) | -0.49999984146591736 | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | -0.49999984146591736 | measured |
| /static_transform_publisher_&lt;random> | rotation.y | 0.0 (part maker's document) | 0.49960183664463337 | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | 0.49960183664463337 | measured |
| /static_transform_publisher_&lt;random> | rotation.z | 0.0 (part maker's document) | -0.49999984146591736 | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | -0.49999984146591736 | measured |
| /static_transform_publisher_&lt;random> | rotation.w | 1.0 (part maker's document) | 0.5003981633553667 | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | 0.5003981633553667 | measured |
| /voice_control | source_path | (empty text) | /home/ubuntu/ros2_ws/src/xf_mic_asr_offline | xf_mic_asr_offline/launch/mic_init.launch.py | not recorded | Hiwonder's code |
| /voice_control_move | move | false | true | xf_mic_asr_offline/launch/voice_control_move.launch.py, argument move; the start at power-on leaves it false | not recorded | Hiwonder's code |
| /voice_control_move | delay | 0 | 0 | xf_mic_asr_offline/launch/startup_test.launch.py; otherwise the default of the program | not recorded | Hiwonder's code |
<!-- END GENERATED -->

</details>

### Type and allowed values

Look here before you write a value: a program can refuse a value of the wrong type. "Not recorded" under allowed values means that no limit was found or looked up. Origin says whether the maker or a public project defined the parameter; a public one with a value chosen by the
maker still counts as off the shelf.

<details>
<summary>Type, allowed values, origin and page of the parameters on this page</summary>

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=node,name,type,range,page,origin,known_by sort=node notes=no -->
| Node | Parameter | Type | Allowed values | Page | Origin | Known by |
|---|---|---|---|---|---|---|
| /LD19 | product_name | string | LDLiDAR_LD06, LDLiDAR_LD19, LDLiDAR_STL27L | [hardware/lidar.md](../hardware/lidar.md) | off the shelf | part maker's document |
| /LD19 | topic_name | string | not recorded | [hardware/lidar.md](../hardware/lidar.md) | off the shelf | part maker's document |
| /LD19 | frame_id | string | not recorded | [hardware/lidar.md](../hardware/lidar.md) | off the shelf | part maker's document |
| /LD19 | port_name | string | not recorded | [hardware/lidar.md](../hardware/lidar.md) | off the shelf | part maker's document |
| /LD19 | port_baudrate | integer | not recorded | [hardware/lidar.md](../hardware/lidar.md) | off the shelf | part maker's document |
| /LD19 | laser_scan_dir | bool | not recorded | [hardware/lidar.md](../hardware/lidar.md) | off the shelf | part maker's document |
| /LD19 | enable_angle_crop_func | bool | not recorded | [hardware/lidar.md](../hardware/lidar.md) | off the shelf | part maker's document |
| /LD19 | angle_crop_min | double | not recorded | [hardware/lidar.md](../hardware/lidar.md) | off the shelf | part maker's document |
| /LD19 | angle_crop_max | double | not recorded | [hardware/lidar.md](../hardware/lidar.md) | off the shelf | part maker's document |
| /apriltag_detect | enable_display | bool | not recorded | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /ar | model | string | bicycle, fox, chair, cow, wolf, rectangle | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /asr_node | confidence | integer | 0 to 100 | [rebuild/voice-programs.md](../rebuild/voice-programs.md) | custom (Hiwonder) | Hiwonder's code |
| /asr_node | seconds_per_order | integer | 1 to 127; the request carries it in 8 bits | [rebuild/voice-programs.md](../rebuild/voice-programs.md) | custom (Hiwonder) | Hiwonder's code |
| /asr_node | port | string | does not apply | [rebuild/voice-programs.md](../rebuild/voice-programs.md) | custom (Hiwonder) | Hiwonder's code |
| /aurora/aurora | rgb_enable | bool | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | depth_enable | bool | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | ir_enable | bool | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | point_cloud_enable | bool | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | rgbd_enable | bool | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | boot_order | integer | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | ir_fps | integer | 5, 10, 12 or 15; with any other value the driver ends (part maker's document) | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | rgb_fps | integer | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | exposure_enable | bool | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | exposure_time | integer | 1 to 31; another value is ignored with a warning in the log (part maker's document) | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | gain_enable | bool | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | gain_value | integer | 10 to 159; another value is ignored with a warning in the log (part maker's document) | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | usb_port_number | string | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | threshold_size | integer | 30 to 400; another value is ignored with a warning in the log (part maker's document) | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | depth_correction | bool | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | align_mode | bool | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | laser_power | double | 1, 2 or 3 (part maker's document) | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | minimum_filter_depth_value | integer | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | maximum_filter_depth_value | integer | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | resolution_mode_index | integer | 0, 1, 2 (measured) | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | log_dir | string | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | stream_sdk_log_enable | bool | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | heart_enable | bool | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | update_file_path | string | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | Hiwonder's code |
| /aurora/aurora | depth_frequency_fusion_threshold | double | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /aurora/aurora | device_numbers | integer | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /aurora/aurora | enable_imu | bool | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /aurora/aurora | ext_rgb_mode | integer | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /aurora/aurora | filter_type | integer | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /aurora/aurora | flag_enable | bool | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /aurora/aurora | heart_timeout_times | integer | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /aurora/aurora | ir_frequency_fusion_threshold | integer | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /aurora/aurora | mtof_crop_down | integer | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /aurora/aurora | mtof_crop_up | integer | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /aurora/aurora | mtof_filter_level | integer | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /aurora/aurora | outlier_point_removal_flag | bool | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /aurora/aurora | ratio_scatter_filter_threshold | double | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /aurora/aurora | serial_number | string | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /aurora/aurora | shuffle_enable | bool | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /aurora/aurora | slam_mode | integer | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /aurora/aurora | stof_filter_level | integer | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /aurora/aurora | stof_minimum_range | integer | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /aurora/aurora | undistortion_enable | bool | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /awake_node | mic_type | string | mic4, mic6 or mic6_circle | [rebuild/voice-programs.md](../rebuild/voice-programs.md) | custom (Hiwonder) | Hiwonder's code |
| /awake_node | port | string | does not apply | [rebuild/voice-programs.md](../rebuild/voice-programs.md) | custom (Hiwonder) | Hiwonder's code |
| /awake_node | enable_setting | bool | does not apply | [rebuild/voice-programs.md](../rebuild/voice-programs.md) | custom (Hiwonder) | Hiwonder's code |
| /awake_node | awake_word | string | English words with blanks between them, or Chinese syllables, each with the number of its tone | [rebuild/voice-programs.md](../rebuild/voice-programs.md) | custom (Hiwonder) | Hiwonder's code |
| /color_detect | enable_display | bool | not recorded | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /color_detect | enable_roi_display | bool | not recorded | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /color_detect | use_depth_cam | bool | not recorded | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /color_detect | roi_line.roi_up | integer array | not recorded | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /color_detect | roi_line.roi_center | integer array | not recorded | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /color_detect | roi_line.roi_down | integer array | not recorded | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /color_detect | roi_line.scale | double array | not recorded | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /color_detect | roi_circle.x_min | integer | not recorded | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /color_detect | roi_circle.x_max | integer | not recorded | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /color_detect | roi_circle.y_min | integer | not recorded | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /color_detect | roi_circle.y_max | integer | not recorded | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /color_detect | roi_rect.x_min | integer | not recorded | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /color_detect | roi_rect.x_max | integer | not recorded | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /color_detect | roi_rect.y_min | integer | not recorded | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /color_detect | roi_rect.y_max | integer | not recorded | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /color_position | color | string | red, green, blue, black, white | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /color_track | start | bool | not recorded | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /controller | odom_enable | bool | not recorded | [api/walking.md](walking.md) | custom (Hiwonder) | Hiwonder's code |
| /controller | tf_prefix | string | not recorded | [api/walking.md](walking.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | base_frame | string | not recorded | [api/servo-control.md](servo-control.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | leg_controller.joint_controllers | string array | not recorded | [api/servo-control.md](servo-control.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | leg_controller.joint_trajectory_action_node.constraints.goal_time | double | not recorded | [api/servo-control.md](servo-control.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | leg_controller.joint_trajectory_action_node.min_velocity | double | not recorded | [api/servo-control.md](servo-control.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | arm_controller.joint_controllers | string array | not recorded | [api/servo-control.md](servo-control.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | arm_controller.joint_trajectory_action_node.constraints.goal_time | double | not recorded | [api/servo-control.md](servo-control.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | arm_controller.joint_trajectory_action_node.min_velocity | double | not recorded | [api/servo-control.md](servo-control.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | gripper_controller.joint_controllers | string array | not recorded | [api/servo-control.md](servo-control.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | gripper_controller.joint_trajectory_action_node.constraints.goal_time | double | not recorded | [api/servo-control.md](servo-control.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | gripper_controller.joint_trajectory_action_node.min_velocity | double | not recorded | [api/servo-control.md](servo-control.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_LF_joint.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_LF_joint.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_LF_joint.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_LF_joint.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_LF_joint.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_LF_joint.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_LF_joint.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_LF_joint.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_LF_joint.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_LF_joint.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_LF_joint.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_LF_joint.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_LM_joint.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_LM_joint.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_LM_joint.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_LM_joint.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_LM_joint.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_LM_joint.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_LM_joint.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_LM_joint.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_LM_joint.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_LM_joint.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_LM_joint.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_LM_joint.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_LR_joint.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_LR_joint.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_LR_joint.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_LR_joint.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_LR_joint.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_LR_joint.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_LR_joint.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_LR_joint.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_LR_joint.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_LR_joint.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_LR_joint.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_LR_joint.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_RF_joint.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_RF_joint.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_RF_joint.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_RF_joint.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_RF_joint.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_RF_joint.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_RF_joint.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_RF_joint.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_RF_joint.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_RF_joint.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_RF_joint.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_RF_joint.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_RM_joint.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_RM_joint.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_RM_joint.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_RM_joint.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_RM_joint.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_RM_joint.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_RM_joint.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_RM_joint.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_RM_joint.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_RM_joint.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_RM_joint.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_RM_joint.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_RR_joint.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_RR_joint.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_RR_joint.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | coxa_RR_joint.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_RR_joint.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_RR_joint.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_RR_joint.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | femur_RR_joint.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_RR_joint.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_RR_joint.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_RR_joint.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | tibla_RR_joint.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint1.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint1.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint1.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint1.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint2.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint2.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint2.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint2.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint3.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint3.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint3.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint3.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint4.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint4.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint4.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint4.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint5.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint5.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint5.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | joint5.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | r_joint.id | integer | 1 to 24, each once | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | r_joint.init | integer | not recorded | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | r_joint.max | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | r_joint.min | integer | 0 to 1000 | [hardware/servos.md](../hardware/servos.md) | custom (Hiwonder) | Hiwonder's code |
| /diagonally | direction | integer | whole numbers | [rebuild/example-programs-body-and-vision.md](../rebuild/example-programs-body-and-vision.md) | custom (Hiwonder) | Hiwonder's code |
| /ekf_filter_node | frequency | double | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | sensor_timeout | double | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | two_d_mode | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | odom0 | string | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | odom0_config | bool array | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | odom0_differential | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | odom0_relative | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | odom0_queue_size | integer | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | odom0_pose_rejection_threshold | double | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | odom0_twist_rejection_threshold | double | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | imu0 | string | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | imu0_config | bool array | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | imu0_differential | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | imu0_relative | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | imu0_queue_size | integer | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | imu0_remove_gravitational_acceleration | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | imu0_pose_rejection_threshold | double | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | imu0_twist_rejection_threshold | double | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | imu0_linear_acceleration_rejection_threshold | double | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | odom1 | string | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | imu1 | string | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | pose0 | string | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | twist0 | string | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | odom_frame | string | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | map_frame | string | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | base_link_frame | string | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | base_link_frame_output | string | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | world_frame | string | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | tf_prefix | string | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | publish_tf | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | publish_acceleration | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | transform_time_offset | double | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | transform_timeout | double | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | initial_state | double array | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | process_noise_covariance | double array | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | initial_estimate_covariance | double array | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | dynamic_process_noise_covariance | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | use_control | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | control_timeout | double | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | smooth_lagged_data | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | history_length | double | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | permit_corrected_publication | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | predict_to_current_time | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | reset_on_time_jump | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | disabled_at_startup | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | gravitational_acceleration | double | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | print_diagnostics | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | debug | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | part maker's document |
| /ekf_filter_node | diagnostic_updater.period | double | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /hand_trajectory | debug | bool | not recorded | [api/maker-applications.md](maker-applications.md) | custom (Hiwonder) | Hiwonder's code |
| /imu_calib | calib_file | string | not recorded | [hardware/imu.md](../hardware/imu.md) | unknown | measured |
| /imu_calib | calibrate_gyros | bool | not recorded | [hardware/imu.md](../hardware/imu.md) | unknown | measured |
| /imu_calib | gyro_calib_samples | integer | not recorded | [hardware/imu.md](../hardware/imu.md) | unknown | measured |
| /imu_calib | queue_size | integer | not recorded | [hardware/imu.md](../hardware/imu.md) | unknown | measured |
| /imu_filter | constant_dt | double | 0.0 or more | [hardware/imu.md](../hardware/imu.md) | off the shelf | part maker's document |
| /imu_filter | declination | double | not recorded | [hardware/imu.md](../hardware/imu.md) | off the shelf | part maker's document |
| /imu_filter | fixed_frame | string | not recorded | [hardware/imu.md](../hardware/imu.md) | off the shelf | part maker's document |
| /imu_filter | gain | double | 0.0 to 1.0 | [hardware/imu.md](../hardware/imu.md) | off the shelf | part maker's document |
| /imu_filter | mag_bias_x | double | -10.0 to 10.0 | [hardware/imu.md](../hardware/imu.md) | off the shelf | part maker's document |
| /imu_filter | mag_bias_y | double | -10.0 to 10.0 | [hardware/imu.md](../hardware/imu.md) | off the shelf | part maker's document |
| /imu_filter | mag_bias_z | double | -10.0 to 10.0 | [hardware/imu.md](../hardware/imu.md) | off the shelf | part maker's document |
| /imu_filter | orientation_stddev | double | 0.0 to 1.0 | [hardware/imu.md](../hardware/imu.md) | off the shelf | part maker's document |
| /imu_filter | publish_debug_topics | bool | not recorded | [hardware/imu.md](../hardware/imu.md) | off the shelf | part maker's document |
| /imu_filter | publish_tf | bool | not recorded | [hardware/imu.md](../hardware/imu.md) | off the shelf | part maker's document |
| /imu_filter | remove_gravity_vector | bool | not recorded | [hardware/imu.md](../hardware/imu.md) | off the shelf | part maker's document |
| /imu_filter | reverse_tf | bool | not recorded | [hardware/imu.md](../hardware/imu.md) | off the shelf | part maker's document |
| /imu_filter | stateless | bool | not recorded | [hardware/imu.md](../hardware/imu.md) | off the shelf | part maker's document |
| /imu_filter | use_mag | bool | not recorded | [hardware/imu.md](../hardware/imu.md) | off the shelf | part maker's document |
| /imu_filter | world_frame | string | enu, ned, nwu | [hardware/imu.md](../hardware/imu.md) | off the shelf | part maker's document |
| /imu_filter | yaw_offset | double | not recorded | [hardware/imu.md](../hardware/imu.md) | off the shelf | part maker's document |
| /imu_filter | zeta | double | -1.0 to 1.0 | [hardware/imu.md](../hardware/imu.md) | off the shelf | part maker's document |
| /init_pose | type | string | action, servo | [api/manipulator.md](manipulator.md) | custom (Hiwonder) | Hiwonder's code |
| /init_pose | action.action_name | string | not recorded | [api/manipulator.md](manipulator.md) | custom (Hiwonder) | Hiwonder's code |
| /init_pose | servo.duration | integer | not recorded | [api/manipulator.md](manipulator.md) | custom (Hiwonder) | Hiwonder's code |
| /init_pose | servo.id19 | integer | not recorded | [api/manipulator.md](manipulator.md) | custom (Hiwonder) | Hiwonder's code |
| /init_pose | servo.id20 | integer | not recorded | [api/manipulator.md](manipulator.md) | custom (Hiwonder) | Hiwonder's code |
| /init_pose | servo.id21 | integer | not recorded | [api/manipulator.md](manipulator.md) | custom (Hiwonder) | Hiwonder's code |
| /init_pose | servo.id22 | integer | not recorded | [api/manipulator.md](manipulator.md) | custom (Hiwonder) | Hiwonder's code |
| /init_pose | servo.id23 | integer | not recorded | [api/manipulator.md](manipulator.md) | custom (Hiwonder) | Hiwonder's code |
| /init_pose | servo.id24 | integer | not recorded | [api/manipulator.md](manipulator.md) | custom (Hiwonder) | Hiwonder's code |
| /intelligent_kick | debug | bool | not recorded | [api/maker-applications.md](maker-applications.md) | custom (Hiwonder) | Hiwonder's code |
| /joint_state_publisher | source_list | string array | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /joint_state_publisher | rate | double | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /joint_state_publisher | delta | double | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /joint_state_publisher | publish_default_positions | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /joint_state_publisher | publish_default_velocities | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /joint_state_publisher | publish_default_efforts | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /joint_state_publisher | use_mimic_tags | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /joint_state_publisher | use_smallest_joint_limits | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /joystick_control | init | bool | not recorded | [api/maker-applications.md](maker-applications.md) | custom (Hiwonder) | Hiwonder's code |
| /joystick_control | slam | bool | not recorded | [api/maker-applications.md](maker-applications.md) | custom (Hiwonder) | Hiwonder's code |
| /joystick_control | rtabmap | bool | not recorded | [api/maker-applications.md](maker-applications.md) | custom (Hiwonder) | Hiwonder's code |
| /line_following | debug | bool | not recorded | [api/maker-applications.md](maker-applications.md) | custom (Hiwonder) | Hiwonder's code |
| /object_tracking | debug | bool | not recorded | [api/maker-applications.md](maker-applications.md) | custom (Hiwonder) | Hiwonder's code |
| /object_tracking | target_tag | integer | 0 to 586, the tags of the family tag36h11 | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | custom (Hiwonder) | Hiwonder's code |
| /robot_state_publisher | robot_description | string | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /robot_state_publisher | publish_frequency | double | 0.0 to 1000.0 (part maker's document) | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /robot_state_publisher | ignore_timestamp | bool | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /robot_state_publisher | frame_prefix | string | not recorded | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /ros_robot_controller | imu_frame | string | not recorded | [hardware/imu.md](../hardware/imu.md) | custom (Hiwonder) | Hiwonder's code |
| /ros_robot_controller | init_finish | bool | not recorded | [api/servo-control.md](servo-control.md) | custom (Hiwonder) | Hiwonder's code |
| /rosapi | params_timeout | double | not recorded | [api/network-services.md](network-services.md) | off the shelf | part maker's document |
| /rosapi | use_private_service_names | bool | not recorded | [api/network-services.md](network-services.md) | off the shelf | part maker's document |
| /rosbridge_websocket | port | integer | not recorded | [api/network-services.md](network-services.md) | off the shelf | part maker's document |
| /rosbridge_websocket | actual_port | integer | not recorded | [api/network-services.md](network-services.md) | off the shelf | part maker's document |
| /rosbridge_websocket | url_path | string | not recorded | [api/network-services.md](network-services.md) | off the shelf | part maker's document |
| /rosbridge_websocket | retry_startup_delay | double | not recorded | [api/network-services.md](network-services.md) | off the shelf | part maker's document |
| /rosbridge_websocket | fragment_timeout | integer | not recorded | [api/network-services.md](network-services.md) | off the shelf | part maker's document |
| /rosbridge_websocket | delay_between_messages | integer | not recorded | [api/network-services.md](network-services.md) | off the shelf | part maker's document |
| /rosbridge_websocket | max_message_size | integer | not recorded | [api/network-services.md](network-services.md) | off the shelf | part maker's document |
| /rosbridge_websocket | unregister_timeout | double | not recorded | [api/network-services.md](network-services.md) | off the shelf | part maker's document |
| /rosbridge_websocket | use_compression | bool | not recorded | [api/network-services.md](network-services.md) | off the shelf | part maker's document |
| /rosbridge_websocket | call_services_in_new_thread | bool | not recorded | [api/network-services.md](network-services.md) | off the shelf | part maker's document |
| /rosbridge_websocket | default_call_service_timeout | double | not recorded | [api/network-services.md](network-services.md) | off the shelf | part maker's document |
| /rosbridge_websocket | send_action_goals_in_new_thread | bool | not recorded | [api/network-services.md](network-services.md) | off the shelf | part maker's document |
| /rosbridge_websocket | bson_only_mode | bool | not recorded | [api/network-services.md](network-services.md) | off the shelf | part maker's document |
| /rosbridge_websocket | websocket_ping_interval | integer | not recorded | [api/network-services.md](network-services.md) | off the shelf | part maker's document |
| /rosbridge_websocket | websocket_ping_timeout | integer | not recorded | [api/network-services.md](network-services.md) | off the shelf | part maker's document |
| /scan_to_scan_filter_chain | filter1.name | string | not recorded | [hardware/lidar.md](../hardware/lidar.md) | off the shelf | Hiwonder's code |
| /scan_to_scan_filter_chain | filter1.type | string | not recorded | [hardware/lidar.md](../hardware/lidar.md) | off the shelf | Hiwonder's code |
| /scan_to_scan_filter_chain | filter1.params.lower_threshold | double | not recorded | [hardware/lidar.md](../hardware/lidar.md) | off the shelf | part maker's document |
| /scan_to_scan_filter_chain | filter1.params.upper_threshold | double | not recorded | [hardware/lidar.md](../hardware/lidar.md) | off the shelf | part maker's document |
| /scan_to_scan_filter_chain | filter1.params.lower_replacement_value | double | not recorded | [hardware/lidar.md](../hardware/lidar.md) | off the shelf | part maker's document |
| /scan_to_scan_filter_chain | filter1.params.upper_replacement_value | double | not recorded | [hardware/lidar.md](../hardware/lidar.md) | off the shelf | part maker's document |
| /scan_to_scan_filter_chain | filter1.params.use_message_range_limits | bool | not recorded | [hardware/lidar.md](../hardware/lidar.md) | off the shelf | part maker's document |
| /scan_to_scan_filter_chain | filter2.name | string | not recorded | [hardware/lidar.md](../hardware/lidar.md) | off the shelf | Hiwonder's code |
| /scan_to_scan_filter_chain | filter2.type | string | not recorded | [hardware/lidar.md](../hardware/lidar.md) | off the shelf | Hiwonder's code |
| /self_balancing | debug | bool | not recorded | [api/maker-applications.md](maker-applications.md) | custom (Hiwonder) | Hiwonder's code |
| /speed_control | period | integer | whole numbers above 0 | [rebuild/example-programs-body-and-vision.md](../rebuild/example-programs-body-and-vision.md) | custom (Hiwonder) | Hiwonder's code |
| /speed_control | stride | integer | whole numbers, 0 to 65 by a remark of the maker | [rebuild/example-programs-body-and-vision.md](../rebuild/example-programs-body-and-vision.md) | custom (Hiwonder) | Hiwonder's code |
| /static_transform_publisher_&lt;random> | frame_id | string | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /static_transform_publisher_&lt;random> | child_frame_id | string | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /static_transform_publisher_&lt;random> | translation.x | double | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /static_transform_publisher_&lt;random> | translation.y | double | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /static_transform_publisher_&lt;random> | translation.z | double | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /static_transform_publisher_&lt;random> | rotation.x | double | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /static_transform_publisher_&lt;random> | rotation.y | double | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /static_transform_publisher_&lt;random> | rotation.z | double | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /static_transform_publisher_&lt;random> | rotation.w | double | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /static_transform_publisher_&lt;random> | frame_id | string | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /static_transform_publisher_&lt;random> | child_frame_id | string | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /static_transform_publisher_&lt;random> | translation.x | double | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /static_transform_publisher_&lt;random> | translation.y | double | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /static_transform_publisher_&lt;random> | translation.z | double | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /static_transform_publisher_&lt;random> | rotation.x | double | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /static_transform_publisher_&lt;random> | rotation.y | double | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /static_transform_publisher_&lt;random> | rotation.z | double | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /static_transform_publisher_&lt;random> | rotation.w | double | not recorded | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /voice_control | source_path | string | does not apply | [rebuild/voice-programs.md](../rebuild/voice-programs.md) | custom (Hiwonder) | Hiwonder's code |
| /voice_control_move | move | bool | does not apply | [rebuild/voice-programs.md](../rebuild/voice-programs.md) | custom (Hiwonder) | Hiwonder's code |
| /voice_control_move | delay | integer | does not apply | [rebuild/voice-programs.md](../rebuild/voice-programs.md) | custom (Hiwonder) | Hiwonder's code |
<!-- END GENERATED -->

</details>

### Documentation of public parameters

The public programs have more parameters than the maker sets. Their own projects describe them:

| Parameters of | Where they are described |
|---|---|
| the position filter, `/ekf_filter_node` | [robot_localization](../overview/references.md#cra-robot-localization-source) |
| the lidar driver, `/LD19` | [LDROBOT lidar driver](../overview/references.md#ldrobot-ldlidar-ros2-source) |
| the range filter, `/scan_to_scan_filter_chain` | [laser_filters](../overview/references.md#ros-laser-filters-source) |
| the orientation filter, `/imu_filter` | [imu_tools](../overview/references.md#ccny-imu-tools-source) |
| the depth camera, `/aurora/aurora` | [Hiwonder's guide to the camera driver](../overview/references.md#maker-aurora-930-ros-guide) |
| the bridge, `/rosbridge_websocket` and `/rosapi` | [rosbridge_suite](../overview/references.md#robotwebtools-rosbridge-source) |
| the frame publishers, `/static_transform_publisher_...` | [ROS 2 coordinate frame library](../overview/references.md#ros2-geometry2-source) |
| the joint positions, `/joint_state_publisher` | [joint_state_publisher](../overview/references.md#ros-joint-state-publisher-source) |
| the frames of the robot model, `/robot_state_publisher` | [robot_state_publisher](../overview/references.md#ros-robot-state-publisher-source) |
| the correction program of the motion sensor, `/imu_calib` | [imu_calib](../overview/references.md#dpkoch-imu-calib-source), the ROS 1 original |
| mapping | [slam_toolbox](../overview/references.md#slam-toolbox-source) |
| navigation | [Nav2 documentation](../overview/references.md#nav2-documentation) |

Every value that the maker sets for the programs of mapping and navigation is on [mapping and navigation set-up](../rebuild/mapping-and-navigation-setup.md).

### The list as the robot printed it

[ros-parameters.txt](../evidence/2026-12-29-computer-and-container/ros-parameters.txt) holds what `ros2 param dump` printed for each node name on 2026-12-29. Four nodes are missing from it, because they printed nothing within the 20 seconds
allowed: `/LD19`, `/controller_client`, `/joint_control` and `/servo_manager`. `/rosapi_params` and one transform listener gave an error, and nodes that share a name were asked only once.

To compare another robot, or a rebuilt one, with this list, use the small program on [settings and calibration](../rebuild/settings-and-calibration.md#parameters-at-power-on).

How this is known: measured.

### Parameters that change nothing

If you change one of these, nothing happens: the program declares or receives them, but by its code never uses them. Most belong to the camera's driver and are meant for other cameras of the same manufacturer.

<details>
<summary>Every parameter without an effect</summary>

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=node,name,effect,running_value,known_by where=has_effect:no sort=node notes=no -->
| Node | Parameter | Effect | Value on the running robot | Known by |
|---|---|---|---|---|
| /aurora/aurora | rgb_fps | None with this camera: the driver reads the value and never uses it. The color pictures follow ir_fps. (part maker's document) | 15 (measured) | Hiwonder's code |
| /aurora/aurora | depth_frequency_fusion_threshold | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | 300.0 | measured |
| /aurora/aurora | enable_imu | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | true | measured |
| /aurora/aurora | ext_rgb_mode | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | 0 | measured |
| /aurora/aurora | filter_type | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | 1 | measured |
| /aurora/aurora | flag_enable | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | true | measured |
| /aurora/aurora | heart_timeout_times | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | 8 | measured |
| /aurora/aurora | ir_frequency_fusion_threshold | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | 16 | measured |
| /aurora/aurora | mtof_crop_down | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | 80 | measured |
| /aurora/aurora | mtof_crop_up | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | 50 | measured |
| /aurora/aurora | mtof_filter_level | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | 1 | measured |
| /aurora/aurora | outlier_point_removal_flag | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | false | measured |
| /aurora/aurora | ratio_scatter_filter_threshold | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | 0.03999999910593033 | measured |
| /aurora/aurora | shuffle_enable | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | false | measured |
| /aurora/aurora | slam_mode | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | 0 | measured |
| /aurora/aurora | stof_filter_level | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | 1 | measured |
| /aurora/aurora | stof_minimum_range | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | 10 | measured |
| /aurora/aurora | undistortion_enable | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | false | measured |
| /color_detect | use_depth_cam | None: the program never reads it. | does not apply | Hiwonder's code |
| /color_detect | roi_line.roi_up | Meant as the strip y_min, y_max, x_min, x_max for the kind line; by the code it cannot be used, see known problems. | does not apply | Hiwonder's code |
| /color_detect | roi_line.roi_center | Meant as the strip y_min, y_max, x_min, x_max for the kind line; by the code it cannot be used, see known problems. | does not apply | Hiwonder's code |
| /color_detect | roi_line.roi_down | Meant as the strip y_min, y_max, x_min, x_max for the kind line; by the code it cannot be used, see known problems. | does not apply | Hiwonder's code |
| /color_detect | roi_line.scale | None: the program never reads it. Meant as the weights of the upper, middle and lower strip. | does not apply | Hiwonder's code |
| /controller_manager | leg_controller.joint_trajectory_action_node.constraints.goal_time | None: the program never reads it. | 0.05 (measured) | Hiwonder's code |
| /controller_manager | leg_controller.joint_trajectory_action_node.min_velocity | None: the program never reads it. | 0.1 (measured) | Hiwonder's code |
| /controller_manager | arm_controller.joint_trajectory_action_node.constraints.goal_time | None: the program never reads it. | 0.05 (measured) | Hiwonder's code |
| /controller_manager | arm_controller.joint_trajectory_action_node.min_velocity | None: the program never reads it. | 0.1 (measured) | Hiwonder's code |
| /controller_manager | gripper_controller.joint_trajectory_action_node.constraints.goal_time | None: the program never reads it. | 0.05 (measured) | Hiwonder's code |
| /controller_manager | gripper_controller.joint_trajectory_action_node.min_velocity | None: the program never reads it. | 0.1 (measured) | Hiwonder's code |
| /joystick_control | init | None: the program never reads it. | true (measured) | Hiwonder's code |
| /ros_robot_controller | init_finish | None: the program declares it and never reads it. Whether the node is ready is answered by the service /ros_robot_controller/init_finish. | false (measured) | Hiwonder's code |
| /rosbridge_websocket | actual_port | None: the server writes here the port that it got. | 9090 (measured) | part maker's document |
<!-- END GENERATED -->

</details>

How this is known: the source of each program, as marked in the table.

**Next:** [launch files](ros2-launch-files.md), to see which file starts a node and hands it these values, or [settings and calibration](../rebuild/settings-and-calibration.md), to set up a rebuilt robot with them.

## Open questions

The main gap is the lidar driver: its running values are not read, so check them on your robot before you rely on them. Which changes take effect at once is known from code and documents only.

<!-- BEGIN GENERATED unknowns files=data/api/parameters.yaml -->
**Read it from the robot while it is switched on** (8)

- `data/api/parameters.yaml` ld19-product-name, ld19-topic-name, ld19-frame-id, ld19-laser-scan-dir, ld19-enable-angle-crop-func, ld19-angle-crop-min, ld19-angle-crop-max, running value: the node did not answer within the 20 seconds allowed on 2026-12-29
- `data/api/parameters.yaml` ld19-port-baudrate, default in code: the public code hands the parameter a variable that it never set, so the default is not a fixed number

**Look it up in the part maker's documents** (3)

- `data/api/parameters.yaml` imu-filter-mag-bias-x, imu-filter-mag-bias-y, imu-filter-mag-bias-z, unit: the unit of the magnetic field messages that the filter takes

**Ask Hiwonder** (7)

- `data/api/parameters.yaml` controller-manager-leg-controller-joint-trajectory-action-node-constraints-goal-time, controller-manager-leg-controller-joint-trajectory-action-node-min-velocity, controller-manager-arm-controller-joint-trajectory-action-node-constraints-goal-time, controller-manager-arm-controller-joint-trajectory-action-node-min-velocity, controller-manager-gripper-controller-joint-trajectory-action-node-constraints-goal-time, controller-manager-gripper-controller-joint-trajectory-action-node-min-velocity, unit: the code never uses the value and the settings file names no unit
- `data/api/parameters.yaml` aurora-threshold-size, unit: neither the driver's document nor the guide of the camera's library names a unit
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Where each value comes from:** list every parameter of the nodes not yet read whose running value is not the shipped value, and find out what changed it.
- TODO(saved-files): **Change a value for good:** say in which file, and in which form, to add a parameter that nothing sets today, such as `gain`, and how to pass a launch argument.
- TODO(saved-files): **Where each value comes from:** show one complete, commented settings file for the node a programmer is most likely to tune, quoted with its credit as [NOTICE](../NOTICE.md) requires.
- TODO(saved-files): **Reading and changing a parameter:** enter the range that the code enforces, and say so where it enforces none.
- TODO(robot-on): **Reading and changing a parameter:** confirm on the robot which changes take effect at once, for the sensor nodes only; never set `update_file_path` of the camera, which writes firmware into it, and nothing of a node that moves the robot.
- TODO(robot-on): **Reading and changing a parameter:** establish how to read the parameters of nodes that share a name.
- TODO(robot-on): **The list as the robot printed it:** read again the nodes that printed nothing or gave an error.
- TODO(ask-maker): which shipped values differ on robots sold with another computer, lidar or camera.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>19 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>31 places cited</summary>

  - src/driver/controller/controller/init_pose.py class InitPose
  - src/driver/controller/config/init_pose.yaml
  - src/bringup/launch/bringup.launch.py init_pose_launch
  - src/peripherals/launch/include/ld19.launch.py
  - src/peripherals/launch/include/ld19.launch.py ms200_node
  - src/driver/controller/config/ekf.yaml
  - src/driver/servo_controller/servo_controller/controller_manager.py functions __init__ and publish_joint_states
  - src/driver/controller/launch/controller.launch.py argument base_frame
  - src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py function follow_trajectory_callback
  - src/driver/servo_controller/config/servo_controller.yaml
  - src/driver/servo_controller/servo_controller/joint_position_controller.py class JointPositionController
  - src/driver/controller/controller/move_controller.py functions __init__ and odometry_publish
  - src/peripherals/launch/joystick_control.launch.py
  - src/slam/launch/include/robot.launch.py joystick_control_launch
  - src/app/launch/hand_gesture.launch.py
  - src/app/launch/intelligent_kick_node.launch.py
  - src/app/launch/line_following_node.launch.py
  - src/app/launch/object_tracking_node.launch.py
  - src/app/launch/self_balancing_node.launch.py
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py class RosRobotController, function __init__
  - src/driver/controller/launch/controller.launch.py argument imu_frame
  - src/peripherals/launch/imu_filter.launch.py
  - src/slam/launch/include/robot.launch.py rf2o_laser_odometry
  - src/simulations/rospider_description/launch/robot_description.launch.py
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py class JointTrajectoryActionController: only the names in joint_controllers are used
  - src/peripherals/launch/imu_filter.launch.py imu_calib_node
  - src/peripherals/launch/imu_filter.launch.py imu_filter_node

  </details>

- [WonderEcho Pro command words](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#Command%20Word%20Broadcast%20Protocol%20English%20Template.xlsx) ([details](../overview/references.md#maker-wonderecho-pro-command-words))
- [Hiwonder's guide to the camera driver](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/2.Configuration_and_Usage_in_ROS.html) ([details](../overview/references.md#maker-aurora-930-ros-guide))
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](../overview/references.md#ldrobot-ldlidar-ros2-source))
  - file src/demo.cpp, function ToLaserscanMessagePublish
  - file src/demo.cpp, function main
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-ros2-driver-source))

  <details>
  <summary>11 places cited</summary>

  - file src/aurora900_ros2_device.cc, constructor of Aurora900RosDevice
  - file src/ros2_device.cc, function FramePublisherThread
  - file src/aurora900_ros2_device.cc, function InitDevice
  - file src/aurora900_ros2_device.cc, function SetDeviceParams
  - file docs/usage_aurora930.md
  - src/aurora900_ros2_device.cc, function SetDeviceParams
  - file src/ros2_device.cc, constructor of RosDevice
  - file src/aurora900_ros2_device.cc, function Start
  - file src/ros2_node.cc, function main
  - file src/camera_parameters.cc, function Initialize
  - file src/aurora900_ros2_device.cc

  </details>

- [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([details](../overview/references.md#deptrum-aurora-900-sdk-guide))

  <details>
  <summary>10 places cited</summary>

  - section 5.2.12
  - section 5.2.33
  - section 5.2.37
  - section 5.2.38
  - section 5.2.35
  - section 5.2.20
  - section 5.2.39
  - section 5.2.19
  - page 35
  - section 5.2.46

  </details>

- [ROS 2 Humble documentation](https://github.com/ros2/ros2_documentation/tree/humble) ([details](../overview/references.md#ros2-humble-documentation))
- [tf2](https://github.com/ros2/geometry2/tree/0.25.6) ([details](../overview/references.md#ros2-geometry2-source)): file tf2_ros/src/static_transform_broadcaster_node.cpp at tag 0.25.6
- [joint_state_publisher](https://github.com/ros/joint_state_publisher/tree/2.4.0) ([details](../overview/references.md#ros-joint-state-publisher-source)): file joint_state_publisher/joint_state_publisher/joint_state_publisher.py, class JointStatePublisher
- [robot_state_publisher](https://github.com/ros/robot_state_publisher/tree/3.0.3) ([details](../overview/references.md#ros-robot-state-publisher-source)): file src/robot_state_publisher.cpp, class RobotStatePublisher
- [filters](https://github.com/ros/filters/tree/2.1.0) ([details](../overview/references.md#ros-filters-source)): file include/filters/filter_chain.hpp
- [diagnostic_updater](https://github.com/ros/diagnostics/tree/4.0.6/diagnostic_updater) ([details](../overview/references.md#ros-diagnostic-updater-source)): file include/diagnostic_updater/diagnostic_updater.hpp
- [rosbridge_suite](https://github.com/RobotWebTools/rosbridge_suite) ([details](../overview/references.md#robotwebtools-rosbridge-source))

  <details>
  <summary>9 places cited</summary>

  - file rosbridge_server/scripts/rosbridge_websocket.py at tag 2.0.1
  - file rosbridge_server/launch/rosbridge_websocket_launch.xml at tag 2.0.1
  - file rosbridge_library/src/rosbridge_library/capabilities/defragmentation.py at tag 2.0.1
  - file rosbridge_library/src/rosbridge_library/protocol.py at tag 2.0.1
  - file rosbridge_library/src/rosbridge_library/internal/publishers.py at tag 2.0.1
  - file rosbridge_library/src/rosbridge_library/capabilities/call_service.py at tag 2.0.1
  - file rosbridge_library/src/rosbridge_library/internal/services.py at tag 2.0.1
  - file rosbridge_library/src/rosbridge_library/capabilities/send_action_goal.py at tag 2.0.1
  - file rosapi/scripts/rosapi_node at tag 2.0.1

  </details>

- [robot_localization](https://github.com/cra-ros-pkg/robot_localization/tree/humble-devel) ([details](../overview/references.md#cra-robot-localization-source))

  <details>
  <summary>33 places cited</summary>

  - file src/ros_filter.cpp at tag 3.5.3, function loadParams
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~frequency
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~sensor_timeout
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~two_d_mode
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~[sensor]
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~[sensor]_config
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~[sensor]_differential
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~[sensor]_relative
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~[sensor]_queue_size
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~[sensor]_threshold
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~imuN_remove_gravitational_acceleration
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~[frame]
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~publish_tf
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~publish_acceleration
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~transform_time_offset
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~transform_timeout
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~initial_state
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~process_noise_covariance
  - file src/filter_base.cpp at tag 3.5.3, function reset
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~initial_estimate_covariance
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~dynamic_process_noise_covariance
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~use_control
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~control_timeout
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~smooth_lagged_data
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~history_length
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~permit_corrected_publication
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~predict_to_current_time
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~reset_on_time_jump
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~disabled_at_startup
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~gravitational_acceleration
  - file src/ros_filter.cpp at tag 3.5.3, functions loadParams and initialize
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~print_diagnostics
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~debug

  </details>

- [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox/tree/2.6.8) ([details](../overview/references.md#slam-toolbox-source))
- [Nav2 manual](https://docs.nav2.org/rolling/index.html) ([details](../overview/references.md#nav2-documentation))
- [imu_tools](https://github.com/CCNYRoboticsLab/imu_tools/tree/humble) ([details](../overview/references.md#ccny-imu-tools-source))
  - file imu_filter_madgwick/src/imu_filter_ros.cpp at tag 2.1.4, function reconfigCallback
  - file imu_filter_madgwick/src/imu_filter_ros.cpp at tag 2.1.4, constructor
- [laser_filters](https://github.com/ros-perception/laser_filters/tree/ros2) ([details](../overview/references.md#ros-laser-filters-source)): file include/laser_filters/range_filter.h at tag 2.0.7, functions configure and update
- [imu_calib (ROS 1 original)](https://github.com/dpkoch/imu_calib/tree/master) ([details](../overview/references.md#dpkoch-imu-calib-source)): file src/apply_calib.cpp

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
