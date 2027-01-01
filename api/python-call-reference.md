<!--
title: Python call reference
description: "Every call of the maker's Python libraries, one entry each -- how it is written, each argument with its unit and limits, what it returns, its import line, its hazards and the file it was read from."
part: api
status: draft
order: 11
group: Use the robot
-->
# Python call reference

This page defines the calls of the maker's Python libraries one by one: how each is written, what every argument means and in which
unit, and what comes back. [Python libraries](python-libraries.md) tells which library fits which task and what must be running before
a call can work; read that page first, and come here when you need the exact call. An entry that says "Moves the robot: yes" does so as
soon as the call runs, so read its hazards before you try it.

This page rests on the maker's code, which was read. No call on this page was run on the robot. The compiled libraries have no source,
so their calls are described from the maker's programs that use them and from the files themselves.

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](servo-control.md#holding-force))
<!-- END GENERATED -->

To find one call, search this page for its name, or look it up in the [index from A to Z](../overview/index.md), which leads to its
entry here. The entries stand in five groups, in the order of the libraries on [Python libraries](python-libraries.md#libraries-at-a-glance):

- [Leg motion calls](#leg-motion-calls): walking, stances, and the calculations for the legs.
- [Stored motion calls](#stored-motion-calls): the player of ready-made motions.
- [Arm motion calls](#arm-motion-calls): the calculations for the arm.
- [Control board calls](#control-board-calls): the library that talks to the control board without ROS 2.
- [Helper calls](#helper-calls): servo positions, pictures, settings files, speech and the rest.

## How to read an entry

Every entry has the same lines, and a line that does not apply to a call is left out. The heading is the name to search for: a class,
`Class.method` or `module.function`. The sentence below it says what the call is for.

- **Call** is what you write: the name with its arguments. An argument with `=` has a default and may be left out.
- **Arguments** gives one line for each argument: its name, then its meaning, unit and allowed values. "Has no effect" means that the
  code takes the argument and never uses it.
- **Returns** says what comes back, with its unit, and what comes back when the call fails.
- **Moves the robot** is yes if the call can make a joint move or let a joint go limp, directly or through a program that it commands.
- **Needs ROS** is yes if the call works only with ROS 2 set up and running; [Python libraries](python-libraries.md#using-them-in-your-own-program)
  shows how to set it up.
- **Import** is the Python line that makes the call available.
- **ROS interface for the same** names the topic or service that does the same job through the robot's running programs.
- **Hazards** links to the full text of each hazard of the call.
- **Compiled file** names the library file, for a call whose source the maker did not publish.
- **Known by** and **Evidence** say how the entry is known and which file and function it was read from.

A sentence after the list is a remark on that call: a trap, a precondition, or a difference from what its name promises.

## Leg motion calls

These calls belong to the [leg motion library](python-libraries.md#leg-motion-library). `ControllerClient` and its methods come first, then
`StepController` and its methods. Calls that begin with `kinematics` only calculate. The last entry is a method of `JointControl`.

<!-- BEGIN GENERATED entries file=data/api/python-libraries.yaml columns=call,arguments,returns,moves_robot,needs_ros,import_line,ros_alternative,hazards,closed_library,known_by,evidence where=kind:callable,group:leg-motion lead=purpose code=call,import_line -->
#### `ControllerClient`

Makes a ROS node named /controller_client and waits until the walking program runs.

- **Call:** `ControllerClient()`
- **Returns:** the object; waits without end if /controller is not running
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from controller.controller_client import ControllerClient`
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/controller_client.py class ControllerClient

Call rclpy.init() first.

#### `ControllerClient.traveling`

Walks a number of steps, or takes a stance.

- **Call:** `traveling(gait=2, stride=30.0, height=15.0, direction=0.0, rotation=0.0, time=0.6, steps=1, interrupt=True, relative_height=False)`
- **Arguments:**
  - `gait` -- 1 ripple, 2 tripod, 0 stops after the current step, -1 and -2 take a built-in stance; the same values as the field gait of /controller/traveling
  - `stride` -- mm
  - `height` -- mm
  - `direction` -- rad
  - `rotation` -- rad for each step
  - `time` -- s for each step
  - `steps` -- 0 walks without end
  - `interrupt` -- has no effect
  - `relative_height` -- True or False: height in percent of the body height
- **Returns:** nothing; it returns at once and does not wait for the walk
- **Moves the robot:** yes
- **Needs ROS:** yes
- **Import:** `from controller.controller_client import ControllerClient`
- **ROS interface for the same:** /controller/traveling
- **Hazards:** [Zero steps means walk until told to stop](walking.md#choose-the-values-of-a-counted-walk)
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/controller_client.py function traveling

The fields are described on the page on walking.

#### `ControllerClient.cmd_vel`

Walks at a velocity until another command arrives.

- **Call:** `cmd_vel(v_x, v_y, a_z)`
- **Arguments:**
  - `v_x` -- m/s ahead, cut to 0.12
  - `v_y` -- m/s to the left, cut to 0.10
  - `a_z` -- rad/s to the left, cut to 0.6
- **Returns:** nothing
- **Moves the robot:** yes
- **Needs ROS:** yes
- **Import:** `from controller.controller_client import ControllerClient`
- **ROS interface for the same:** /controller/cmd_vel
- **Hazards:** [A velocity command makes the robot walk without end](walking.md#walk-at-a-velocity)
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/controller_client.py function cmd_vel

#### `ControllerClient.set_build_in_pose`

Asks for a built-in stance by its name.

- **Call:** `set_build_in_pose(pose_name, duration)`
- **Arguments:**
  - `pose_name` -- such as DEFAULT_POSE
  - `duration` -- s
- **Returns:** nothing; the answer of the service is dropped
- **Moves the robot:** yes
- **Needs ROS:** yes
- **Import:** `from controller.controller_client import ControllerClient`
- **ROS interface for the same:** /controller/set_pose_1
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/controller_client.py function set_build_in_pose

It waits for the answer without running ROS itself, so it blocks for ever unless the object is spun in another thread. A wrong name ends the walking program (read in the code).

#### `ControllerClient.run_actionset`

Meant to play a stored motion or a dance. By the code it always fails.

- **Call:** `run_actionset(action_name, repeat, default_path=True)`
- **Arguments:**
  - `action_name` -- name without the ending .d6a, or dance_1, dance_2, dance_3, stop
  - `repeat` -- has no effect
  - `default_path` -- has no effect
- **Returns:** an AttributeError
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from controller.controller_client import ControllerClient`
- **ROS interface for the same:** /controller/run_actionset
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/controller_client.py function run_actionset; [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/move_controller.py function run_actionset_callback; [ros2-rosidl-python-source](../overview/references.md#ros2-rosidl-python-source) rosidl_generator_py/resource/_msg.py.em, the fixed list of fields of a message class

It fills the fields repeat and default_path, which the message type interfaces/msg/RunActionSet does not have, so nothing is sent. Publish on /controller/run_actionset yourself. No program of the maker's calls it.

#### `ControllerClient.pose_transform_euler`

Changes the height and tilt of the body by an amount, over standing feet.

- **Call:** `pose_transform_euler(translation, euler, duration)`
- **Arguments:**
  - `translation` -- (x, y, z) in mm; by the code x and y are refused
  - `euler` -- (roll, pitch, yaw) in rad
  - `duration` -- s
- **Returns:** nothing
- **Moves the robot:** yes
- **Needs ROS:** yes
- **Import:** `from controller.controller_client import ControllerClient`
- **ROS interface for the same:** /controller/pose_transform_euler
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/controller_client.py function pose_transform_euler

#### `ControllerClient.set_pose_euler`

Takes a body position and tilt over standing feet, in 0.4 s.

- **Call:** `set_pose_euler(trans, rotate)`
- **Arguments:**
  - `trans` -- (x, y, z) in mm; z is the body height, 130 in DEFAULT_POSE
  - `rotate` -- (roll, pitch, yaw) in rad
- **Returns:** nothing
- **Moves the robot:** yes
- **Needs ROS:** yes
- **Import:** `from controller.controller_client import ControllerClient`
- **ROS interface for the same:** /controller/set_pose_euler
- **Hazards:** [A posture message without a height lowers the body to the floor](walking.md#put-the-body-in-a-posture)
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/controller_client.py function set_pose_euler

#### `ControllerClient.set_leg_absolute`

Moves the foot of one leg to a place; set_leg_relatively, with the same arguments, moves it by a distance.

- **Call:** `set_leg_absolute(leg_id, x, y, z, duration)`
- **Arguments:**
  - `leg_id` -- 1 to 6
  - `x, y, z` -- mm from the center of the body
  - `duration` -- s
- **Returns:** nothing
- **Moves the robot:** yes
- **Needs ROS:** yes
- **Import:** `from controller.controller_client import ControllerClient`
- **ROS interface for the same:** /controller/set_leg_absolute and /controller/set_leg_relatively
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/controller_client.py function set_leg_absolute

#### `StepController`

Makes a ROS node named /step_controller and starts its working thread.

- **Call:** `StepController()`
- **Returns:** the object
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from controller.step_controller import StepController`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/step_controller.py class StepController

It assumes that the robot stands in DEFAULT_POSE; it does not read where the legs are. As the maker's code does, wait for the service /controller_manager/init_finish first.

#### `StepController.set_build_in_pose`

Takes a built-in stance.

- **Call:** `set_build_in_pose(pose_name, duration, interrupt=True)`
- **Arguments:**
  - `pose_name` -- such as DEFAULT_POSE
  - `duration` -- s
  - `interrupt` -- has no effect
- **Returns:** nothing; an unknown name raises an error
- **Moves the robot:** yes
- **Needs ROS:** yes
- **Import:** `from controller.step_controller import StepController`
- **ROS interface for the same:** /controller/set_pose_1
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/step_controller.py function set_build_in_pose

#### `StepController.set_step_mode`

Walks; the same values as ControllerClient.traveling. Gaits 11 and 12 only set the gait for later velocity commands.

- **Call:** `set_step_mode(gait, amplitude, height, direction, rotation, duration, repeat=1, relative_height=False)`
- **Arguments:**
  - `gait` -- 1 ripple, 2 tripod
  - `amplitude` -- step length in mm
  - `height` -- mm
  - `direction` -- rad
  - `rotation` -- rad for each step
  - `duration` -- s for each step
  - `repeat` -- number of steps; 0 walks without end
  - `relative_height` -- True or False
- **Returns:** nothing; the event `stopped` is set when nothing runs any more
- **Moves the robot:** yes
- **Needs ROS:** yes
- **Import:** `from controller.step_controller import StepController`
- **ROS interface for the same:** /controller/traveling
- **Hazards:** [Zero steps means walk until told to stop](walking.md#choose-the-values-of-a-counted-walk)
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/step_controller.py function set_step_mode

Further arguments of the function (rectify, integral, interrupt, feedback_cb) have no effect.

#### `StepController.stop_running`

Lets the robot finish its step and stops, then calls callback.

- **Call:** `stop_running(timeout=0, callback=None)`
- **Arguments:**
  - `timeout` -- s to wait; None waits without end, 0 does not wait
  - `callback` -- a function without arguments
- **Returns:** nothing
- **Moves the robot:** yes
- **Needs ROS:** yes
- **Import:** `from controller.step_controller import StepController`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/step_controller.py function stop_running

It is the only call that clears the event `stopped`. After set_step_mode clear the event yourself, then wait for it.

#### `StepController.transform_pose_euler`

Shifts and tilts the body by an amount over standing feet; without the limits of the topic.

- **Call:** `transform_pose_euler(translate, axis, euler, duration, degrees=True)`
- **Arguments:**
  - `translate` -- (x, y, z) in mm
  - `axis` -- order of the turns, such as xyz
  - `euler` -- angles in that order
  - `duration` -- s
  - `degrees` -- True for degrees, False for rad
- **Returns:** nothing
- **Moves the robot:** yes
- **Needs ROS:** yes
- **Import:** `from controller.step_controller import StepController`
- **ROS interface for the same:** /controller/pose_transform_euler
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/step_controller.py function transform_pose_euler

#### `StepController.transform_absolutely`

Takes a body position and tilt over standing feet.

- **Call:** `transform_absolutely(translate, euler, duration)`
- **Arguments:**
  - `translate` -- (x, y, z) in mm; z is the body height
  - `euler` -- (roll, pitch, yaw) in rad
  - `duration` -- s
- **Returns:** nothing
- **Moves the robot:** yes
- **Needs ROS:** yes
- **Import:** `from controller.step_controller import StepController`
- **ROS interface for the same:** /controller/set_pose_euler
- **Hazards:** [A posture message without a height lowers the body to the floor](walking.md#put-the-body-in-a-posture)
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/step_controller.py function transform_absolutely

#### `StepController.set_pose_base`

Moves all six feet to given places at once.

- **Call:** `set_pose_base(new_pose, duration, pseudo=False, update_pose=False)`
- **Arguments:**
  - `new_pose` -- six (x, y, z) in mm, leg 1 to 6
  - `duration` -- s
  - `pseudo` -- True only calculates
  - `update_pose` -- True also remembers it as the present stance
- **Returns:** nothing; an error if a foot cannot reach its place
- **Moves the robot:** yes
- **Needs ROS:** yes
- **Import:** `from controller.step_controller import StepController`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/step_controller.py function set_pose_base

#### `StepController.set_leg_position`

Moves the foot of one leg to a place.

- **Call:** `set_leg_position(leg_id, position, duration, pseudo=False, update_pose=False)`
- **Arguments:**
  - `leg_id` -- 1 to 6
  - `position` -- (x, y, z) in mm
  - `duration` -- s
  - `pseudo` -- True only calculates
  - `update_pose` -- True also remembers it
- **Returns:** the three joint angles in rad: hip, upper leg, lower leg
- **Moves the robot:** yes
- **Needs ROS:** yes
- **Import:** `from controller.step_controller import StepController`
- **ROS interface for the same:** /controller/set_leg_absolute
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/step_controller.py function set_leg_position

#### `kinematics.set_leg_position`

Works out the joint angles that bring a foot to a place. It moves nothing.

- **Call:** `kinematics.set_leg_position(leg, p)`
- **Arguments:**
  - `leg` -- 1 to 6
  - `p` -- (x, y, z) in mm from the center of the body
- **Returns:** three angles in rad: hip, upper leg, lower leg; an error if the place cannot be reached
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from kinematics import kinematics`
- **ROS interface for the same:** none
- **Compiled file:** kinematics.so
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/step_controller.py function set_pose_base; [maker-code](../overview/references.md#maker-code) src/driver/kinematics/kinematics/x_joint_control.py function set_multi_joints; [maker-code](../overview/references.md#maker-code) src/driver/kinematics/kinematics/kinematics.so the help texts in the file

In spite of its name it only calculates.

#### `kinematics.transform_pose`

Works out where a foot is after the body has been shifted and turned.

- **Call:** `kinematics.transform_pose(leg, current_pos, translate, quaternions)`
- **Arguments:**
  - `leg` -- 1 to 6
  - `current_pos` -- (x, y, z) of the foot in mm
  - `translate` -- (x, y, z) in mm
  - `quaternions` -- (x, y, z, w)
- **Returns:** the new (x, y, z) in mm
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from kinematics import kinematics`
- **ROS interface for the same:** none
- **Compiled file:** kinematics.so
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/kinematics/kinematics/kinematics_calculate.py; [maker-code](../overview/references.md#maker-code) src/driver/kinematics/kinematics/kinematics.so the help texts in the file

#### `kinematics.set_step_mode`

Works out the foot positions of one sixth of a step.

- **Call:** `kinematics.set_step_mode(subdivision, step, leg_positions, gait, amplitude, height, direction, rotation)`
- **Arguments:**
  - `subdivision` -- number of positions wanted
  - `step` -- which sixth, 0 to 5
  - `leg_positions` -- six (x, y, z) in mm, where the feet are at the beginning of this sixth
  - `gait` -- 1 ripple, 2 tripod
  - `amplitude` -- step length in mm
  - `height` -- mm
  - `direction` -- rad
  - `rotation` -- rad with an amplitude of 0, otherwise a share from -1 to 1 of turning in the walk
- **Returns:** one list of 6 x subdivision places [x, y, z] in mm: first all places of leg 1, then those of leg 2, and so on
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from kinematics import kinematics`
- **ROS interface for the same:** none
- **Compiled file:** kinematics.so
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/move.py function MovingGenerator; [maker-code](../overview/references.md#maker-code) src/driver/kinematics/kinematics/kinematics.so the help texts in the file

#### `kinematics.cmd_vel_basic_data`

First of three calls that work out walking at a velocity; the others are cmd_vel_aep_pep and cmd_vel_new_point.

- **Call:** `kinematics.cmd_vel_basic_data(velocity_x, velocity_y, angular_z, period)`
- **Arguments:**
  - `velocity_x, velocity_y` -- mm/s
  - `angular_z` -- rad/s
  - `period` -- s for each step
- **Returns:** a list of four numbers that cmd_vel_aep_pep takes: two offsets in mm, a sine and a cosine
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from kinematics import kinematics`
- **ROS interface for the same:** none
- **Compiled file:** kinematics.so
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/move.py function CmdVelGenerator; [maker-code](../overview/references.md#maker-code) src/driver/kinematics/kinematics/kinematics.so the help texts in the file

#### `kinematics.cmd_vel_aep_pep`

Second call for walking at a velocity: works out the front end and the rear end of the way of each foot.

- **Call:** `kinematics.cmd_vel_aep_pep(cur_pose, aep_offset_x, aep_offset_y, frac_theta_2_sin, frac_theta_2_cos)`
- **Arguments:**
  - `cur_pose` -- six (x, y, z) in mm, the stance
  - `the other four` -- what cmd_vel_basic_data returned
- **Returns:** a list of two lists of six places [x, y, z] in mm: front ends, then rear ends
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from kinematics import kinematics`
- **ROS interface for the same:** none
- **Compiled file:** kinematics.so
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/move.py function CmdVelGenerator; [maker-code](../overview/references.md#maker-code) src/driver/kinematics/kinematics/kinematics.so function at 0xB270

#### `kinematics.cmd_vel_new_point`

Third call for walking at a velocity: works out where all six feet are at one moment of the cycle.

- **Call:** `kinematics.cmd_vel_new_point(gait, height, phase, aep, pep)`
- **Arguments:**
  - `gait` -- a number of its own: 1 tripod, 2 ripple, 3 one foot at a time; another number is an internal error
  - `height` -- mm
  - `phase` -- rad, 0 to 2 pi for one cycle
  - `aep, pep` -- the two lists of cmd_vel_aep_pep
- **Returns:** a list of six places [x, y, z] in mm
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from kinematics import kinematics`
- **ROS interface for the same:** none
- **Compiled file:** kinematics.so
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/move.py function CmdVelGenerator; [maker-code](../overview/references.md#maker-code) src/driver/kinematics/kinematics/kinematics.so function at 0xB734 and tables at 0x48ED0

Here 1 is tripod and 2 is ripple, the other way round than in walking commands and in set_step_mode.

#### `kinematics_calculate.transform_euler`

Works out where all six feet are after the body has been shifted and turned, the turn given as angles.

- **Call:** `kinematics_calculate.transform_euler(pose, translate, axis, euler, degrees=True)`
- **Arguments:**
  - `pose` -- six (x, y, z) in mm
  - `translate` -- (x, y, z) in mm
  - `axis` -- order of the turns, such as xyz
  - `euler` -- angles in that order
  - `degrees` -- True for degrees, False for rad
- **Returns:** six (x, y, z) in mm
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from kinematics import kinematics_calculate`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/kinematics/kinematics/kinematics_calculate.py function transform_euler

#### `kinematics_calculate.transform_quat`

Works out where all six feet are after the body has been shifted and turned, the turn given as a quaternion.

- **Call:** `kinematics_calculate.transform_quat(pose, translate, quaternion)`
- **Arguments:**
  - `pose` -- six (x, y, z) in mm
  - `translate` -- (x, y, z) in mm
  - `quaternion` -- (x, y, z, w)
- **Returns:** six (x, y, z) in mm
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from kinematics import kinematics_calculate`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/kinematics/kinematics/kinematics_calculate.py function transform_quat

#### `JointControl.set_multi_joints`

Moves several leg joints to angles.

- **Call:** `set_multi_joints(duration, data, joints_state=None)`
- **Arguments:**
  - `duration` -- s
  - `data` -- list of (joint number 1 to 18, angle in rad); joint numbers count hip, upper leg, lower leg from leg 1 on
  - `joints_state` -- a dictionary from joint name, such as coxa_joint_LF, to the present angle in rad, or None
- **Returns:** the new dictionary; an error for an unknown joint or an angle beyond 120 degrees either way
- **Moves the robot:** yes
- **Needs ROS:** yes
- **Import:** `from kinematics.x_joint_control import JointControl`
- **ROS interface for the same:** /servo_controller
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/kinematics/kinematics/x_joint_control.py function set_multi_joints

Make the object with JointControl(); it is a ROS node named /joint_control. set_joint does the same for one joint.
<!-- END GENERATED -->

## Stored motion calls

The first entry makes the object of the [stored motion player](python-libraries.md#stored-motion-player), and the other three are its
methods. The two that play a motion return nothing, so your program does not learn from them that a file was missing.

<!-- BEGIN GENERATED entries file=data/api/python-libraries.yaml columns=call,arguments,returns,moves_robot,needs_ros,import_line,ros_alternative,hazards,closed_library,known_by,evidence where=kind:callable,group:stored-motion-player lead=purpose code=call,import_line -->
#### `ActionGroupController`

Makes a player.

- **Call:** `ActionGroupController(pub, action_path, status_pub=None)`
- **Arguments:**
  - `pub` -- a publisher of servo_controller_msgs/msg/ServosPosition on servo_controller
  - `action_path` -- the folder /home/ubuntu/software/actionset_editor/ActionGroups
  - `status_pub` -- a publisher of std_msgs/msg/Bool for the messages of /action_complete, or None
- **Returns:** the object
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from servo_controller.action_group_controller import ActionGroupController`
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/servo_controller/action_group_controller.py class ActionGroupController

#### `ActionGroupController.run_action`

Plays a stored motion and waits until it has ended.

- **Call:** `run_action(actNum, lock_servos='')`
- **Arguments:**
  - `actNum` -- the name without the ending .d6a
  - `lock_servos` -- a dictionary from servo ID, as text, to a position in counts that replaces the stored one, such as {'24': 700}
- **Returns:** nothing, also when the file does not exist or another motion runs in the same object; it only prints a line
- **Moves the robot:** yes
- **Needs ROS:** yes
- **Import:** `from servo_controller.action_group_controller import ActionGroupController`
- **ROS interface for the same:** /controller/run_actionset
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/servo_controller/action_group_controller.py function run_action

Every stored motion commands the legs and the arm.

#### `ActionGroupController.start_action_thread`

Plays a stored motion and returns at once.

- **Call:** `start_action_thread(actNum, lock_servos='')`
- **Arguments:**
  - `actNum` -- as for run_action
  - `lock_servos` -- as for run_action
- **Returns:** nothing; the end is told only through status_pub
- **Moves the robot:** yes
- **Needs ROS:** yes
- **Import:** `from servo_controller.action_group_controller import ActionGroupController`
- **ROS interface for the same:** /controller/run_actionset
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/servo_controller/action_group_controller.py function start_action_thread

#### `ActionGroupController.stop_action_group`

Ends the motion that this object plays, before its next stored position.

- **Call:** `stop_action_group()`
- **Returns:** nothing
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from servo_controller.action_group_controller import ActionGroupController`
- **ROS interface for the same:** /controller/run_actionset
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/servo_controller/action_group_controller.py function stop_action_group

The step under way is finished first. After a stop no message that the motion has ended is sent.
<!-- END GENERATED -->

## Arm motion calls

None of the calls of the [arm motion library](python-libraries.md#arm-motion-library) moves the robot. The last two only build a request
for a service, which you then send yourself.

<!-- BEGIN GENERATED entries file=data/api/python-libraries.yaml columns=call,arguments,returns,moves_robot,needs_ros,import_line,ros_alternative,hazards,closed_library,known_by,evidence where=kind:callable,group:arm-motion lead=purpose code=call,import_line -->
#### `ForwardKinematics`

Makes the calculator for the gripper's place.

- **Call:** `ForwardKinematics(debug=False)`
- **Arguments:**
  - `debug` -- True prints an angle that is out of its range
- **Returns:** the object
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from arm_kinematics.forward_kinematics import ForwardKinematics`
- **Compiled file:** forward_kinematics.so
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/kinematics_demo.py

#### `ForwardKinematics.get_fk`

Works out the gripper's place from five joint angles.

- **Call:** `get_fk(angle)`
- **Arguments:**
  - `angle` -- five angles in rad, joint1 to joint5, as pulse2angle gives them
- **Returns:** [[x, y, z] in m, orientation as a quaternion message]; False if an angle is out of range
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from arm_kinematics.forward_kinematics import ForwardKinematics`
- **ROS interface for the same:** /arm_kinematics/set_joint_value_target
- **Compiled file:** forward_kinematics.so
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py; [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/kinematics_demo.py; [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/forward_kinematics.so, function get_fk

#### `get_ik`

Works out all arm positions that bring the gripper to a place with a pitch.

- **Call:** `get_ik(position, pitch, pitch_range, roll=0, resolution=1)`
- **Arguments:**
  - `position` -- [x, y, z] in m
  - `pitch` -- degrees, -180 to 180, positive down
  - `pitch_range` -- [lowest, highest] pitch in degrees to try if the wanted one has no solution
  - `roll` -- degrees, turn of the wrist
  - `resolution` -- degrees between tries, not 0
- **Returns:** a list with one or two entries, each [list of positions, each five joint angles in rad, [roll, pitch, yaw] in degrees]; an empty list if there is none
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from arm_kinematics.inverse_kinematics import get_ik, set_link, get_link, set_joint_range, get_joint_range`
- **ROS interface for the same:** /arm_kinematics/set_pose_target
- **Compiled file:** inverse_kinematics.so
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py; [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/kinematics_demo.py; [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, function get_ik

position and pitch_range must be lists. The maker's service hands its resolution over as the fourth value, which is the roll. The service picks the solution nearest to the present position; this function gives them all.

#### `get_position_ik`

Works out the arm position for a place and a full orientation of the gripper.

- **Call:** `get_position_ik(x, y, z, roll, pitch, yaw)`
- **Arguments:**
  - `x, y, z` -- m
  - `roll, pitch, yaw` -- degrees
- **Returns:** a list of solutions for angle2pulse; an empty list if there is none
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from arm_kinematics.inverse_kinematics import get_position_ik`
- **ROS interface for the same:** none
- **Compiled file:** inverse_kinematics.so
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/kinematics_demo.py; [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, function get_position_ik

Only the maker's demonstration uses it. It does not check that the yaw fits the place: with one that does not, a solution can be wrong.

#### `get_link, set_link`

Reads or changes the arm's lengths used in the calculation; get_link() reads them.

- **Call:** `set_link(base_link, link1, link2, link3, tool_link)`
- **Arguments:**
  - `base_link, link1, link2, link3, tool_link` -- m
- **Returns:** get_link gives the five lengths in m
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from arm_kinematics.inverse_kinematics import get_ik, set_link, get_link, set_joint_range, get_joint_range`
- **ROS interface for the same:** /arm_kinematics/get_link and /arm_kinematics/set_link
- **Compiled file:** inverse_kinematics.so
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py; [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/kinematics_demo.py

ForwardKinematics has functions of the same names with lengths of its own; change both.

#### `get_joint_range, set_joint_range`

Reads or changes the joint ranges used in the calculation; get_joint_range('deg') reads them.

- **Call:** `set_joint_range(joint1, joint2, joint3, joint4, joint5, 'deg')`
- **Arguments:**
  - `joint1 to joint5` -- [lowest, highest]
  - `the last argument` -- the unit, deg or rad
- **Returns:** get_joint_range gives five pairs
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from arm_kinematics.inverse_kinematics import get_ik, set_link, get_link, set_joint_range, get_joint_range`
- **ROS interface for the same:** /arm_kinematics/get_joint_range and /arm_kinematics/set_joint_range
- **Compiled file:** inverse_kinematics.so
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py; [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/kinematics_demo.py

ForwardKinematics has functions of the same names with ranges of its own; change both.

#### `transform.pulse2angle`

Turns the positions of servos 19 to 23 into the joint angles of the calculation.

- **Call:** `transform.pulse2angle(pulse)`
- **Arguments:**
  - `pulse` -- five positions in counts, servo 19 to 23
- **Returns:** five angles in rad
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from arm_kinematics import transform`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/transform.py function pulse2angle

1000 counts are 240 degrees. At 500 counts: joint1 0, joint2 -90, joint3 0, joint4 -90, joint5 0 degrees. More counts turn joints 1 and 5 to larger angles, joints 2, 3 and 4 to smaller ones.

#### `transform.angle2pulse`

Turns joint angles of the calculation into positions of servos 19 to 23.

- **Call:** `transform.angle2pulse(angle, convert_int=False)`
- **Arguments:**
  - `angle` -- a list of solutions, each five angles in rad
  - `convert_int` -- True rounds toward zero
- **Returns:** a list with five positions in counts for each solution; it does not limit them to 0 to 1000
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from arm_kinematics import transform`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/transform.py function angle2pulse

#### `transform.qua2rpy`

Turns a quaternion into roll, pitch and yaw.

- **Call:** `transform.qua2rpy(qua)`
- **Arguments:**
  - `qua` -- a Quaternion message, or (x, y, z, w)
- **Returns:** (roll, pitch, yaw) in degrees
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from arm_kinematics import transform`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/transform.py function qua2rpy

sdk.common has a function of the same name that gives rad.

#### `set_pose_target`

Builds the request for the service /arm_kinematics/set_pose_target. It neither calls the service nor moves the arm.

- **Call:** `set_pose_target(position, pitch, pitch_range=[-180.0, 180.0], resolution=1.0, duration=1.0)`
- **Arguments:**
  - `position` -- [x, y, z] in m
  - `pitch` -- degrees
  - `pitch_range` -- [lowest, highest] in degrees
  - `resolution` -- degrees
  - `duration` -- s; not used by the service
- **Returns:** a request of the type arm_kinematics_msgs/srv/SetRobotPose
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from arm_kinematics.kinematics_control import set_pose_target, set_joint_value_target`
- **ROS interface for the same:** /arm_kinematics/set_pose_target
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/kinematics_control.py function set_pose_target

#### `set_joint_value_target`

Builds the request for the service /arm_kinematics/set_joint_value_target. It moves nothing.

- **Call:** `set_joint_value_target(joint_value)`
- **Arguments:**
  - `joint_value` -- five positions in counts, servo 19 to 23
- **Returns:** a request of the type arm_kinematics_msgs/srv/SetJointValue
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from arm_kinematics.kinematics_control import set_pose_target, set_joint_value_target`
- **ROS interface for the same:** /arm_kinematics/set_joint_value_target
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/kinematics_control.py function set_joint_value_target
<!-- END GENERATED -->

## Control board calls

The first entry makes the object of the [control board library](python-libraries.md#control-board-library); all others are methods of it.
A call that sets something returns nothing and reports no error, so a program does not learn from it whether the board obeyed.

<!-- BEGIN GENERATED entries file=data/api/python-libraries.yaml columns=call,arguments,returns,moves_robot,needs_ros,import_line,ros_alternative,hazards,closed_library,known_by,evidence where=kind:callable,group:control-board lead=purpose code=call,import_line -->
#### `Board`

Opens the serial link, with the lines RTS and DTR off, and starts the receiving thread.

- **Call:** `Board(device="/dev/rrc", baudrate=1000000, timeout=5)`
- **Arguments:**
  - `device` -- serial device
  - `baudrate` -- bits per second; the board uses 1000000
  - `timeout` -- s
- **Returns:** the object; an error of pySerial if the port cannot be opened
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **Hazards:** [Opening the control board's serial port carelessly can stop the board](control-board-serial-protocol.md#link-settings)
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py class Board

Stop the robot's programs first; their driver holds the same port. There is no function to close it: call `board.port.close()` after `enable_reception(False)`.

#### `Board.enable_reception`

Switches receiving on or off. It is off at first, and every read needs it on.

- **Call:** `enable_reception(enable=True)`
- **Arguments:**
  - `enable` -- True or False
- **Returns:** nothing
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/enable_reception
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function enable_reception

By the code the receiving thread ends for good when nothing arrives for 5 s while receiving is on.

#### `Board.get_battery`

Reads the supply voltage from the last report.

- **Call:** `get_battery()`
- **Returns:** mV as a whole number; None if no report has come
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/battery
- **Hazards:** [By the published firmware a low battery only makes the board beep](../hardware/power.md#voltages-at-which-something-happens)
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function get_battery

The comment in the code calls the unit mAh.

#### `Board.get_button`

Reads the last event of the buttons K1 and K2 of the board.

- **Call:** `get_button()`
- **Returns:** (button, state), button 1 or 2, state 1 pressed and 0 clicked; None if there is none
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/button
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function get_button

The comment in the code gives the two states the other way round. Other events, such as a long press, give None.

#### `Board.get_imu`

Reads the oldest waiting sample of the motion sensor.

- **Call:** `get_imu()`
- **Returns:** (ax, ay, az, gx, gy, gz): accelerations in g, turning rates in degrees per second; None if there is none
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/imu_raw
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function get_imu

The units follow from the driver, which multiplies by 9.80665 and turns degrees into radians. The values are raw, with an offset at rest.

#### `Board.get_gamepad`

Reads the state of the gamepad.

- **Call:** `get_gamepad()`
- **Returns:** (axes, buttons): 8 numbers from -1 to 1 (lx, ly, rx, ry, r2, l2, hat_x, hat_y) and 16 of 0 or 1; None if there is none
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/joy
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function get_gamepad

#### `Board.get_sbus`

Reads a radio receiver for model aircraft; the board has no socket for one.

- **Call:** `get_sbus()`
- **Returns:** 16 numbers, 2 x (raw - 192) / 1600 - 1, which is -1 to 1 for raw values from 192 to 1792; on a lost signal 0.5, and 0 for places 4 to 7 counted from 0; None if there is none
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/sbus
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function get_sbus

#### `Board.set_led`

Blinks, lights or darkens the light LED1 of the board.

- **Call:** `set_led(on_time, off_time, repeat=1, led_id=1)`
- **Arguments:**
  - `on_time` -- s, 0 to 65.535
  - `off_time` -- s, 0 to 65.535; 0 leaves it on
  - `repeat` -- rounds, 0 to 65535; 0 goes on without end
  - `led_id` -- 1; the published firmware file acts on no other
- **Returns:** nothing; no error is reported
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/set_led
- **Hazards:** [A beep or light time out of range can end the servo driver](using-display-and-controls.md#buzzer)
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function set_led; [maker-control-board-firmware](../overview/references.md#maker-control-board-firmware) address 0x0801149E, the loads of the three times

The published firmware file reads the times from other bytes than the library writes, so what the light does has to be tried.

#### `Board.set_buzzer`

Sounds the buzzer.

- **Call:** `set_buzzer(freq, on_time, off_time, repeat=1)`
- **Arguments:**
  - `freq` -- Hz, whole number
  - `on_time` -- s, 0 to 65.535
  - `off_time` -- s, 0 to 65.535; 0 makes one tone without end
  - `repeat` -- tones, 0 to 65535; 0 goes on until the next command
- **Returns:** nothing; no error is reported
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/set_buzzer
- **Hazards:** [A beep or light time out of range can end the servo driver](using-display-and-controls.md#buzzer)
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function set_buzzer

#### `Board.set_oled_text`

Writes a line of the small display.

- **Call:** `set_oled_text(line, text)`
- **Arguments:**
  - `line` -- 1 or 2
  - `text` -- plain ASCII, at most 23 characters by the published firmware file; an empty text clears the line
- **Returns:** nothing; no error is reported
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/set_oled
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function set_oled_text; [maker-control-board-firmware](../overview/references.md#maker-control-board-firmware) address 0x080114B0

#### `Board.set_motor_speed`

Sets the speed of wheel motors; the ROSpider has none.

- **Call:** `set_motor_speed(speeds)`
- **Arguments:**
  - `speeds` -- list of [motor number, revolutions per second]
- **Returns:** nothing; no error is reported
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/set_motor
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function set_motor_speed

#### `Board.pwm_servo_set_position`

Moves hobby servos; the board has no socket for them.

- **Call:** `pwm_servo_set_position(duration, positions)`
- **Arguments:**
  - `duration` -- s
  - `positions` -- list of [servo ID, pulse width in microseconds]
- **Returns:** nothing; no error is reported
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/pwm_servo/set_state
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function pwm_servo_set_position

#### `Board.pwm_servo_set_offset`

Shifts the pulse width of a hobby servo; the board has no socket for one.

- **Call:** `pwm_servo_set_offset(servo_id, offset)`
- **Arguments:**
  - `servo_id` -- number of the output, 1 to 4
  - `offset` -- -128 to 127
- **Returns:** nothing; no error is reported
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/pwm_servo/set_state, field offset
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function pwm_servo_set_offset

#### `Board.pwm_servo_read_position`

Asks the board for the pulse width of a hobby servo; the board has no socket for one.

- **Call:** `pwm_servo_read_position(servo_id)`
- **Arguments:**
  - `servo_id` -- number of the output, 1 to 4
- **Returns:** the pulse width in microseconds as a bare number, not in a list; waits for ever if the board does not answer
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** none that works; a request to /ros_robot_controller/pwm_servo/get_state ends the driver
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py functions pwm_servo_read_position and pwm_servo_read_and_unpack

#### `Board.pwm_servo_read_offset`

Asks the board for the offset of a hobby servo; the board has no socket for one.

- **Call:** `pwm_servo_read_offset(servo_id)`
- **Arguments:**
  - `servo_id` -- number of the output, 1 to 4
- **Returns:** the offset as a bare number, not in a list; waits for ever if the board does not answer
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** none that works; a request to /ros_robot_controller/pwm_servo/get_state ends the driver
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py functions pwm_servo_read_offset and pwm_servo_read_and_unpack

#### `Board.bus_servo_set_position`

Moves one or more servos to positions within a time.

- **Call:** `bus_servo_set_position(duration, positions)`
- **Arguments:**
  - `duration` -- s; 0 to 65.535; the packet holds whole ms, and a time outside wraps round without an error, so 66 s becomes 0.46 s, a jump
  - `positions` -- list of [servo ID, position], position in counts from 0 to 1000, 500 is the middle
- **Returns:** nothing; no error is reported
- **Moves the robot:** yes
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/bus_servo/set_position; better /servo_controller, which limits the values
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_set_position

It checks nothing. Positions must be whole numbers; one below 0 or above 65535 raises an error, one from 1001 to 65535 is sent on as it is. The whole range of 1000 counts is 240 degrees.

#### `Board.bus_servo_stop`

Stops servos where they are; they keep holding.

- **Call:** `bus_servo_stop(servo_id)`
- **Arguments:**
  - `servo_id` -- a list of servo IDs, also for one servo
- **Returns:** nothing; no error is reported
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/bus_servo/set_state, field stop
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_stop

Not tried on the robot.

#### `Board.bus_servo_enable_torque`

Releases a servo or makes it hold. The name is the wrong way round: True releases, False holds. (Hiwonder's code)

- **Call:** `bus_servo_enable_torque(servo_id, enable)`
- **Arguments:**
  - `servo_id` -- ID of the servo, 1 to 24
  - `enable` -- True lets the servo go limp, False makes it hold
- **Returns:** nothing; no error is reported
- **Moves the robot:** yes
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/bus_servo/set_state, field enable_torque
- **Hazards:** [Asking to enable the holding force releases the servo](servo-control.md#holding-force); [Servos without power or holding force let the robot fall](servo-control.md#holding-force)
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_enable_torque; [maker-control-board-firmware](../overview/references.md#maker-control-board-firmware) address 0x080118F2

On the examined robot the packet for True released a servo and the packet for False made it hold. They were sent by another program; the call itself was not tried.

#### `Board.bus_servo_set_id`

Gives a servo another ID, which it keeps without power.

- **Call:** `bus_servo_set_id(servo_id_now, servo_id_new)`
- **Arguments:**
  - `servo_id_now` -- present ID; 254 reaches every connected servo
  - `servo_id_new` -- new ID
- **Returns:** nothing; no error is reported
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/bus_servo/set_state, fields present_id and target_id
- **Hazards:** [One wrong ID write can give many servos the same ID](../hardware/servos.md#replace-a-servo)
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_set_id

#### `Board.bus_servo_set_offset`

Shifts the zero point of a servo for trying; the servo turns by the difference at once.

- **Call:** `bus_servo_set_offset(servo_id, offset)`
- **Arguments:**
  - `servo_id` -- ID of the servo, 1 to 24
  - `offset` -- counts; the servo protocol allows -125 to 125
- **Returns:** nothing; no error is reported
- **Moves the robot:** yes
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/bus_servo/set_state, field offset
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_set_offset

#### `Board.bus_servo_save_offset`

Stores the offset in the servo, so that it is kept without power.

- **Call:** `bus_servo_save_offset(servo_id)`
- **Arguments:**
  - `servo_id` -- ID of the servo, 1 to 24
- **Returns:** nothing; no error is reported
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/bus_servo/set_state, field save_offset
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_save_offset

#### `Board.bus_servo_set_angle_limit`

Sets the range of positions within which a servo moves.

- **Call:** `bus_servo_set_angle_limit(servo_id, limit)`
- **Arguments:**
  - `servo_id` -- ID of the servo, 1 to 24
  - `limit` -- [lowest, highest] in counts, 0 to 1000
- **Returns:** nothing; no error is reported
- **Moves the robot:** yes
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/bus_servo/set_state, field position_limit
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_set_angle_limit

#### `Board.bus_servo_set_vin_limit`

Sets the supply voltages between which a servo works; outside them it lets go.

- **Call:** `bus_servo_set_vin_limit(servo_id, limit)`
- **Arguments:**
  - `servo_id` -- ID of the servo, 1 to 24
  - `limit` -- [lowest, highest] in mV
- **Returns:** nothing; no error is reported
- **Moves the robot:** yes
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/bus_servo/set_state, field voltage_limit
- **Hazards:** [Servos without power or holding force let the robot fall](servo-control.md#holding-force); [A servo that is too hot or outside its voltage limits lets go](../hardware/servos.md#what-makes-a-servo-let-go)
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_set_vin_limit

#### `Board.bus_servo_set_temp_limit`

Sets the inside temperature at which a servo lets go.

- **Call:** `bus_servo_set_temp_limit(servo_id, limit)`
- **Arguments:**
  - `servo_id` -- ID of the servo, 1 to 24
  - `limit` -- degrees C
- **Returns:** nothing; no error is reported
- **Moves the robot:** yes
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/bus_servo/set_state, field max_temperature_limit
- **Hazards:** [Servos without power or holding force let the robot fall](servo-control.md#holding-force); [A servo that is too hot or outside its voltage limits lets go](../hardware/servos.md#what-makes-a-servo-let-go)
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_set_temp_limit

#### `Board.bus_servo_read_id`

Reads the ID of a servo; with 254, of the only servo connected.

- **Call:** `bus_servo_read_id(servo_id=254)`
- **Arguments:**
  - `servo_id` -- ID, or 254 for any
- **Returns:** the ID, in a list of one; None if the board reports that the servo is silent; waits for ever if the board does not answer or receiving is off
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/bus_servo/get_state, field get_id
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_id

#### `Board.bus_servo_read_position`

Reads where a servo is.

- **Call:** `bus_servo_read_position(servo_id)`
- **Arguments:**
  - `servo_id` -- ID of the servo, 1 to 24
- **Returns:** the position in counts; it can be below 0 or above 1000, in a list of one; None if the board reports that the servo is silent; waits for ever if the board does not answer or receiving is off
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/bus_servo/get_state, field get_position
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_position

#### `Board.bus_servo_read_offset`

Reads the stored offset of a servo.

- **Call:** `bus_servo_read_offset(servo_id)`
- **Arguments:**
  - `servo_id` -- ID of the servo, 1 to 24
- **Returns:** the offset in counts, in a list of one; None if the board reports that the servo is silent; waits for ever if the board does not answer or receiving is off
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/bus_servo/get_state, field get_offset
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_offset

#### `Board.bus_servo_read_vin`

Reads the supply voltage that a servo measures.

- **Call:** `bus_servo_read_vin(servo_id)`
- **Arguments:**
  - `servo_id` -- ID of the servo, 1 to 24
- **Returns:** mV, in a list of one; None if the board reports that the servo is silent; waits for ever if the board does not answer or receiving is off
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** none that is safe; the ROS request for it ends the driver
- **Hazards:** [Requests for servo state can end the program that drives every servo](servo-control.md#ask-a-servo-where-it-really-is)
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_vin

#### `Board.bus_servo_read_temp`

Reads the inside temperature of a servo.

- **Call:** `bus_servo_read_temp(servo_id)`
- **Arguments:**
  - `servo_id` -- ID of the servo, 1 to 24
- **Returns:** degrees C, in a list of one; None if the board reports that the servo is silent; waits for ever if the board does not answer or receiving is off
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/bus_servo/get_state, field get_temperature
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_temp

#### `Board.bus_servo_read_temp_limit`

Reads the temperature at which a servo lets go.

- **Call:** `bus_servo_read_temp_limit(servo_id)`
- **Arguments:**
  - `servo_id` -- ID of the servo, 1 to 24
- **Returns:** degrees C, in a list of one; None if the board reports that the servo is silent; waits for ever if the board does not answer or receiving is off
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/bus_servo/get_state, field get_max_temperature_limit
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_temp_limit

#### `Board.bus_servo_read_angle_limit`

Reads the position limits stored in a servo.

- **Call:** `bus_servo_read_angle_limit(servo_id)`
- **Arguments:**
  - `servo_id` -- ID of the servo, 1 to 24
- **Returns:** [lowest, highest] in counts; None if the board reports that the servo is silent; waits for ever if the board does not answer or receiving is off
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/bus_servo/get_state, field get_position_limit
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_angle_limit

#### `Board.bus_servo_read_vin_limit`

Reads the voltage limits stored in a servo.

- **Call:** `bus_servo_read_vin_limit(servo_id)`
- **Arguments:**
  - `servo_id` -- ID of the servo, 1 to 24
- **Returns:** [lowest, highest] in mV; None if the board reports that the servo is silent; waits for ever if the board does not answer or receiving is off
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** /ros_robot_controller/bus_servo/get_state, field get_voltage_limit
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_vin_limit

#### `Board.bus_servo_read_torque_state`

Reads whether a servo holds its position.

- **Call:** `bus_servo_read_torque_state(servo_id)`
- **Arguments:**
  - `servo_id` -- ID of the servo, 1 to 24
- **Returns:** 1 holding, 0 released, in a list of one; None if the board reports that the servo is silent; waits for ever if the board does not answer or receiving is off
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from ros_robot_controller.ros_robot_controller_sdk import Board`
- **ROS interface for the same:** none that is safe; the ROS request for it ends the driver
- **Hazards:** [Requests for servo state can end the program that drives every servo](servo-control.md#ask-a-servo-where-it-really-is)
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_torque_state
<!-- END GENERATED -->

## Helper calls

The first entry, `set_servo_position`, is the only one of this group that moves the robot, and the only one with a ROS interface for the
same job. All others belong to the [helper modules](python-libraries.md#helper-modules).

<!-- BEGIN GENERATED entries file=data/api/python-libraries.yaml columns=call,arguments,returns,moves_robot,needs_ros,import_line,ros_alternative,hazards,closed_library,known_by,evidence where=kind:callable,group:helpers lead=purpose code=call,import_line -->
#### `set_servo_position`

Moves servos to positions within a time, through the servo program.

- **Call:** `set_servo_position(pub, duration, positions)`
- **Arguments:**
  - `pub` -- a publisher of servo_controller_msgs/msg/ServosPosition on /servo_controller
  - `duration` -- s; the servo program limits it to 0.02 to 30
  - `positions` -- ((servo ID, position in counts), ...); the servo program limits positions to 0 to 1000
- **Returns:** nothing
- **Moves the robot:** yes
- **Needs ROS:** yes
- **Import:** `from servo_controller.bus_servo_control import set_servo_position`
- **ROS interface for the same:** /servo_controller
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/servo_controller/bus_servo_control.py; [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/servo_controller/controller_manager.py

The usual way of the maker's programs to move the arm. Servos 1 to 18 are the legs, 19 to 24 the arm.

#### `common.get_yaml_data, common.save_yaml_data`

Reads a settings file; common.save_yaml_data(data, yaml_file) writes one.

- **Call:** `common.get_yaml_data(yaml_file)`
- **Arguments:**
  - `yaml_file` -- path
  - `data` -- what to write; keys are written in alphabetical order
- **Returns:** the content; None for an empty file; an error if the file is missing
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from sdk import common`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/common.py function get_yaml_data

#### `common.val_map, common.set_range`

Turns a number from one range into another; common.set_range(x, x_min, x_max) cuts it to a range.

- **Call:** `common.val_map(x, in_min, in_max, out_min, out_max)`
- **Arguments:**
  - `x` -- the number
  - `the others` -- the ends of the two ranges
- **Returns:** the new number
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from sdk import common`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/common.py function val_map

#### `common.qua2rpy, common.rpy2qua`

Turns a quaternion into roll, pitch and yaw; common.rpy2qua(roll, pitch, yaw) turns them back.

- **Call:** `common.qua2rpy(qua)`
- **Arguments:**
  - `qua` -- a Quaternion message, or (x, y, z, w)
- **Returns:** (roll, pitch, yaw) in rad
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from sdk import common`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/common.py function qua2rpy

arm_kinematics.transform has a function of the same name that gives degrees.

#### `common.xyz_quat_to_mat and relatives`

Makes a 4 x 4 matrix from a place and a rotation; xyz_euler_to_mat and xyz_rot_to_mat do so from angles or a rotation matrix, mat_to_xyz_euler goes back.

- **Call:** `common.xyz_quat_to_mat(xyz, quat)`
- **Arguments:**
  - `xyz` -- place
  - `quat` -- (w, x, y, z), the order of the library transforms3d
  - `angles` -- (roll, pitch, yaw) in degrees; with degrees=False in rad
- **Returns:** a 4 x 4 array
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from sdk import common`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/common.py function xyz_quat_to_mat

The order of the quaternion differs from that of qua2rpy.

#### `common.get_area_max_contour`

Picks the largest area from a list that OpenCV found.

- **Call:** `common.get_area_max_contour(contours, threshold=50)`
- **Arguments:**
  - `contours` -- list of outlines
  - `threshold` -- area in square pixels that the outline must exceed
- **Returns:** (outline, area) of the largest; the outline is None if its area is not above the threshold, but the area is that of the largest all the same; (None, 0) for an empty list
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from sdk import common`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/common.py function get_area_max_contour

#### `PID`

A PID controller: set SetPoint, call update(measured value), read output.

- **Call:** `PID(P=0.2, I=0.0, D=0.0)`
- **Arguments:**
  - `P, I, D` -- the three gains, for an error in the unit of the measured value and seconds
- **Returns:** the object
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from sdk.pid import PID`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/pid.py class PID

clear() also sets SetPoint back to 0, so set it again before the next update().

#### `fps.FPS`

Measures the picture rate: call update() once for each picture; show_fps(picture) writes the rate into it.

- **Call:** `fps.FPS()`
- **Returns:** the object; update() gives pictures per second
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from sdk import fps`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/fps.py class FPS

#### `Heart`

Offers a heartbeat service: after the first true, callback is called if no further true comes within the time.

- **Call:** `Heart(node, srv_name, timeout, callback)`
- **Arguments:**
  - `node` -- a ROS node
  - `srv_name` -- name of the service
  - `timeout` -- s
  - `callback` -- a function with one argument, which is the Heart object
- **Returns:** the object
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from app.common import Heart`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/app/app/common.py class Heart

The time is checked once a second, so callback comes 5 to 6 s after the last true if timeout is 5. It is called once. A false switches the watch off. The reply is always success true with the message start.

#### `awake.CircleMic, awake.WonderEchoPro`

Opens a voice unit: call start(), then wakeup() again and again; exit() closes it.

- **Call:** `awake.CircleMic(port, awake_word, mic_type, enable_setting) or awake.WonderEchoPro(port)`
- **Arguments:**
  - `port` -- serial device, /dev/ring_mic in the maker's settings
  - `awake_word` -- wake word in Chinese syllables with tone numbers
  - `mic_type` -- mic6_circle for the ring
  - `enable_setting` -- True writes the wake word into the unit
- **Returns:** the object; when the wake word was heard, wakeup() of WonderEchoPro gives True and that of CircleMic the direction of the voice in degrees; otherwise both give False (0 degrees looks the same as False in a plain test)
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from speech import awake`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/large_models/speech_pkg/speech/awake.py (inside the container)

#### `speech.OpenAIAPI`

Talks to a language or picture model with OpenAI's kind of interface: llm(text, prompt, model=), vllm(text, picture, prompt=, model=), llm_multi_turn(messages, model=). data_process(box, width, height) turns the corners that a Chinese picture model gives, on a scale of 0 to 999, into pixels of the picture: whole number of x * width / 999 and of y * height / 999, in both public builds of the package. All calls with their defaults are on the rebuild page speech-package.md.

- **Call:** `speech.OpenAIAPI(api_key, base_url)`
- **Arguments:**
  - `api_key` -- your own key for the service
  - `base_url` -- web address of the service
- **Returns:** the object; its functions give the answer as text; llm_origin(params) and vllm_origin(params), which take the request as a dictionary of the service's own fields, give the answer object of the openai package
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from speech import speech`
- **ROS interface for the same:** none
- **Compiled file:** speech.so
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/large_models/large_models/large_models/agent_process.py (inside the container); robot:/home/ubuntu/large_models/llm_demo.py (inside the container); robot:/home/ubuntu/large_models/openai_vllm_understand.py (inside the container); [maker-mentorpi-source](../overview/references.md#maker-mentorpi-source) section "large_models/large_models/speech_pkg/speech/jetson_orin", function data_process; [maker-microros-source](../overview/references.md#maker-microros-source) section "large_models/speech_pkg/speech/jetson_orin", function data_process

It sends what you give it to that service. Arguments as the maker's code uses them; the file itself has no source. The picture is an array as OpenCV gives it. The prompt may be left out.

#### `speech.RealTimeOpenAIASR, speech.RealTimeASR`

Listens and turns speech into text with asr(); the first uses OpenAI, the second Alibaba Cloud.

- **Call:** `speech.RealTimeOpenAIASR(log=None)`
- **Arguments:**
  - `log` -- a ROS logger, or left out
  - `rate, channel, device` -- sample rate in Hz, number of channels and sound device; the maker's demonstrations name 16000, 1 and 0
- **Returns:** the object; asr(model=, save_path=) gives the text, or False if it heard none (so in the public builds; test it with if); the first class also has update_session(model=, language=, threshold=, prefix_padding_ms=, silence_duration_ms=)
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from speech import speech`
- **ROS interface for the same:** none
- **Compiled file:** speech.so
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/large_models/large_models/large_models/vocal_detect.py (inside the container); robot:/home/ubuntu/large_models/asr_demo.py (inside the container); robot:/home/ubuntu/large_models/openai_asr_demo.py (inside the container)

Arguments as the maker's code uses them. For the first class the demonstration sets threshold 0.2, prefix_padding_ms 300 and silence_duration_ms 800; for asr() of the second it also names semantic_punctuation_enabled and max_sentence_silence (1500).

#### `speech.RealTimeOpenAITTS, speech.RealTimeTTS`

Speaks a text with tts(text, model=, voice=); the first uses OpenAI, the second Alibaba Cloud.

- **Call:** `speech.RealTimeOpenAITTS(log=None)`
- **Arguments:**
  - `log` -- a ROS logger, or left out
  - `samplerate, channels, device` -- of the second class; the maker's demonstration names 16000, 1 and 0
- **Returns:** the object; the first class also has save_audio(text, model=, voice=, speed=, instructions=, audio_format=, save_path=), which writes a file
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from speech import speech`
- **ROS interface for the same:** none
- **Compiled file:** speech.so
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/large_models/large_models/large_models/tts_node.py (inside the container); robot:/home/ubuntu/large_models/tts_demo.py (inside the container); robot:/home/ubuntu/large_models/openai_tts_demo.py (inside the container)

Arguments as the maker's code uses them. tts() of the first class also takes speed and instructions, that of the second save_path, play and block.

#### `speech.play_audio, speech.set_volume`

Plays a sound file; speech.set_volume(percent) sets the volume.

- **Call:** `speech.play_audio(file, block=True)`
- **Arguments:**
  - `file` -- path of the file, without a blank, because it is put into a shell command
  - `block` -- True waits for the end of the sound, False returns at once
- **Returns:** nothing (so in the public builds)
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from speech import speech`
- **ROS interface for the same:** none
- **Compiled file:** speech.so
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/large_models/large_models/large_models/tts_node.py (inside the container); [maker-microros-source](../overview/references.md#maker-microros-source) section "large_models/speech_pkg/speech/jetson_orin", functions play_audio and set_volume

The sound goes to the sound system's default device; only set_volume looks for a sound card by name. Without a USB sound card set_volume raises CalledProcessError (so in a public build), so catch it.

#### `common.range_rgb`

Five drawing colors by name: red, blue, green, black and white.

- **Call:** `common.range_rgb[name]`
- **Arguments:**
  - `name` -- red, blue, green, black or white
- **Returns:** (blue, green, red), 0 to 255; an unknown name raises KeyError
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from sdk import common`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/common.py range_rgb

In spite of its name the order of the numbers is that of OpenCV, blue first.

#### `common.distance`

Works out the distance between two points in a plane.

- **Call:** `common.distance(point_1, point_2)`
- **Arguments:**
  - `point_1, point_2` -- (x, y)
- **Returns:** the distance, in the unit of the points
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from sdk import common`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/common.py function distance

#### `common.box_center`

Works out the middle of a box.

- **Call:** `common.box_center(box)`
- **Arguments:**
  - `box` -- (x1, y1, x2, y2)
- **Returns:** (x, y), not rounded
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from sdk import common`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/common.py function box_center

#### `common.point_remapped`

Moves a point from a picture of one size to a picture of another size.

- **Call:** `common.point_remapped(point, now, new, data_type=float)`
- **Arguments:**
  - `point` -- (x, y)
  - `now` -- (width, height) of the picture the point is from
  - `new` -- (width, height) of the other picture
  - `data_type` -- float, or int to cut off the fraction
- **Returns:** (x, y) of the type asked for
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from sdk import common`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/common.py function point_remapped

#### `common.vector_2d_angle`

Works out the angle from one vector to another in a plane.

- **Call:** `common.vector_2d_angle(v1, v2)`
- **Arguments:**
  - `v1, v2` -- NumPy arrays of two numbers
- **Returns:** degrees, -180 to 180, positive from the x axis toward the y axis; nan if a vector has no length
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from sdk import common`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/common.py function vector_2d_angle

#### `common.bgr8_to_jpeg`

Packs a picture as JPEG.

- **Call:** `common.bgr8_to_jpeg(value, quality=75)`
- **Arguments:**
  - `value` -- a BGR picture
  - `quality` -- has no effect in the original; a rebuilt copy takes 95 as its default and uses it
- **Returns:** the JPEG file as bytes, in the quality that OpenCV uses by default
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from sdk import common`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/common.py function bgr8_to_jpeg

#### `common.warp_affine`

Turns a picture so that the line between two points becomes level.

- **Call:** `common.warp_affine(image, points, scale=1.0)`
- **Arguments:**
  - `image` -- a picture
  - `points` -- ((x1, y1), (x2, y2))
  - `scale` -- factor of size
- **Returns:** the turned picture, of the same size
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from sdk import common`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/common.py function warp_affine

It takes width and height for each other, so a picture that is not square is turned about a point beside its middle.

#### `common.mp_face_location, common.show_faces`

Turns the faces that MediaPipe found into boxes and points in pixels; common.show_faces draws them.

- **Call:** `common.mp_face_location(results, img)`
- **Arguments:**
  - `results` -- the result of MediaPipe's face detection
  - `img` -- the picture, for its size
- **Returns:** (boxes, keypoints), two lists with one entry per face; two empty lists if there is none
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from sdk import common`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/common.py functions mp_face_location and show_faces

#### `common.plot_one_box, common.colors`

Draws a box with a label into a picture; common.colors(i, bgr=False) gives one of 20 colors by a number.

- **Call:** `common.plot_one_box(x, img, color=None, label=None, line_thickness=None)`
- **Arguments:**
  - `x` -- (x1, y1, x2, y2) in pixels
  - `img` -- the picture, which is changed
  - `color` -- three numbers; must be given
  - `label` -- text above the box, or None
  - `line_thickness` -- pixels; without it from the size of the picture
- **Returns:** nothing; NameError if no color is given
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from sdk import common`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/common.py functions plot_one_box and Colors

#### `common.loginfo, common.empty_func`

loginfo was meant to print a green line but raises TypeError when called; empty_func returns its argument.

- **Call:** `common.empty_func(img=None)`
- **Arguments:**
  - `img` -- anything
- **Returns:** the argument
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from sdk import common`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/common.py functions loginfo and empty_func

#### `led.on, led.off, led.set`

Switches the light of the expansion board on; led.off() switches it off, led.set(level) puts the pin at a level.

- **Call:** `led.on()`
- **Arguments:**
  - `level` -- 0 lights it, 1 darkens it
- **Returns:** nothing
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from sdk import led`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/led.py

#### `button.get_button_status`

Reads one of the two buttons of the expansion board.

- **Call:** `button.get_button_status(key)`
- **Arguments:**
  - `key` -- key1 or key2
- **Returns:** 0 while pressed, 1 otherwise; None for another name
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from sdk import button`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/button.py

#### `ColorPicker`

Averages the color at one place over several pictures: make the object, then call it with each picture until it gives a result.

- **Call:** `ColorPicker(point, repeat)`
- **Arguments:**
  - `point` -- an object with x and y from 0 to 1, as parts of the width and height, such as a geometry_msgs/msg/Point
  - `repeat` -- number of pictures before the first result
- **Returns:** the object; object(image, result_image) gives (None or ((l, a, b), (r, g, b)), result_image)
- **Moves the robot:** no
- **Needs ROS:** yes
- **Import:** `from app.common import ColorPicker`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/app/app/common.py class ColorPicker

#### `voice_play.play`

Sets the volume and plays a spoken answer; voice_play.get_path(f, language) gives only its path.

- **Call:** `voice_play.play(voice, volume=80, language='Chinese')`
- **Arguments:**
  - `voice` -- the file name without .wav
  - `volume` -- percent
  - `language` -- Chinese; any other word takes the English files
- **Returns:** nothing; an error is printed and not raised
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from xf_mic_asr_offline import voice_play`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/xf_mic_asr_offline/xf_mic_asr_offline/voice_play.py (inside the container)

#### `position_reorder`

Gives the objects of a new picture the names they had in the last one.

- **Call:** `position_reorder(current_points, last_points, distance=10)`
- **Arguments:**
  - `current_points` -- list of [name, (x, y), ...]; the name ends in one digit
  - `last_points` -- the same from the last picture
  - `distance` -- pixels; an object that moved less keeps its name
- **Returns:** the list with new names; an empty list if no object kept its place
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from example.rgbd_example.include.position_change_detect import position_reorder`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/example/example/rgbd_example/include/position_change_detect.py function position_reorder

#### `ObjectTracker`

Follows a marked object and works out two walking speeds.

- **Call:** `ObjectTracker(use_mouse=False, automatic=False, log=None)`
- **Arguments:**
  - `use_mouse` -- True lets the user draw the box in a window
  - `automatic` -- True if the box comes from set_track_target
  - `log` -- a ROS logger; must be given
- **Returns:** the object; track(image) gives (speed ahead in m/s, turning rate in rad/s, picture); get_target(image) gives (picture, box or None), the box as (x, y, width, height) in whole pixels
- **Moves the robot:** no
- **Needs ROS:** no
- **Import:** `from large_models_examples.track_anything import ObjectTracker`
- **ROS interface for the same:** none
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples/track_anything.py (inside the container)
<!-- END GENERATED -->

**Next:** [control board serial protocol](control-board-serial-protocol.md) for the bytes that `Board` sends, or [walking](walking.md) for the
commands that `ControllerClient` sends, field by field.

## Open questions

What is still open about these calls is listed on [Python libraries](python-libraries.md#open-questions).

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>97 places cited</summary>

  - src/driver/controller/controller/controller_client.py class ControllerClient
  - src/driver/controller/controller/controller_client.py function traveling
  - src/driver/controller/controller/controller_client.py function cmd_vel
  - src/driver/controller/controller/controller_client.py function set_build_in_pose
  - src/driver/controller/controller/controller_client.py function run_actionset
  - src/driver/controller/controller/move_controller.py function run_actionset_callback
  - src/driver/controller/controller/controller_client.py function pose_transform_euler
  - src/driver/controller/controller/controller_client.py function set_pose_euler
  - src/driver/controller/controller/controller_client.py function set_leg_absolute
  - src/driver/controller/controller/step_controller.py class StepController
  - src/driver/controller/controller/step_controller.py function set_build_in_pose
  - src/driver/controller/controller/step_controller.py function set_step_mode
  - src/driver/controller/controller/step_controller.py function stop_running
  - src/driver/controller/controller/step_controller.py function transform_pose_euler
  - src/driver/controller/controller/step_controller.py function transform_absolutely
  - src/driver/controller/controller/step_controller.py function set_pose_base
  - src/driver/controller/controller/step_controller.py function set_leg_position
  - src/driver/kinematics/kinematics/x_joint_control.py function set_multi_joints
  - src/driver/kinematics/kinematics/kinematics.so the help texts in the file
  - src/driver/kinematics/kinematics/kinematics_calculate.py
  - src/driver/controller/controller/move.py function MovingGenerator
  - src/driver/controller/controller/move.py function CmdVelGenerator
  - src/driver/kinematics/kinematics/kinematics.so function at 0xB270
  - src/driver/kinematics/kinematics/kinematics.so function at 0xB734 and tables at 0x48ED0
  - src/driver/kinematics/kinematics/kinematics_calculate.py function transform_euler
  - src/driver/kinematics/kinematics/kinematics_calculate.py function transform_quat
  - src/driver/servo_controller/servo_controller/action_group_controller.py class ActionGroupController
  - src/driver/servo_controller/servo_controller/action_group_controller.py function run_action
  - src/driver/servo_controller/servo_controller/action_group_controller.py function start_action_thread
  - src/driver/servo_controller/servo_controller/action_group_controller.py function stop_action_group
  - src/driver/arm_kinematics/arm_kinematics/kinematics_demo.py
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py
  - src/driver/arm_kinematics/arm_kinematics/forward_kinematics.so, function get_fk
  - src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, function get_ik
  - src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, function get_position_ik
  - src/driver/arm_kinematics/arm_kinematics/transform.py function pulse2angle
  - src/driver/arm_kinematics/arm_kinematics/transform.py function angle2pulse
  - src/driver/arm_kinematics/arm_kinematics/transform.py function qua2rpy
  - src/driver/arm_kinematics/arm_kinematics/kinematics_control.py function set_pose_target
  - src/driver/arm_kinematics/arm_kinematics/kinematics_control.py function set_joint_value_target
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py class Board
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function enable_reception
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function get_battery
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function get_button
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function get_imu
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function get_gamepad
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function get_sbus
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function set_led
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function set_buzzer
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function set_oled_text
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function set_motor_speed
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function pwm_servo_set_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function pwm_servo_set_offset
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py functions pwm_servo_read_position and pwm_servo_read_and_unpack
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py functions pwm_servo_read_offset and pwm_servo_read_and_unpack
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_set_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_stop
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_enable_torque
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_set_id
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_set_offset
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_save_offset
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_set_angle_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_set_vin_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_set_temp_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_id
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_offset
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_vin
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_temp
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_temp_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_angle_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_vin_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_torque_state
  - src/driver/servo_controller/servo_controller/bus_servo_control.py
  - src/driver/servo_controller/servo_controller/controller_manager.py
  - src/driver/sdk/sdk/common.py function get_yaml_data
  - src/driver/sdk/sdk/common.py function val_map
  - src/driver/sdk/sdk/common.py function qua2rpy
  - src/driver/sdk/sdk/common.py function xyz_quat_to_mat
  - src/driver/sdk/sdk/common.py function get_area_max_contour
  - src/driver/sdk/sdk/pid.py class PID
  - src/driver/sdk/sdk/fps.py class FPS
  - src/app/app/common.py class Heart
  - src/driver/sdk/sdk/common.py range_rgb
  - src/driver/sdk/sdk/common.py function distance
  - src/driver/sdk/sdk/common.py function box_center
  - src/driver/sdk/sdk/common.py function point_remapped
  - src/driver/sdk/sdk/common.py function vector_2d_angle
  - src/driver/sdk/sdk/common.py function bgr8_to_jpeg
  - src/driver/sdk/sdk/common.py function warp_affine
  - src/driver/sdk/sdk/common.py functions mp_face_location and show_faces
  - src/driver/sdk/sdk/common.py functions plot_one_box and Colors
  - src/driver/sdk/sdk/common.py functions loginfo and empty_func
  - src/driver/sdk/sdk/led.py
  - src/driver/sdk/sdk/button.py
  - src/app/app/common.py class ColorPicker
  - src/example/example/rgbd_example/include/position_change_detect.py function position_reorder

  </details>

- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))
  - address 0x0801149E, the loads of the three times
  - address 0x080114B0
  - address 0x080118F2
- [MentorPi code](https://github.com/Hiwonder/MentorPi-ROS/tree/MentorPi-M1) ([details](../overview/references.md#maker-mentorpi-source)): section "large_models/large_models/speech_pkg/speech/jetson_orin", function data_process
- [rosidl_python](https://github.com/ros2/rosidl_python/tree/0.14.4) ([details](../overview/references.md#ros2-rosidl-python-source)): rosidl_generator_py/resource/_msg.py.em, the fixed list of fields of a message class
- [MicroROS code](https://github.com/Hiwonder/MicroROS/tree/main/large_models/speech_pkg) ([details](../overview/references.md#maker-microros-source))
  - section "large_models/speech_pkg/speech/jetson_orin", function data_process
  - section "large_models/speech_pkg/speech/jetson_orin", functions play_audio and set_volume

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
