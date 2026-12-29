<!--
title: ROS 2 services and actions
description: "Every service and action a program can call on the robot -- its effect, whether it moves the robot, what must be running first, what the reply means and what happens on failure."
part: api
status: draft
order: 17
group: ROS 2 reference
-->
# ROS 2 services and actions

Services and actions let your program ask one of the robot's programs for something and get an answer. A *service* answers once. An *action* is
a longer job that ends with a result. You use them to take a stance, calculate arm positions, run a mode of the phone app, move joints
through a list of points, or walk to a place on a map. Ordinary walking and single servo moves are messages on
[topics](ros2-topics.md) instead, which nobody answers. Remember one consequence: an answer that says success does not mean that the work is
finished, or that it worked. And a wrong request can end the program that you asked.

To see the services and actions of your own robot, run `ros2 service list -t` and `ros2 action list -t` in a
[shell in the container](ros2-basics.md#get-a-shell), the Docker container in which ROS 2 runs. Both only read.

This page rests on the lists that the examined robot printed, and on the programs' code or public documents. No service on it was called on the
robot, and no action was tried, so effects, replies and failures are what the code says. Read first: [ROS 2 basics](ros2-basics.md).

<!-- BEGIN GENERATED hazards id=servo-state-request-ends-driver form=short -->
- HAZARD: Asking through ROS for a servo's voltage or torque state ends the program that drives all 24 servos. ([full text](servo-control.md#ask-a-servo-where-it-really-is))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=app-mode-keeps-walking form=short -->
- HAZARD: A running app mode (line following and others) keeps the robot walking if the program or phone that started it disappears. ([full text](maker-applications.md#start-and-leave-a-mode))
<!-- END GENERATED -->

## How a call is answered

The drawing follows one call, a request for a stance. See when the reply leaves: before the legs have moved, or not at all.

```mermaid
sequenceDiagram
  participant you as Your program
  participant walk as Walking program<br/>/controller
  participant servo as Servo program<br/>/controller_manager
  participant board as Board driver<br/>/ros_robot_controller
  you->>walk: request: DEFAULT_POSE, 2.0 s
  alt the name is known
    walk-->>you: reply: result 0
    walk->>servo: leg positions
    servo->>board: limited positions
    Note over walk,board: the legs still move after the reply
  else the name is not known
    Note over walk: an error that nothing<br/>catches ends the program
    Note over you: no reply comes
  end
```

Your program wants the robot in its standard stance, which is called `DEFAULT_POSE`. It sends a request to the service `/controller/set_pose_1`. The
request has a *type*, `kinematics_msgs/srv/SetPose1`, which fixes its fields: here the name of a stance and the seconds the move may take. Each service
is answered by one *node*, a running program with a name in ROS 2. Here it is the walking program (`/controller`). As nearly always, the service name
begins with the name of its node.

The walking program looks up the stance, ends any walk under way, and answers `result` 0 at once, before the stance has been taken. The positions of the
legs go to the servo program (`/controller_manager`), which limits them and hands them to the board driver (`/ros_robot_controller`). The driver passes
them to the control board, which commands the servos.

If the walking program does not know the name, an error ends it, and you get no reply. Nothing starts it again by itself. Until
[the robot's programs are started again](../software/operations.md#start-the-robots-programs-again), no walking command is heard.

An action begins in the same way, with a goal in place of the request. But its result comes when the job is over, and in between it can report
progress and be canceled. The maker's own three actions do neither.

This has three consequences:

- **The node must be running.** 81 of the 139 services listed here exist after a normal start; the other 58 only while a program that you started runs.
- **The reply is not the end of the motion.** Nothing in this reply tells you when the robot stands.
- **A wrong request can do harm.** Several of the maker's programs do not check what they get, and a bad value ends the program for everybody.

How this is known: Hiwonder's code, not tried; that the maker's actions refuse to be canceled is inferred. That the 81 services exist is measured
(`ros-services.txt` of 2026-12-29).

## Which call to use

Most tasks need only a few of these calls. Find what you want on the left; ordinary walking is missing because it goes through the topic
[`/controller/traveling`](walking.md#walk-a-few-steps).

| You want to | Call | Does it move the robot? |
|---|---|---|
| Take a stance by its name | service [`/controller/set_pose_1`](walking.md#take-a-built-in-stance) | yes |
| Find the servo positions that bring the gripper to a place | service [`/arm_kinematics/set_pose_target`](manipulator.md#from-a-gripper-position-to-joint-values) | no; you send the result on the topic `/servo_controller` |
| Run a mode of the phone app, such as line following | its services [`enter`, `heartbeat`, `set_running` and `exit`](maker-applications.md#start-and-leave-a-mode) | yes, `enter` too |
| Move a group of joints through timed points | an [action](#actions) `follow_joint_trajectory` | yes |
| Walk to a place on a stored map | action [`/navigate_to_pose`](../rebuild/mapping-and-navigation-setup.md#giving-a-goal-from-a-program) | yes |

How this is known: Hiwonder's code, not tried.

## Calling a service: needs, reply and failure

Once you have found the call, try it from a [shell in the container](ros2-basics.md#get-a-shell). A good first one is the arm calculation, because it
moves nothing. The robot's programs must be running, as they are after a normal start. This request asks for a place 15 cm ahead and 18 cm high (not tried on the robot):

```sh
ros2 service call /arm_kinematics/set_pose_target arm_kinematics_msgs/srv/SetRobotPose "{position: [0.15, 0.0, 0.18], pitch: 0.0, pitch_range: [-90.0, 90.0], resolution: 1.0}"
```

You should see a reply with five servo positions in `pulse`; [the page on the arm](manipulator.md#from-a-gripper-position-to-joint-values) gives the
numbers to expect. There is nothing to undo.

**Judge a call by its data or by what the robot does, not by `success`,** because the maker's services mislead in four ways:

- **Success whatever happens.** Most answer success to every request. `/arm_kinematics/set_pose_target` does so even when there is no solution; then `pulse` is empty.
- **Failure although it worked.** `/lidar_app/set_param` replies with failure even when it accepts the values; then its text is empty.
- **No reply, and the node is gone.** An error that the service's program does not catch ends the node. An unknown name on
  `/controller/set_pose_1`, too few numbers for the arm calculation, or any number of values but three on `/lidar_app/set_param` does this.
- **No reply, and the node hangs.** `/ros_robot_controller/bus_servo/get_state` waits without end if the control board does not answer, and the
  board driver then passes on no servo commands either.

So check your values before you send them, and do not let your program wait forever for a reply. What each service needs, replies and does on failure
is in the [reference](#reference).

A wrong setting does not stay for good: none made through these services is known to outlast power-off. For two services of the
six-microphone array, one of the two [voice units](../hardware/sound.md) that the maker sells, this is still open: `/awake_node/set_mic_type` and
`/awake_node/set_wakeup_word`.

How this is known: Hiwonder's code, not tried.

## Services by job

The tables below give the name and type that such a call needs. The groups follow the jobs of the robot. Walking, servos, arm, app modes, position
filter and bridge for web clients come first, because their services exist after a normal start (one mode excepted). The examples and the voice programs come
last, because you must start them yourself.

The tables hold the maker's own services and the public ones that matter on this robot. Two groups are left out. The six services that
[every node has](#services-that-every-node-has) are described once, further down. Those of the spoken language model programs are on
[speech and answers](../rebuild/large-model-programs.md#interfaces) and
[places and carrying](../rebuild/large-model-programs-places-and-carrying.md#walking-to-a-place-navigation_controller).

One name comes back in nearly every group. 29 of the 139 services are called `init_finish`, have the type `std_srvs/srv/Trigger` and do nothing. That
such a service exists tells that its node has finished starting. An exception is `/ar/init_finish`, which exists before its program has loaded its model. The
maker's programs wait for such a service and do not call it, and yours can do the same.

### Walking and stance

One service moves the legs: it takes a stance. The page [walking](walking.md) explains it, and tells how to walk, which needs a topic.

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect,moves_robot where=page:api/walking.md sort=name -->
| Service | Type | Effect | Moves the robot |
|---|---|---|---|
| /controller/set_pose_1 | kinematics_msgs/srv/SetPose1 | Takes a built-in stance, by its name, in a given time; a walk under way ends. | yes |
| /init_pose/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting and has sent the start pose. | no |

- **/controller/set_pose_1:** The names that work are those with a matching entry for the body height: DEFAULT_POSE, DEFAULT_POSE_M, NARROW_POSE, SLAM_POSE, HOLE_POSE, SHRINK_POSE and SIDE_SHIFT_POSE. RELAX_POSE has none and fails.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

### Servos and control board

Below the walking program sit the servo program and the board driver, which every motion passes. Their services move nothing, yet two of them can end
the board driver, and with it all control of the servos: `bus_servo/get_state` with some requests, `pwm_servo/get_state` with every one. Read
[servo control](servo-control.md#ask-a-servo-where-it-really-is) before you ask for a servo's state.

If the driver has ended, [start the robot's programs again](../software/operations.md#start-the-robots-programs-again), or switch the robot off and
on. Before either one, rest the body and the arm on a support, not in your hands, because the legs and the arm move to the start pose within one
second. Switching off has a danger of its own:

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](servo-control.md#holding-force))
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect where=page:api/servo-control.md sort=name -->
| Service | Type | Effect |
|---|---|---|
| /controller_manager/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. |
| /ros_robot_controller/bus_servo/get_state | ros_robot_controller_msgs/srv/GetBusServoState | Asks one or more servos for the values they hold, one after the other; changes nothing if it succeeds. |
| /ros_robot_controller/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. |
| /ros_robot_controller/pwm_servo/get_state | ros_robot_controller_msgs/srv/GetPWMServoState | Meant to read servos of another kind; by the code every call raises an error. |

- **/controller_manager/init_finish, /ros_robot_controller/init_finish:** The maker's programs wait until the service exists and do not call it.
- **/ros_robot_controller/bus_servo/get_state:** The node runs one thing at a time, so while it is blocked it passes on no servo commands either. A single silent servo does not block it: by the maker's firmware file the board then answers with a failure, and the list stays empty.
- **/ros_robot_controller/pwm_servo/get_state:** Never call it.
<!-- END GENERATED -->

### Arm

The arm services calculate only, and none moves the robot. A position that was found still has to be sent to the servos, as the page
[manipulator](manipulator.md) explains.

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect where=page:api/manipulator.md sort=name notes=no -->
| Service | Type | Effect |
|---|---|---|
| /arm_kinematics/get_current_pose | arm_kinematics_msgs/srv/GetRobotPose | Calculates where the gripper is from the last commanded arm positions, not from a reading of the servos. |
| /arm_kinematics/get_joint_range | arm_kinematics_msgs/srv/GetJointRange | Reads the smallest and largest angle of each arm joint that the calculation allows. |
| /arm_kinematics/get_link | arm_kinematics_msgs/srv/GetLink | Reads the lengths of the arm's parts that the calculation uses. |
| /arm_kinematics/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. |
| /arm_kinematics/set_joint_range | arm_kinematics_msgs/srv/SetJointRange | Changes the smallest and largest angle of each arm joint that the calculation allows. It moves nothing, and it does not limit commands on /servo_controller. |
| /arm_kinematics/set_joint_value_target | arm_kinematics_msgs/srv/SetJointValue | Calculates where the gripper would be for given positions of the five arm servos. It moves nothing. |
| /arm_kinematics/set_link | arm_kinematics_msgs/srv/SetLink | Changes the lengths of the arm's parts that the calculation uses. It moves nothing, but later results change. |
| /arm_kinematics/set_pose_target | arm_kinematics_msgs/srv/SetRobotPose | Calculates the servo positions that bring the gripper to a point at a given pitch. In spite of its name it moves nothing: send the result on /servo_controller. |
<!-- END GENERATED -->

`/arm_kinematics/set_link` and `/arm_kinematics/set_joint_range` change the calculation until the robot's programs are started again. So read the
old values first.

### Modes of the phone app

A mode is an ability that waits since power-on, such as following a line, and uses the legs and the arm by itself. Five modes share one pattern:
`enter` begins the mode, `set_running` lets it act, `heartbeat` tells it that its client is still there, and `exit` leaves it. They are `/lidar_app`,
`/line_following`, `/hand_gesture`, `/intelligent_kick` and `/self_balancing`. A sixth program with this pattern, `/object_tracking`, must be started
by hand. `/hand_trajectory`, the helper that recognizes hand signs for `/hand_gesture`, has `start` and `stop` in place of `set_running`, and no
heartbeat.

Expect motion from most calls: 33 of the 48 services in this group can move the robot, the `enter` of every mode among them. `/line_following`,
`/intelligent_kick` and `/object_tracking` also have services that choose the color to look for.

**Send the heartbeat with `true` from the start, at least every 2 seconds.** A mode that has had one leaves itself 5 seconds after the last. A mode that
never had one goes on without your program. [Maker applications](maker-applications.md#start-and-leave-a-mode) shows all these calls in order.

<details>
<summary>Every service of the app modes, with notes (48 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect,moves_robot where=page:api/maker-applications.md sort=name -->
| Service | Type | Effect | Moves the robot |
|---|---|---|---|
| /hand_gesture/enter | std_srvs/srv/Trigger | Puts the arm in a pose, takes the standard stance and enters /hand_trajectory. | yes |
| /hand_gesture/exit | std_srvs/srv/Trigger | Takes the standard stance and leaves /hand_trajectory. | yes |
| /hand_gesture/heartbeat | std_srvs/srv/SetBool | With true, starts or renews a time limit of 5 seconds, after which the mode leaves itself as with exit; with false, switches the limit off. | yes |
| /hand_gesture/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | no |
| /hand_gesture/set_running | std_srvs/srv/SetBool | With true, starts recognition, so that hand signs and hand movements make the robot act; with false, stops it. Both take the standard stance. | yes |
| /hand_trajectory/enter | std_srvs/srv/Trigger | Starts listening to the camera and publishing the marked picture. | yes |
| /hand_trajectory/exit | std_srvs/srv/Trigger | Stops recognition and stops listening to the camera. | no |
| /hand_trajectory/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | no |
| /hand_trajectory/start | std_srvs/srv/Trigger | Starts recognizing hand signs and hand movements in the camera pictures. | yes |
| /hand_trajectory/stop | std_srvs/srv/Trigger | Stops recognizing hand signs and movements; pictures are still published. | no |
| /intelligent_kick/enter | std_srvs/srv/Trigger | Takes the standard stance, then puts the arm in a pose; the chosen color is forgotten. | yes |
| /intelligent_kick/exit | std_srvs/srv/Trigger | Stops the mode, sends a velocity of zero and takes the standard stance. | yes |
| /intelligent_kick/get_target_color | std_srvs/srv/Trigger | Reads the chosen color; changes nothing. | no |
| /intelligent_kick/heartbeat | std_srvs/srv/SetBool | With true, starts or renews a time limit of 5 seconds, after which the mode leaves itself as with exit; with false, switches the limit off. | yes |
| /intelligent_kick/set_color | interfaces/srv/SetString | Chooses the color of the ball by its name. | yes |
| /intelligent_kick/set_running | std_srvs/srv/SetBool | With true, looks for the ball by moving the arm, walks to it and kicks it; with false, stops and takes the standard stance. | yes |
| /intelligent_kick/set_target_color | interfaces/srv/SetPoint | Takes the color of the ball from a point of the camera picture. | yes |
| /intelligent_kick/set_threshold | interfaces/srv/SetFloat64 | Sets how far a pixel may differ from the color taken from the picture and still count. | no |
| /joystick_control/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | no |
| /lidar_app/enter | std_srvs/srv/Trigger | Puts the arm in a pose, takes the standard stance, resets the settings and starts listening to the lidar. | yes |
| /lidar_app/exit | std_srvs/srv/Trigger | Stops the mode, resets the settings and takes the standard stance; the program goes on listening to the lidar. | yes |
| /lidar_app/heartbeat | std_srvs/srv/SetBool | With true, starts or renews a time limit of 5 seconds, after which the mode leaves itself as with exit; with false, switches the limit off. | yes |
| /lidar_app/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | no |
| /lidar_app/set_param | interfaces/srv/SetFloat64List | Sets the distance threshold, the scan angle and the speed of the lidar modes. | yes |
| /lidar_app/set_running | interfaces/srv/SetInt64 | Chooses what the mode does: 0 nothing, 1 avoid obstacles while walking, 2 follow the nearest thing, 3 turn toward the nearest thing. Every call also takes the standard stance. | yes |
| /line_following/enter | std_srvs/srv/Trigger | Puts the arm in a pose and starts listening to the camera and the lidar; the chosen color is forgotten. | yes |
| /line_following/exit | std_srvs/srv/Trigger | Stops the mode, stops listening and takes the standard stance. | yes |
| /line_following/get_target_color | std_srvs/srv/Trigger | Reads the chosen color; changes nothing. | no |
| /line_following/heartbeat | std_srvs/srv/SetBool | With true, starts or renews a time limit of 5 seconds, after which the mode leaves itself as with exit; with false, switches the limit off. | yes |
| /line_following/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | no |
| /line_following/set_color | interfaces/srv/SetString | Chooses the color of the line by its name. | yes |
| /line_following/set_running | std_srvs/srv/SetBool | With true, walks along the line of the chosen color; with false, stops and takes the standard stance. | yes |
| /line_following/set_target_color | interfaces/srv/SetPoint | Takes the color of the line from a point of the camera picture. | yes |
| /line_following/set_threshold | interfaces/srv/SetFloat64 | Sets how far a pixel may differ from the color taken from the picture and still count. | no |
| /object_tracking/enter | std_srvs/srv/Trigger | Puts the arm in a pose, starts listening to the camera, takes the standard stance in 2 seconds and sets velocity walking to the ripple gait with 10 mm step height; the chosen color is forgotten. | yes |
| /object_tracking/exit | std_srvs/srv/Trigger | Stops the mode, stops listening and takes the standard stance. | yes |
| /object_tracking/get_target_color | std_srvs/srv/Trigger | Reads the chosen color; changes nothing. | no |
| /object_tracking/heartbeat | std_srvs/srv/SetBool | With true, starts or renews a time limit of 5 seconds, after which the mode leaves itself as with exit; with false, switches the limit off. | yes |
| /object_tracking/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | no |
| /object_tracking/set_color | interfaces/srv/SetString | Chooses the color of the object by its name: red, green, blue, black or white. | yes |
| /object_tracking/set_running | std_srvs/srv/SetBool | With true, walks after the object of the chosen color; with false, stops and takes the standard stance. | yes |
| /object_tracking/set_target_color | interfaces/srv/SetPoint | Takes the color of the object from a point of the camera picture, x and y from 0 to 1 from the upper left. | yes |
| /object_tracking/set_threshold | interfaces/srv/SetFloat64 | Sets how far a pixel may differ from the color taken from the picture and still count. | no |
| /self_balancing/enter | std_srvs/srv/Trigger | Takes the standard stance and puts the arm in a pose. | yes |
| /self_balancing/exit | std_srvs/srv/Trigger | Stops the mode and takes the standard stance. | yes |
| /self_balancing/heartbeat | std_srvs/srv/SetBool | With true, starts or renews a time limit of 5 seconds, after which the mode leaves itself as with exit; with false, switches the limit off. | yes |
| /self_balancing/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | no |
| /self_balancing/set_running | std_srvs/srv/SetBool | With true, keeps tilting the body against the tilt that the motion sensor measures; with false, stops where the body is. | yes |

- **/hand_gesture/heartbeat, /intelligent_kick/heartbeat, /lidar_app/heartbeat, /line_following/heartbeat, /object_tracking/heartbeat, /self_balancing/heartbeat:** The limit is off until the first true: a mode that is entered and never sent a heartbeat goes on without its client. Letting the limit run out makes the robot take the standard stance.
- **/hand_gesture/set_running:** By the code a second hand movement recognized while the robot still walks for the first one ends the timer but not the walk: the robot walks on until false is sent or the mode is left.
- **/hand_trajectory/enter:** It moves nothing by itself. If recognition was started and the mode hand_gesture has been entered since the start of the programs, even if it was left again, hand signs then make the robot act.
- **/hand_trajectory/start:** It moves nothing by itself. If the mode hand_gesture has been entered since the start of the programs, even if it was left again, recognized signs make the robot act; hand movements do so only while that mode is entered and set running.
- **/intelligent_kick/enter:** The maker's manual (chapter 8) has users do this by hand: end the robot's programs, start the mode's own launch file with debug:=true, call this service, then call /intelligent_kick/set_running with true. After a normal start the mode's program runs already.
- **/intelligent_kick/get_target_color:** Entering or leaving the mode forgets the color but not this answer. After a color was chosen by name the order is blue, green, red: red gives 0,50,255.
- **/intelligent_kick/set_color, /intelligent_kick/set_target_color, /line_following/set_color, /object_tracking/set_color:** If the mode is running, the robot can start to walk with it.
- **/intelligent_kick/set_threshold:** A pixel counts if L lies within 100 times and a and b within 50 times the threshold of the chosen color, on OpenCV's scale of 0 to 255. It has no effect on a color chosen by name.
- **/lidar_app/set_param:** It changes a walk under way. A scan angle of 0 is accepted, but then no mode sends anything, so a walk under way goes on.
- **/line_following/enter:** It sends no stance: a walk under way goes on. If a color was last chosen by name, the robot is told to take the standard stance for every picture until a color is chosen again. The maker's manual (chapter 6) has users do this by hand: end the robot's programs, start the mode's own launch file with debug:=true, call this service, then call /line_following/set_running with true. After a normal start the mode's program runs already.
- **/line_following/set_running:** When the line is lost, or the lidar sees something nearer than 0.4 m, the program sends no stop; it only stops sending new velocities, so the robot walks on at the last one.
- **/line_following/set_target_color:** If the mode is running, the robot can start to walk with it. During a walk this call, also with -1, sends no stop: the robot walks on at its last velocity until a line of the new color is found.
- **/object_tracking/enter:** Gait and step height stay for all later velocity commands, also after /object_tracking/exit. Set them back on /step_controller/cmd_param (gait 2, height 20, period 1.0). If a color was last chosen by name, no command follows until one is chosen again.
- **/object_tracking/set_running:** When the object is lost or reached, the program sends a velocity of zero, with which the robot by the code steps in place.
- **/object_tracking/set_target_color:** If the mode is running, the robot can start to walk with it. Ten pictures are averaged.
- **/self_balancing/set_running:** Each tilt is commanded in 0.02 s, starting from the standard stance. Without /self_balancing/enter, or before its stance has been reached, the legs jump there.
<!-- END GENERATED -->

</details>

### Position filter

The position filter (`/ekf_filter_node`) estimates from sensor readings where the robot is. Its three services change only this estimate, and none
moves the robot, not even `/set_pose`. Their names do not begin with the name of their node. What the estimate is worth is on
[sensor interfaces](sensor-interfaces.md#position-filter): after a normal start its position stays 0, however far the robot walks.

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect where=page:api/sensor-interfaces.md sort=name -->
| Service | Type | Effect |
|---|---|---|
| /enable | std_srvs/srv/Empty | Switches the position filter on if it was set to start switched off; after a normal start it changes nothing. |
| /set_pose | robot_localization/srv/SetPose | Sets the position filter to a given position and heading. |
| /toggle | robot_localization/srv/ToggleFilterProcessing | Switches the use of new sensor readings by the position filter on or off, while it goes on publishing. |
<!-- END GENERATED -->

### Bridge for web clients

A program that does not have ROS 2 can still ask what exists on the robot. The 25 services under `/rosapi` list and describe topics, services,
nodes, types and parameters, and belong to the [bridge for web clients](network-services.md#ask-what-exists). Two of them, `/rosapi/set_param` and
`/rosapi/delete_param`, change a parameter; the rest only read. None is known to move the robot.

<details>
<summary>Every service of the bridge for web clients (25 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect where=page:api/network-services.md sort=name -->
| Service | Type | Effect |
|---|---|---|
| /rosapi/action_servers | rosapi_msgs/srv/GetActionServers | Lists the action servers. |
| /rosapi/delete_param | rosapi_msgs/srv/DeleteParam | Deletes a parameter of a node. |
| /rosapi/get_param | rosapi_msgs/srv/GetParam | Reads a parameter of a node, named node:parameter. |
| /rosapi/get_param_names | rosapi_msgs/srv/GetParamNames | Lists the parameters of all nodes. |
| /rosapi/get_ros_version | rosapi_msgs/srv/GetROSVersion | Tells the ROS version, 2, and the name of the release. |
| /rosapi/get_time | rosapi_msgs/srv/GetTime | Tells the present ROS time. |
| /rosapi/has_param | rosapi_msgs/srv/HasParam | Tells whether a node has a given parameter. |
| /rosapi/interfaces | rosapi_msgs/srv/Interfaces | Lists all message, service and action types that are installed. |
| /rosapi/message_details | rosapi_msgs/srv/MessageDetails | Lists the fields of a given message type. |
| /rosapi/node_details | rosapi_msgs/srv/NodeDetails | Lists what a given node publishes, listens to and serves. |
| /rosapi/nodes | rosapi_msgs/srv/Nodes | Lists all nodes. |
| /rosapi/publishers | rosapi_msgs/srv/Publishers | Lists the nodes that publish on a given topic. |
| /rosapi/service_node | rosapi_msgs/srv/ServiceNode | Tells the node that offers a given service. |
| /rosapi/service_providers | rosapi_msgs/srv/ServiceProviders | Lists the nodes that offer services of a given type. |
| /rosapi/service_request_details | rosapi_msgs/srv/ServiceRequestDetails | Lists the request fields of a given service type. |
| /rosapi/service_response_details | rosapi_msgs/srv/ServiceResponseDetails | Lists the reply fields of a given service type. |
| /rosapi/service_type | rosapi_msgs/srv/ServiceType | Tells the type of a given service; empty if there is no such service. |
| /rosapi/services | rosapi_msgs/srv/Services | Lists all services. |
| /rosapi/services_for_type | rosapi_msgs/srv/ServicesForType | Lists the services of a given type. |
| /rosapi/set_param | rosapi_msgs/srv/SetParam | Sets a parameter of a node, named node:parameter. |
| /rosapi/subscribers | rosapi_msgs/srv/Subscribers | Lists the nodes that listen on a given topic. |
| /rosapi/topic_type | rosapi_msgs/srv/TopicType | Tells the type of a given topic; empty if there is no such topic. |
| /rosapi/topics | rosapi_msgs/srv/Topics | Lists all topics with their types. |
| /rosapi/topics_and_raw_types | rosapi_msgs/srv/TopicsAndRawTypes | Lists all topics with their types and the full text of each type. |
| /rosapi/topics_for_type | rosapi_msgs/srv/TopicsForType | Lists the topics of a given type. |

- **/rosapi/delete_param, /rosapi/set_param:** Which of the settings of the robot's programs take effect while they run is not recorded here.
<!-- END GENERATED -->

</details>

### Examples with camera and arm

From here on the services exist only while a program that you started runs. The maker's examples offer 42. Fifteen of them are `init_finish`; most of
the others start and stop an example or choose a color or shape. Ten of the 42 can move the robot.

**Do not count on `stop`,** because on these examples it does not simply end the motion:

- On `/color_detect` and `/color_track` it ends the program with an error.
- On `/face_tracking` it does not work.
- On the two sorting examples, `/object_classification` and `/garbage_classification`, a movement under way goes on to its end.
- On `/track_and_grab` it moves the arm to its looking pose in 1 s, and a grip under way goes on and fights with that.

What each program does is on the pages for the [depth camera](../rebuild/example-programs-depth-and-detection.md),
[object detection](../rebuild/example-programs-object-detection.md), [hands, faces and bodies](../rebuild/example-programs-hands-and-bodies.md) and
[camera pictures](../rebuild/example-programs-camera-pictures.md).

<details>
<summary>Services of the depth camera examples (11 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect,moves_robot where=page:rebuild/example-programs-depth-and-detection.md sort=name -->
| Service | Type | Effect | Moves the robot |
|---|---|---|---|
| /cross_bridge/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | no |
| /object_classification/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | no |
| /object_classification/set_color | interfaces/srv/SetStringList | Sorts by color from now on and forgets the shapes; of the names only red and blue can ever match. Also switches the sorting on. | yes |
| /object_classification/set_shape | interfaces/srv/SetStringList | Sorts by shape from now on and forgets the colors; the list may hold sphere, cuboid and cylinder. Also switches the sorting on. | yes |
| /object_classification/start | std_srvs/srv/Trigger | Switches the sorting on; without a shape or color set before, also after stop, it only logs errors. | yes |
| /object_classification/stop | std_srvs/srv/Trigger | Switches the sorting off and forgets shapes, colors and target. A movement under way goes on to its end. | no |
| /prevent_falling/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | no |
| /track_and_grab/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | no |
| /track_and_grab/set_color | interfaces/srv/SetString | Follows and grips objects of this color, a name from lab_config.yaml, from now on. Also switches the following on. | yes |
| /track_and_grab/start | std_srvs/srv/Trigger | Switches the following on; needs a color. | yes |
| /track_and_grab/stop | std_srvs/srv/Trigger | Switches the following off and sends the arm to the looking pose in 1 s. A grip under way goes on and fights with it; after it the arm stays still. | yes |

- **/object_classification/set_color:** Only the sorting example has it. On the examined robot red and blue are most likely exchanged; see the known problems.
- **/object_classification/set_shape:** The volume example has this service too; there the list changes nothing.
<!-- END GENERATED -->

</details>

<details>
<summary>Services of the object detection examples (9 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect,moves_robot where=page:rebuild/example-programs-object-detection.md sort=name -->
| Service | Type | Effect | Moves the robot |
|---|---|---|---|
| /garbage_classification/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | no |
| /garbage_classification/start | std_srvs/srv/Trigger | Calls /yolo/start, so that cards are recognized and gripped. | yes |
| /garbage_classification/stop | std_srvs/srv/Trigger | Calls /yolo/stop. A movement under way goes on to its end, and the program then switches the recognition on again. | no |
| /yolo/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | no |
| /yolo/start | std_srvs/srv/Trigger | Begins to recognize objects and to publish them. | no |
| /yolo/stop | std_srvs/srv/Trigger | Ends the recognition; the node then passes the camera pictures on unchanged. | no |
| /yolo_detect_demo/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | no |
| /yolo_detect_demo/start | std_srvs/srv/Trigger | Begins to recognize objects and to publish them. | no |
| /yolo_detect_demo/stop | std_srvs/srv/Trigger | Ends the recognition; the node then passes the camera pictures on unchanged. | no |
<!-- END GENERATED -->

</details>

<details>
<summary>Services of the examples for hands, faces and bodies (4 rows, none moves the robot)</summary>

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect where=page:rebuild/example-programs-hands-and-bodies.md sort=name -->
| Service | Type | Effect |
|---|---|---|
| /face_tracking/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. |
| /face_tracking/start | std_srvs/srv/Trigger | Nothing: the program follows faces from its start on and never looks at this switch. |
| /face_tracking/stop | std_srvs/srv/Trigger | Nothing useful: the program goes on following, and the call fails. |
| /pose_control_node/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. |
<!-- END GENERATED -->

</details>

<details>
<summary>Services of the color, tag and tracking examples (18 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect,moves_robot where=page:rebuild/example-programs-camera-pictures.md sort=name -->
| Service | Type | Effect | Moves the robot |
|---|---|---|---|
| /ar/init_finish | std_srvs/srv/Trigger | None; it exists before the model is loaded. | no |
| /color_detect/init_finish | std_srvs/srv/Trigger | None; its presence says that the program is ready. | no |
| /color_detect/set_circle_roi | interfaces/srv/SetCircleROI | Sets the part of the picture that is searched for colors of the kind circle. | no |
| /color_detect/set_line_roi | interfaces/srv/SetLineROI | Sets the three strips of the picture, and the weight of each, for the kind line. | no |
| /color_detect/set_param | interfaces/srv/SetColorDetectParam | Replaces the list of colors to look for, each with its kind of result. An empty list switches the search off. | no |
| /color_detect/set_rect_roi | interfaces/srv/SetCircleROI | Sets the part of the picture that is searched for colors of the kind rect. | no |
| /color_detect/start | std_srvs/srv/Trigger | Nothing while pictures are being received. | no |
| /color_detect/stop | std_srvs/srv/Trigger | Meant to end the camera subscription; by the code it ends the program. | no |
| /color_position/init_finish | std_srvs/srv/Trigger | None; its presence says that the program is ready. | no |
| /color_position/start | std_srvs/srv/Trigger | Asks /color_detect once more to look for the chosen color. | no |
| /color_recognition/init_finish | std_srvs/srv/Trigger | None; its presence says that the program is ready. | no |
| /color_recognition/start | std_srvs/srv/Trigger | Asks /color_detect once more to look for red, green and blue. | no |
| /color_track/init_finish | std_srvs/srv/Trigger | None; its presence says that the program is ready. | no |
| /color_track/set_color | interfaces/srv/SetString | Chooses the color to follow: red, green, blue, black or white. | yes |
| /color_track/start | std_srvs/srv/Trigger | Lets the arm follow the color; if an object is already seen, the arm moves at once. | yes |
| /color_track/stop | std_srvs/srv/Trigger | Stops the arm where it is, then by the code ends the program with an error. | no |
| /kcf_track/init_finish | std_srvs/srv/Trigger | None; its presence says that the program is ready. | no |
| /object_tracking/set_target_tag | interfaces/srv/SetPoint | Meant to choose another tag; by the code no tag is followed any more. | yes |

- **/color_detect/set_circle_roi, /color_detect/set_rect_roi:** Values are not checked. The field scale is ignored.
- **/color_detect/set_line_roi:** By the code the kind line works only after this call.
- **/color_detect/start:** It was meant to subscribe to the camera again after stop, but stop ends the program.
- **/color_detect/stop:** The program calls a function of ROS 1 that ROS 2 does not have.
- **/color_position/start, /color_recognition/start:** The program does this by itself at its start.
- **/object_tracking/set_target_tag:** The program stores the whole request where the number should be and reads none of its fields, so it never equals a tag number. Which of x, y and z was meant cannot be told from it. It then sends velocities of zero, on which by the walking code the legs go on stepping.
<!-- END GENERATED -->

</details>

### Voice programs

The voice programs, too, must be started first, and five of their seven services need the six-microphone array. Three set the array up or ask it for
its version, one recognizes a phrase, and three are `init_finish`. None moves the robot. How the programs work is on
[voice programs](../rebuild/voice-programs.md).

<details>
<summary>Services of the voice programs (7 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect where=page:rebuild/voice-programs.md sort=name -->
| Service | Type | Effect |
|---|---|---|
| /asr_node/init_finish | std_srvs/srv/Trigger | None; its presence says that spoken orders are listened for. |
| /awake_node/get_setting | std_srvs/srv/Trigger | Asks the array for its version. |
| /awake_node/init_finish | std_srvs/srv/Trigger | None; its presence says that the array is open and, if asked for, set up. |
| /awake_node/set_mic_type | xf_mic_asr_offline_msgs/srv/SetString | Tells the array which kind of microphones it has: mic4, mic6 or mic6_circle. |
| /awake_node/set_wakeup_word | xf_mic_asr_offline_msgs/srv/SetString | Writes a new wake word into the array. |
| /voice_control/get_offline_result | xf_mic_asr_offline_msgs/srv/GetOfflineResult | Beeps, waits 1 s, listens once and recognizes one phrase of the grammar. |
| /voice_control_move/init_finish | std_srvs/srv/Trigger | None; its presence says that the program is ready. |

- **/asr_node/init_finish:** Callers look only whether the service is there.
- **/awake_node/set_mic_type:** The node reads the port in a second thread at the same time, which can take the answer away. Set the array up at the start of the program instead.
- **/awake_node/set_wakeup_word:** The start at power-on writes the word of the launch file again.
- **/voice_control/get_offline_result:** A request with offline_recognise_start 0 is answered at once with empty texts.
<!-- END GENERATED -->

</details>

How this is known: Hiwonder's code for all groups except the position filter and the bridge for web clients. Those two are public software and rest on
[its own documents](#documentation-of-the-public-services). That the services of a normal start exist is measured.

## Services that can move the robot

Of all these groups, 44 services can make a joint move or let one go limp, directly or through a program that they command. 33 belong to the app
modes, ten to the examples, and one is `/controller/set_pose_1`. Before you call one, put the robot on the floor with free space around it, and look
up how to end what it starts.

<details>
<summary>What each of these services needs first, and how to undo it (44 rows)</summary>

The Hazards column gives the ids of records in `data/hazards.yaml`; [hazards](../overview/hazards.md) prints each in full.

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,precondition,undo,hazards,page where=moves_robot:yes sort=name notes=no -->
| Service | Needed first | Undo | Hazards | Page |
|---|---|---|---|---|
| /color_track/set_color | The example color_track runs. | Set the earlier color. | does not apply | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) |
| /color_track/start | The example color_track runs. With start:=false a color must also be set. | End the program; /color_track/stop ends it with an error. | does not apply | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) |
| /controller/set_pose_1 | does not apply | Ask for the stance DEFAULT_POSE, or publish a `Traveling` message with `gait` -2. | does not apply | [api/walking.md](walking.md) |
| /garbage_classification/start | Start `garbage_classification.launch.py` first. | Call /garbage_classification/stop. | does not apply | [rebuild/example-programs-object-detection.md](../rebuild/example-programs-object-detection.md) |
| /hand_gesture/enter | does not apply | Call /hand_gesture/exit. | app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /hand_gesture/exit | does not apply | does not apply | does not apply | [api/maker-applications.md](maker-applications.md) |
| /hand_gesture/heartbeat | does not apply | Send false. | app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /hand_gesture/set_running | Call /hand_gesture/enter first. | Send false, or call /hand_gesture/exit. | velocity-command-never-ends; app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /hand_trajectory/enter | does not apply | Call /hand_trajectory/exit. | does not apply | [api/maker-applications.md](maker-applications.md) |
| /hand_trajectory/start | Call /hand_trajectory/enter too, or no pictures arrive. | Call /hand_trajectory/stop. | does not apply | [api/maker-applications.md](maker-applications.md) |
| /intelligent_kick/enter | does not apply | Call /intelligent_kick/exit. | app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /intelligent_kick/exit | does not apply | does not apply | does not apply | [api/maker-applications.md](maker-applications.md) |
| /intelligent_kick/heartbeat | does not apply | Send false. | app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /intelligent_kick/set_color | Call /intelligent_kick/enter first. | Choose another color. | app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /intelligent_kick/set_running | Call /intelligent_kick/enter first. | Send false, or call /intelligent_kick/exit. | velocity-command-never-ends; app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /intelligent_kick/set_target_color | Call /intelligent_kick/enter first. | Send -1 for both x and y to stop taking a color; a color taken before stays. | app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /lidar_app/enter | does not apply | Call /lidar_app/exit. | app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /lidar_app/exit | does not apply | does not apply | does not apply | [api/maker-applications.md](maker-applications.md) |
| /lidar_app/heartbeat | does not apply | Send false. | app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /lidar_app/set_param | The mode must be entered; entering it resets the three values. | Set the old values, or call /lidar_app/enter, which resets them. | does not apply | [api/maker-applications.md](maker-applications.md) |
| /lidar_app/set_running | Call /lidar_app/enter first. | Send 0, or call /lidar_app/exit. | velocity-command-never-ends; app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /line_following/enter | does not apply | Call /line_following/exit. | app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /line_following/exit | does not apply | does not apply | does not apply | [api/maker-applications.md](maker-applications.md) |
| /line_following/heartbeat | does not apply | Send false. | app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /line_following/set_color | Call /line_following/enter first. | Choose another color. | app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /line_following/set_running | Call /line_following/enter first. | Send false, or call /line_following/exit. | velocity-command-never-ends; app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /line_following/set_target_color | Call /line_following/enter first. | Send -1 for both x and y to stop taking a color; the color chosen before is forgotten. | app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /object_classification/set_color | Start `object_classification.launch.py` first. | Call /object_classification/stop. | does not apply | [rebuild/example-programs-depth-and-detection.md](../rebuild/example-programs-depth-and-detection.md) |
| /object_classification/set_shape | Start `object_classification.launch.py` or `object_volume_measurement.launch.py` first. | Call /object_classification/stop. | does not apply | [rebuild/example-programs-depth-and-detection.md](../rebuild/example-programs-depth-and-detection.md) |
| /object_classification/start | Start `object_classification.launch.py` or `object_volume_measurement.launch.py` first. | Call /object_classification/stop. | does not apply | [rebuild/example-programs-depth-and-detection.md](../rebuild/example-programs-depth-and-detection.md) |
| /object_tracking/enter | Start app/object_tracking_node.launch.py; the program does not run after a normal start. | Call /object_tracking/exit. | app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /object_tracking/exit | Start app/object_tracking_node.launch.py; the program does not run after a normal start. | does not apply | does not apply | [api/maker-applications.md](maker-applications.md) |
| /object_tracking/heartbeat | Start app/object_tracking_node.launch.py; the program does not run after a normal start. | Send false. | app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /object_tracking/set_color | Call /object_tracking/enter first. | Choose another color. | app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /object_tracking/set_running | Call /object_tracking/enter first. | Send false, or call /object_tracking/exit. | velocity-command-never-ends; app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /object_tracking/set_target_color | Call /object_tracking/enter first. | Send -1 for both x and y; the color chosen before is forgotten. | app-mode-keeps-walking | [api/maker-applications.md](maker-applications.md) |
| /object_tracking/set_target_tag | The example apriltag_track runs. | Start the launch file again with target_tag. | velocity-command-never-ends | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) |
| /self_balancing/enter | does not apply | Call /self_balancing/exit. | does not apply | [api/maker-applications.md](maker-applications.md) |
| /self_balancing/exit | does not apply | does not apply | does not apply | [api/maker-applications.md](maker-applications.md) |
| /self_balancing/heartbeat | does not apply | Send false. | does not apply | [api/maker-applications.md](maker-applications.md) |
| /self_balancing/set_running | Call /self_balancing/enter first. | Send false, or call /self_balancing/exit. | does not apply | [api/maker-applications.md](maker-applications.md) |
| /track_and_grab/set_color | Start `track_and_grab.launch.py` first. | Call /track_and_grab/stop. | does not apply | [rebuild/example-programs-depth-and-detection.md](../rebuild/example-programs-depth-and-detection.md) |
| /track_and_grab/start | Start `track_and_grab.launch.py` first. | Call /track_and_grab/stop. | does not apply | [rebuild/example-programs-depth-and-detection.md](../rebuild/example-programs-depth-and-detection.md) |
| /track_and_grab/stop | Start `track_and_grab.launch.py` first. | Call /track_and_grab/start. | does not apply | [rebuild/example-programs-depth-and-detection.md](../rebuild/example-programs-depth-and-detection.md) |
<!-- END GENERATED -->

</details>

How this is known: Hiwonder's code, not tried.

## Actions

The actions listed here all move the robot too, but as a job that lasts. There are two kinds. Three trajectory actions exist after a normal start
and move a group of joints through a list of points. Two actions of Nav2, the public navigation software, exist only while navigation runs and walk
to places on the map. The table tells what to put into the goal of each, and which ones you can call back.

<!-- BEGIN GENERATED table file=data/api/actions.yaml columns=name,type,goal,can_cancel sort=name notes=no -->
| Action | Type | Goal | Can be canceled |
|---|---|---|---|
| /arm_controller/follow_joint_trajectory | control_msgs/action/FollowJointTrajectory | Move the arm joints 1 to 4 through a list of points: joint angles in radians, each with the time from the start. The goal must name joint1, joint2, joint3 and joint4. | no (inferred) |
| /follow_waypoints | nav2_msgs/action/FollowWaypoints | A list of places on the map, walked to in order with a wait of 200 ms at each. | yes |
| /gripper_controller/follow_joint_trajectory | control_msgs/action/FollowJointTrajectory | Move the gripper through a list of points: joint angles in radians, each with the time from the start. The goal must name r_joint. | no (inferred) |
| /leg_controller/follow_joint_trajectory | control_msgs/action/FollowJointTrajectory | Move the 18 leg joints through a list of points: joint angles in radians, each with the time from the start. The goal must name all 18 leg joints, such as coxa_LF_joint. | no (inferred) |
| /navigate_to_pose | nav2_msgs/action/NavigateToPose | A place on the map: position in meters and orientation, in the frame map. The name of a behavior tree may stay empty. | yes |
<!-- END GENERATED -->

The list is not complete: further actions of Nav2, and those of planned arm motion, are not entered. The maker defines no action type of its own.

### What a trajectory action does with your points

The servo program carries out all three trajectory actions, and it checks little. A goal must name every joint of its group and give each point its
angles and a time from the start. [Trajectory actions](../rebuild/servo-program-trajectory-actions.md) gives every step; these results surprise:

- **It cannot be canceled.** The request is refused and no progress is reported, so send short trajectories.
- **Success means that the time has passed,** not that the joints got there.
- **Points can vanish.** A point at the same time as the one before is skipped without a word, and so is a first point at time 0.
- **Missing angles are dangerous.** A later point without positions sends every joint of the group to angle 0. A point with too few of them aborts the
  goal before anything moves.
- **Angles are cut** to the servo's range without a word.
- **The arm action does not turn `joint5`,** because the maker's settings file lists `joint4` twice and `joint5` not at all. Use `/servo_controller` for it.
- **The walking program is not told** when the leg action moves the legs. So [stop a walk](walking.md#stop-the-robot) first, because otherwise
  [both send to the same servos](control-layers.md#when-two-sources-command-at-once).

A start time in `trajectory.header.stamp` is honored; 0 means now.

### After a navigation action

Unlike those three, both navigation actions can be canceled, but the robot does not come to rest by that. At the end Nav2 sends a velocity of zero, and
by the maker's code the legs go on stepping on the spot. Send a `Traveling` message with `gait` 0 to [stop them](walking.md#stop-the-robot).

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

<details>
<summary>Actions: node, progress, end and cancel (5 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/actions.yaml columns=name,node,feedback,result,after_cancel,on_failure sort=name notes=no -->
| Action | Node | Feedback | Result | After cancel | On failure |
|---|---|---|---|---|---|
| /arm_controller/follow_joint_trajectory | /controller_manager | Nothing is reported while it runs; the code prepares a progress message but never sends it. | Success once the time of the last point has passed; assumed, not measured. | does not apply | The goal is accepted and then aborted if it has no points, lacks one of the joints, or its first point has no positions. Judge by the status of the goal: in the first two cases `error_code` stays 0, which means success; in the third it is -1 (INVALID_GOAL). `error_string` is always empty. |
| /follow_waypoints | /waypoint_follower | The number of the place it is walking to. | Reached, given up or canceled; worked out from the position on the map. | Nav2 sends a velocity of zero; by the maker's code the legs go on stepping on the spot until a Traveling message with gait 0 ends it. | not recorded |
| /gripper_controller/follow_joint_trajectory | /controller_manager | Nothing is reported while it runs; the code prepares a progress message but never sends it. | Success once the time of the last point has passed; assumed, not measured. | does not apply | The goal is accepted and then aborted if it has no points, lacks one of the joints, or its first point has no positions. Judge by the status of the goal: in the first two cases `error_code` stays 0, which means success; in the third it is -1 (INVALID_GOAL). `error_string` is always empty. |
| /leg_controller/follow_joint_trajectory | /controller_manager | Nothing is reported while it runs; the code prepares a progress message but never sends it. | Success once the time of the last point has passed; assumed, not measured. | does not apply | The goal is accepted and then aborted if it has no points, lacks one of the joints, or its first point has no positions. Judge by the status of the goal: in the first two cases `error_code` stays 0, which means success; in the third it is -1 (INVALID_GOAL). `error_string` is always empty. |
| /navigate_to_pose | /bt_navigator | Position now, time under way, estimated time left, number of recoveries, distance left. | Reached, given up or canceled; worked out from the position on the map. | Nav2 sends a velocity of zero; by the maker's code the legs go on stepping on the spot until a Traveling message with gait 0 ends it. | not recorded |
<!-- END GENERATED -->

</details>

<details>
<summary>Actions: movement, hazards, origin, page and source (5 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/actions.yaml columns=name,moves_robot,hazards,origin,page,known_by sort=name notes=no -->
| Action | Moves the robot | Hazards | Origin | Page | Known by |
|---|---|---|---|---|---|
| /arm_controller/follow_joint_trajectory | yes | does not apply | custom (Hiwonder) | [api/manipulator.md](manipulator.md) | Hiwonder's code |
| /follow_waypoints | yes | velocity-command-never-ends | off the shelf | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) | Hiwonder's code |
| /gripper_controller/follow_joint_trajectory | yes | does not apply | custom (Hiwonder) | [api/manipulator.md](manipulator.md) | Hiwonder's code |
| /leg_controller/follow_joint_trajectory | yes | does not apply | custom (Hiwonder) | [api/ros2-services.md](ros2-services.md) | Hiwonder's code |
| /navigate_to_pose | yes | velocity-command-never-ends | off the shelf | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) | Hiwonder's code |
<!-- END GENERATED -->

</details>

How this is known: Hiwonder's code, not tried; that the trajectory actions refuse to be canceled is inferred. That these three exist is measured
(`ros-actions.txt` of 2026-12-29).

## Limits and known problems

The worst limit of the actions is that a trajectory under way cannot be called back. Problems of single services stand on the page that explains the
service, and all of them on [known problems](../overview/known-problems.md).

<!-- BEGIN GENERATED problems page=api/ros2-services.md -->
### The trajectory actions refuse to be canceled

- **Affects:** the three `follow_joint_trajectory` actions
- **What you see:** By the code a cancel request is refused, no progress is sent, and success is reported when the time is over, whether or not the servos got there.
- **Why:** The maker's program does not tell the ROS library to accept cancel requests, and the library's default is to refuse them.
- **What to do:** Send short trajectories, and read the servos if you need to know where they are.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py, class JointTrajectoryActionController; [ros2-rclpy-source](../overview/references.md#ros2-rclpy-source) rclpy/rclpy/action/server.py, function default_cancel_callback
<!-- END GENERATED -->

## Reference

These tables hold the same 139 services once more, by name, for looking up one of them. Open the first when you write a call or when a reply puzzles
you, because it tells what the service needs and how it fails. Open the second for the node that answers. In the first, "not recorded" under
"On failure" means that this documentation does not know what happens, not that nothing can go wrong.

<details>
<summary>What every service needs, replies, does on failure and leaves behind (139 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,precondition,reply,on_failure,undo,persists sort=name notes=no -->
| Service | Needed first | Reply | On failure | Undo | Kept after power-off |
|---|---|---|---|---|---|
| /ar/init_finish | The example ar runs. | `success` true. | none known | does not apply | no |
| /arm_kinematics/get_current_pose | /controller_manager must publish servo states. | `solution` says whether a pose was found, `pose` holds it. `success` is always true. | No solution: `solution` false. Before the first servo state the error is not caught and ends the node. | does not apply | no |
| /arm_kinematics/get_joint_range | does not apply | Five pairs in `data`, in degrees. `success` is always true. | If the two halves of the calculation hold different ranges, the node assigns a value of the wrong type, which raises an error. | does not apply | no |
| /arm_kinematics/get_link | does not apply | Five lengths in `data`. `success` is always true. | If the two halves of the calculation hold different lengths, the node assigns a value of the wrong type, which raises an error. | does not apply | no |
| /arm_kinematics/init_finish | does not apply | Always success. | not recorded | does not apply | no |
| /arm_kinematics/set_joint_range | does not apply | Always success. | Nothing is checked. If a pair has its larger angle first, no angle lies in it, and every later request is answered without a solution. | Read the old values with /arm_kinematics/get_joint_range first and set them again, or start the robot's programs again. | no |
| /arm_kinematics/set_joint_value_target | does not apply | `solution` says whether a pose was found, `pose` holds it. `success` is always true. | No solution: `solution` false. With fewer than five values the error is not caught and ends the node. | does not apply | no |
| /arm_kinematics/set_link | does not apply | Always success. | Nothing is checked. With link1 or link2 at 0 the next request to /arm_kinematics/set_pose_target ends the node. | Read the old values with /arm_kinematics/get_link first and set them again, or start the robot's programs again. | no |
| /arm_kinematics/set_pose_target | /controller_manager must publish servo states, because the solution nearest to the present position is chosen. | `pulse` holds the positions of servos 19 to 23 in counts; it is empty if there is no solution. `success` is always true. | No solution: `success` true and an empty `pulse`. Always test `pulse`. Fewer than three numbers in `position` or two in `pitch_range` are an error that is not caught and ends the node. | does not apply | no |
| /asr_node/init_finish | The launch file mic_init.launch.py runs, with either voice unit. | `success` true with the six-microphone array, false with the WonderEcho Pro. | none known | does not apply | no |
| /awake_node/get_setting | The launch file mic_init.launch.py runs with MIC_TYPE set to xf. | `success` always false; `message` holds the part of the answer of the array from code on, or the word False. | No reply comes if the array does not answer, and the node then answers no other request either. | does not apply | no |
| /awake_node/init_finish | The launch file mic_init.launch.py runs with MIC_TYPE set to xf. | `success` true. | none known | does not apply | no |
| /awake_node/set_mic_type | The launch file mic_init.launch.py runs with MIC_TYPE set to xf. | `success` always false; `message` holds the part of the answer of the array from code on, or the word False. | No reply comes if the array does not answer, and the node then answers no other request either. | Send mic6_circle. | unknown (read it from the robot while it is switched on) |
| /awake_node/set_wakeup_word | The launch file mic_init.launch.py runs with MIC_TYPE set to xf. | `success` false and an empty `message`, also when it worked; it comes 30 s after the command was sent. | No reply comes if the array does not answer, and the node then answers no other request either. | Send the old wake word. | unknown (read it from the robot while it is switched on) |
| /color_detect/init_finish | The example color_detect runs. | `success` true. | none known | does not apply | no |
| /color_detect/set_circle_roi | The example color_detect runs. | `success` true, `message` set_circle_roi. | none known | Set 0, 640, 0, 480 again. | no |
| /color_detect/set_line_roi | The example color_detect runs. | `success` true, `message` set_line_roi. | A strip that holds no pixel of the picture, such as one below row 400, ends the picture processing as soon as a line is looked for; the reply still says success. | does not apply | no |
| /color_detect/set_param | The example color_detect runs. | `success` true, `message` set_param; the color names are not checked. | A color name that is not in lab_config.yaml ends the picture processing; the reply still says success. | Call it with the earlier list, or with an empty one. | no |
| /color_detect/set_rect_roi | The example color_detect runs. | `success` true, `message` set_rect_roi. | none known | Set 0, 640, 0, 480 again. | no |
| /color_detect/start | The example color_detect runs. | `success` true, `message` start. | none known | does not apply | no |
| /color_detect/stop | The example color_detect runs. | No reply (inferred): the error comes before it. | The program ends with an error. | Start the launch file again. | no |
| /color_position/init_finish | The example color_position runs. | `success` true. | none known | does not apply | no |
| /color_position/start | The example color_position runs. | `success` true, `message` start, also if /color_detect refused. | No reply while /color_detect does not answer. | does not apply | no |
| /color_recognition/init_finish | The example color_recognition runs. | `success` true. | none known | does not apply | no |
| /color_recognition/start | The example color_recognition runs. | `success` true, `message` start, also if /color_detect refused. | No reply while /color_detect does not answer. | does not apply | no |
| /color_track/init_finish | The example color_track runs. | `success` true. | none known | does not apply | no |
| /color_track/set_color | The example color_track runs. | `success` true, `message` set_color, also for an unknown name. | An unknown name ends the picture processing of /color_detect without a message to the caller. | Set the earlier color. | no |
| /color_track/start | The example color_track runs. With start:=false a color must also be set. | `success` true, `message` start. | none known | End the program; /color_track/stop ends it with an error. | no |
| /color_track/stop | The example color_track runs. | No reply (inferred): the error comes before it. | The program ends. | Start the launch file again. | no |
| /controller/set_pose_1 | does not apply | `result` 0. It comes at once, before the stance has been taken. | An unknown name raises an error, and the code that should report it writes to a field the reply does not have (`msg` for `message`), which raises another. By the code no reply comes and the error ends the node; not tried. | Ask for the stance DEFAULT_POSE, or publish a `Traveling` message with `gait` -2. | no |
| /controller_manager/init_finish | does not apply | Always success. | not recorded | does not apply | no |
| /cross_bridge/init_finish | Start `cross_bridge.launch.py` first. | Always success. | not recorded | does not apply | no |
| /enable | does not apply | Empty. | not recorded | does not apply | no |
| /face_tracking/init_finish | Start `face_track.launch.py` first. | Always success. | not recorded | does not apply | no |
| /face_tracking/start | Start `face_track.launch.py` first. | Always success, at once. The message is start. | not recorded | does not apply | no |
| /face_tracking/stop | Start `face_track.launch.py` first. | none | The function uses a name that the file does not define, so it raises an error before it answers; what then becomes of the program was not tried. | does not apply | no |
| /garbage_classification/init_finish | Start `garbage_classification.launch.py` first. | Always success. | not recorded | does not apply | no |
| /garbage_classification/start | Start `garbage_classification.launch.py` first. | Success, after /yolo has answered; the message is start. | not recorded | Call /garbage_classification/stop. | no |
| /garbage_classification/stop | Start `garbage_classification.launch.py` first. | Success, after /yolo has answered; the message is stop. | not recorded | Call /garbage_classification/start. | no |
| /hand_gesture/enter | does not apply | Always success, before the motion has ended. | not recorded | Call /hand_gesture/exit. | no |
| /hand_gesture/exit | does not apply | Always success, before the motion has ended. | not recorded | does not apply | no |
| /hand_gesture/heartbeat | does not apply | Always success. | not recorded | Send false. | no |
| /hand_gesture/init_finish | does not apply | Always success. | not recorded | does not apply | no |
| /hand_gesture/set_running | Call /hand_gesture/enter first. | Always success, once /hand_trajectory has answered. | not recorded | Send false, or call /hand_gesture/exit. | no |
| /hand_trajectory/enter | does not apply | Always success. | not recorded | Call /hand_trajectory/exit. | no |
| /hand_trajectory/exit | does not apply | Always success; its text says enter. | not recorded | does not apply | no |
| /hand_trajectory/init_finish | does not apply | Always success. | not recorded | does not apply | no |
| /hand_trajectory/start | Call /hand_trajectory/enter too, or no pictures arrive. | Always success. | not recorded | Call /hand_trajectory/stop. | no |
| /hand_trajectory/stop | does not apply | Always success. | not recorded | Call /hand_trajectory/start. | no |
| /init_pose/init_finish | does not apply | Always success. | not recorded | does not apply | no |
| /intelligent_kick/enter | does not apply | Always success, before the motion has ended. | not recorded | Call /intelligent_kick/exit. | no |
| /intelligent_kick/exit | does not apply | Always success, before the motion has ended. | not recorded | does not apply | no |
| /intelligent_kick/get_target_color | does not apply | `message` holds red, green and blue, 0 to 255, joined by commas; `success` is false until a color has been chosen for the first time. | not recorded | does not apply | no |
| /intelligent_kick/heartbeat | does not apply | Always success. | not recorded | Send false. | no |
| /intelligent_kick/set_color | Call /intelligent_kick/enter first. | Success, or false with a text for a name that is not in the maker's color file. | A reply that says so. | Choose another color. | no |
| /intelligent_kick/set_running | Call /intelligent_kick/enter first. | Always success, also when no color has been chosen. | not recorded | Send false, or call /intelligent_kick/exit. | no |
| /intelligent_kick/set_target_color | Call /intelligent_kick/enter first. | Always success, before the color has been taken; ask /intelligent_kick/get_target_color for the result. | not recorded | Send -1 for both x and y to stop taking a color; a color taken before stays. | no |
| /intelligent_kick/set_threshold | does not apply | Always success; the value is not checked. | not recorded | Set the old value; it is 0.5 after the start, and entering the mode does not reset it. | no |
| /joystick_control/init_finish | does not apply | Always success. | not recorded | does not apply | no |
| /kcf_track/init_finish | The example kcf runs. | `success` true. | none known | does not apply | no |
| /lidar_app/enter | does not apply | Always success, before the motion has ended. | not recorded | Call /lidar_app/exit. | no |
| /lidar_app/exit | does not apply | Always success, before the motion has ended. | not recorded | does not apply | no |
| /lidar_app/heartbeat | does not apply | Always success. | not recorded | Send false. | no |
| /lidar_app/init_finish | does not apply | Always success. | not recorded | does not apply | no |
| /lidar_app/set_param | The mode must be entered; entering it resets the three values. | `success` is false even when the values were accepted; then `message` is empty. A refusal carries a text. | A value out of range: `success` false with a text. Any number of values other than three raises an error that ends the node. | Set the old values, or call /lidar_app/enter, which resets them. | no |
| /lidar_app/set_running | Call /lidar_app/enter first. | Success, or false with a text for a number outside 0 to 3; the stance is taken even then. | not recorded | Send 0, or call /lidar_app/exit. | no |
| /line_following/enter | does not apply | Always success, before the motion has ended. | not recorded | Call /line_following/exit. | no |
| /line_following/exit | does not apply | Always success, before the motion has ended. | not recorded | does not apply | no |
| /line_following/get_target_color | does not apply | `message` holds red, green and blue, 0 to 255, joined by commas; `success` is false while no color is chosen. For a color chosen by name the order is blue, green, red: `0,50,255` for red. | not recorded | does not apply | no |
| /line_following/heartbeat | does not apply | Always success. | not recorded | Send false. | no |
| /line_following/init_finish | does not apply | Always success. | not recorded | does not apply | no |
| /line_following/set_color | Call /line_following/enter first. | Always success, also for a name that is not known. | With an unknown name the robot is told to take the standard stance for every picture that arrives. | Choose another color. | no |
| /line_following/set_running | Call /line_following/enter first. | Always success, also when no color has been chosen. | not recorded | Send false, or call /line_following/exit. | no |
| /line_following/set_target_color | Call /line_following/enter first. | Always success, before the color has been taken; ask /line_following/get_target_color for the result. | not recorded | Send -1 for both x and y to stop taking a color; the color chosen before is forgotten. | no |
| /line_following/set_threshold | does not apply | Always success; the value is not checked. | not recorded | Set the old value; /line_following/enter sets it to 0.5. | no |
| /object_classification/init_finish | Start `object_classification.launch.py` or `object_volume_measurement.launch.py` first. | Always success. | not recorded | does not apply | no |
| /object_classification/set_color | Start `object_classification.launch.py` first. | Always success, at once. The message is set_color. | not recorded | Call /object_classification/stop. | no |
| /object_classification/set_shape | Start `object_classification.launch.py` or `object_volume_measurement.launch.py` first. | Always success, at once. The message is set_shape. | not recorded | Call /object_classification/stop. | no |
| /object_classification/start | Start `object_classification.launch.py` or `object_volume_measurement.launch.py` first. | Always success, at once. The message is start. | not recorded | Call /object_classification/stop. | no |
| /object_classification/stop | Start `object_classification.launch.py` or `object_volume_measurement.launch.py` first. | Always success, at once. The message is stop. | not recorded | Call set_shape or set_color. | no |
| /object_tracking/enter | Start app/object_tracking_node.launch.py; the program does not run after a normal start. | Always success, before the motion has ended. | not recorded | Call /object_tracking/exit. | no |
| /object_tracking/exit | Start app/object_tracking_node.launch.py; the program does not run after a normal start. | Always success, before the motion has ended. | not recorded | does not apply | no |
| /object_tracking/get_target_color | Start app/object_tracking_node.launch.py; the program does not run after a normal start. | `message` holds red, green and blue, 0 to 255, joined by commas; `success` is false while no color is chosen. For a color chosen by name the order is blue, green, red: `0,50,255` for red. | not recorded | does not apply | no |
| /object_tracking/heartbeat | Start app/object_tracking_node.launch.py; the program does not run after a normal start. | Always success. | not recorded | Send false. | no |
| /object_tracking/init_finish | Start app/object_tracking_node.launch.py; the program does not run after a normal start. | Always success. | not recorded | does not apply | no |
| /object_tracking/set_color | Call /object_tracking/enter first. | Always success, also for a name that is not known. | With an unknown name no velocity is sent any more; a walk under way goes on. | Choose another color. | no |
| /object_tracking/set_running | Call /object_tracking/enter first. | Always success, also when no color has been chosen. | not recorded | Send false, or call /object_tracking/exit. | no |
| /object_tracking/set_target_color | Call /object_tracking/enter first. | Always success, before the color has been taken; ask /object_tracking/get_target_color for the result. | not recorded | Send -1 for both x and y; the color chosen before is forgotten. | no |
| /object_tracking/set_target_tag | The example apriltag_track runs. | `success` true, `message` set_target_color, although nothing useful was set. | It never reports one. | Start the launch file again with target_tag. | no |
| /object_tracking/set_threshold | Start app/object_tracking_node.launch.py; the program does not run after a normal start. | Always success; the value is not checked. | not recorded | Set the old value; /object_tracking/enter sets it to 0.5. | no |
| /pose_control_node/init_finish | Start `pose_control.launch.py` first. | Always success. | not recorded | does not apply | no |
| /prevent_falling/init_finish | Start `prevent_falling.launch.py` first. | Always success. | not recorded | does not apply | no |
| /ros_robot_controller/bus_servo/get_state | The servos must have battery power, and reading from the board must be on. | One entry for each entry of the request, with the values asked for as lists; a list is empty if the board reported that the servo did not answer. `success` is always true. | Asked for voltage or torque state, or on a position below 0, the node that drives the servos ends. If the control board does not answer, no reply comes and the whole node stays blocked. | does not apply | no |
| /ros_robot_controller/init_finish | does not apply | Always success. | not recorded | does not apply | no |
| /ros_robot_controller/pwm_servo/get_state | does not apply | none | The function accepts one argument where ROS 2 hands it two; the error is not caught and ends the node that drives all servos. | Start the robot's programs again. | no |
| /rosapi/action_servers | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/delete_param | does not apply | not recorded | not recorded | Set the old value again. | no |
| /rosapi/get_param | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/get_param_names | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/get_ros_version | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/get_time | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/has_param | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/interfaces | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/message_details | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/node_details | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/nodes | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/publishers | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/service_node | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/service_providers | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/service_request_details | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/service_response_details | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/service_type | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/services | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/services_for_type | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/set_param | does not apply | Empty; it does not say whether the parameter was changed. | not recorded | Set the old value again. | no |
| /rosapi/subscribers | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/topic_type | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/topics | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/topics_and_raw_types | does not apply | not recorded | not recorded | does not apply | no |
| /rosapi/topics_for_type | does not apply | not recorded | not recorded | does not apply | no |
| /self_balancing/enter | does not apply | Always success, before the motion has ended. | not recorded | Call /self_balancing/exit. | no |
| /self_balancing/exit | does not apply | Always success, before the motion has ended. | not recorded | does not apply | no |
| /self_balancing/heartbeat | does not apply | Always success. | not recorded | Send false. | no |
| /self_balancing/init_finish | does not apply | Always success. | not recorded | does not apply | no |
| /self_balancing/set_running | Call /self_balancing/enter first. | Always success. | not recorded | Send false, or call /self_balancing/exit. | no |
| /set_pose | does not apply | Empty. | not recorded | Set another pose. | no |
| /toggle | does not apply | `status` is true if the state changed, false if it already was as asked. | not recorded | Send the other value. | no |
| /track_and_grab/init_finish | Start `track_and_grab.launch.py` first. | Always success. | not recorded | does not apply | no |
| /track_and_grab/set_color | Start `track_and_grab.launch.py` first. | Always success, at once. The message is set_color. | A name that the file does not hold is accepted; every picture then logs an error and nothing moves. | Call /track_and_grab/stop. | no |
| /track_and_grab/start | Start `track_and_grab.launch.py` first. | Always success, at once. The message is start. | not recorded | Call /track_and_grab/stop. | no |
| /track_and_grab/stop | Start `track_and_grab.launch.py` first. | Always success, at once. The message is stop. | not recorded | Call /track_and_grab/start. | no |
| /voice_control/get_offline_result | The launch file mic_init.launch.py runs with MIC_TYPE set to xf. An application number and a speech model of your own from iFLYTEK. | `result` ok and the phrase in `text`, or fail with a reason and a blank as `text`; it comes when the listening is over. | All texts are empty if the recognizer cannot be started. If the sound device cannot be opened the program ends and no reply comes. | does not apply | no |
| /voice_control_move/init_finish | The program voice_control_move.py runs. | `success` true. | none known | does not apply | no |
| /yolo/init_finish | Start `yolo_detect.launch.py` or `garbage_classification.launch.py` first. | Always success. | not recorded | does not apply | no |
| /yolo/start | Start `yolo_detect.launch.py` or `garbage_classification.launch.py` first. | Always success, at once. The message is empty. | not recorded | Call /yolo/stop. | no |
| /yolo/stop | Start `yolo_detect.launch.py` or `garbage_classification.launch.py` first. | Always success, at once. The message is empty. | not recorded | Call /yolo/start. | no |
| /yolo_detect_demo/init_finish | Start `yolo_detect_demo.launch.py` first. | Always success. | not recorded | does not apply | no |
| /yolo_detect_demo/start | Start `yolo_detect_demo.launch.py` first. | Always success, at once. The message is start. | not recorded | Call /yolo_detect_demo/stop. | no |
| /yolo_detect_demo/stop | Start `yolo_detect_demo.launch.py` first. | Always success, at once. The message is stop. | not recorded | Call /yolo_detect_demo/start. | no |
<!-- END GENERATED -->

</details>

<details>
<summary>Type, node, movement, origin and source of every service (139 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,node,moves_robot,called_on_robot,origin,known_by sort=name notes=no -->
| Service | Type | Node | Moves the robot | Called on the robot | Origin | Known by |
|---|---|---|---|---|---|---|
| /ar/init_finish | std_srvs/srv/Trigger | /ar | no | no | custom (Hiwonder) | Hiwonder's code |
| /arm_kinematics/get_current_pose | arm_kinematics_msgs/srv/GetRobotPose | /arm_kinematics | no | no | custom (Hiwonder) | Hiwonder's code |
| /arm_kinematics/get_joint_range | arm_kinematics_msgs/srv/GetJointRange | /arm_kinematics | no | no | custom (Hiwonder) | Hiwonder's code |
| /arm_kinematics/get_link | arm_kinematics_msgs/srv/GetLink | /arm_kinematics | no | no | custom (Hiwonder) | Hiwonder's code |
| /arm_kinematics/init_finish | std_srvs/srv/Trigger | /arm_kinematics | no | no | custom (Hiwonder) | Hiwonder's code |
| /arm_kinematics/set_joint_range | arm_kinematics_msgs/srv/SetJointRange | /arm_kinematics | no | no | custom (Hiwonder) | Hiwonder's code |
| /arm_kinematics/set_joint_value_target | arm_kinematics_msgs/srv/SetJointValue | /arm_kinematics | no | no | custom (Hiwonder) | Hiwonder's code |
| /arm_kinematics/set_link | arm_kinematics_msgs/srv/SetLink | /arm_kinematics | no | no | custom (Hiwonder) | Hiwonder's code |
| /arm_kinematics/set_pose_target | arm_kinematics_msgs/srv/SetRobotPose | /arm_kinematics | no | no | custom (Hiwonder) | Hiwonder's code |
| /asr_node/init_finish | std_srvs/srv/Trigger | /asr_node | no | no | custom (Hiwonder) | Hiwonder's code |
| /awake_node/get_setting | std_srvs/srv/Trigger | /awake_node | no | no | custom (Hiwonder) | Hiwonder's code |
| /awake_node/init_finish | std_srvs/srv/Trigger | /awake_node | no | no | custom (Hiwonder) | Hiwonder's code |
| /awake_node/set_mic_type | xf_mic_asr_offline_msgs/srv/SetString | /awake_node | no | no | custom (Hiwonder) | Hiwonder's code |
| /awake_node/set_wakeup_word | xf_mic_asr_offline_msgs/srv/SetString | /awake_node | no | no | custom (Hiwonder) | Hiwonder's code |
| /color_detect/init_finish | std_srvs/srv/Trigger | /color_detect | no | no | custom (Hiwonder) | Hiwonder's code |
| /color_detect/set_circle_roi | interfaces/srv/SetCircleROI | /color_detect | no | no | custom (Hiwonder) | Hiwonder's code |
| /color_detect/set_line_roi | interfaces/srv/SetLineROI | /color_detect | no | no | custom (Hiwonder) | Hiwonder's code |
| /color_detect/set_param | interfaces/srv/SetColorDetectParam | /color_detect | no | no | custom (Hiwonder) | Hiwonder's code |
| /color_detect/set_rect_roi | interfaces/srv/SetCircleROI | /color_detect | no | no | custom (Hiwonder) | Hiwonder's code |
| /color_detect/start | std_srvs/srv/Trigger | /color_detect | no | no | custom (Hiwonder) | Hiwonder's code |
| /color_detect/stop | std_srvs/srv/Trigger | /color_detect | no | no | custom (Hiwonder) | Hiwonder's code |
| /color_position/init_finish | std_srvs/srv/Trigger | /color_position | no | no | custom (Hiwonder) | Hiwonder's code |
| /color_position/start | std_srvs/srv/Trigger | /color_position | no | no | custom (Hiwonder) | Hiwonder's code |
| /color_recognition/init_finish | std_srvs/srv/Trigger | /color_recognition | no | no | custom (Hiwonder) | Hiwonder's code |
| /color_recognition/start | std_srvs/srv/Trigger | /color_recognition | no | no | custom (Hiwonder) | Hiwonder's code |
| /color_track/init_finish | std_srvs/srv/Trigger | /color_track | no | no | custom (Hiwonder) | Hiwonder's code |
| /color_track/set_color | interfaces/srv/SetString | /color_track | yes | no | custom (Hiwonder) | Hiwonder's code |
| /color_track/start | std_srvs/srv/Trigger | /color_track | yes | no | custom (Hiwonder) | Hiwonder's code |
| /color_track/stop | std_srvs/srv/Trigger | /color_track | no | no | custom (Hiwonder) | Hiwonder's code |
| /controller/set_pose_1 | kinematics_msgs/srv/SetPose1 | /controller | yes | no | custom (Hiwonder) | Hiwonder's code |
| /controller_manager/init_finish | std_srvs/srv/Trigger | /controller_manager | no | no | custom (Hiwonder) | Hiwonder's code |
| /cross_bridge/init_finish | std_srvs/srv/Trigger | /cross_bridge | no | no | custom (Hiwonder) | Hiwonder's code |
| /enable | std_srvs/srv/Empty | /ekf_filter_node | no | no | off the shelf | part maker's document |
| /face_tracking/init_finish | std_srvs/srv/Trigger | /face_tracking | no | no | custom (Hiwonder) | Hiwonder's code |
| /face_tracking/start | std_srvs/srv/Trigger | /face_tracking | no | no | custom (Hiwonder) | Hiwonder's code |
| /face_tracking/stop | std_srvs/srv/Trigger | /face_tracking | no | no | custom (Hiwonder) | Hiwonder's code |
| /garbage_classification/init_finish | std_srvs/srv/Trigger | /garbage_classification | no | no | custom (Hiwonder) | Hiwonder's code |
| /garbage_classification/start | std_srvs/srv/Trigger | /garbage_classification | yes | no | custom (Hiwonder) | Hiwonder's code |
| /garbage_classification/stop | std_srvs/srv/Trigger | /garbage_classification | no | no | custom (Hiwonder) | Hiwonder's code |
| /hand_gesture/enter | std_srvs/srv/Trigger | /hand_gesture | yes | no | custom (Hiwonder) | Hiwonder's code |
| /hand_gesture/exit | std_srvs/srv/Trigger | /hand_gesture | yes | no | custom (Hiwonder) | Hiwonder's code |
| /hand_gesture/heartbeat | std_srvs/srv/SetBool | /hand_gesture | yes | no | custom (Hiwonder) | Hiwonder's code |
| /hand_gesture/init_finish | std_srvs/srv/Trigger | /hand_gesture | no | no | custom (Hiwonder) | Hiwonder's code |
| /hand_gesture/set_running | std_srvs/srv/SetBool | /hand_gesture | yes | no | custom (Hiwonder) | Hiwonder's code |
| /hand_trajectory/enter | std_srvs/srv/Trigger | /hand_trajectory | yes | no | custom (Hiwonder) | Hiwonder's code |
| /hand_trajectory/exit | std_srvs/srv/Trigger | /hand_trajectory | no | no | custom (Hiwonder) | Hiwonder's code |
| /hand_trajectory/init_finish | std_srvs/srv/Trigger | /hand_trajectory | no | no | custom (Hiwonder) | Hiwonder's code |
| /hand_trajectory/start | std_srvs/srv/Trigger | /hand_trajectory | yes | no | custom (Hiwonder) | Hiwonder's code |
| /hand_trajectory/stop | std_srvs/srv/Trigger | /hand_trajectory | no | no | custom (Hiwonder) | Hiwonder's code |
| /init_pose/init_finish | std_srvs/srv/Trigger | /init_pose | no | no | custom (Hiwonder) | Hiwonder's code |
| /intelligent_kick/enter | std_srvs/srv/Trigger | /intelligent_kick | yes | no | custom (Hiwonder) | Hiwonder's code |
| /intelligent_kick/exit | std_srvs/srv/Trigger | /intelligent_kick | yes | no | custom (Hiwonder) | Hiwonder's code |
| /intelligent_kick/get_target_color | std_srvs/srv/Trigger | /intelligent_kick | no | no | custom (Hiwonder) | Hiwonder's code |
| /intelligent_kick/heartbeat | std_srvs/srv/SetBool | /intelligent_kick | yes | no | custom (Hiwonder) | Hiwonder's code |
| /intelligent_kick/set_color | interfaces/srv/SetString | /intelligent_kick | yes | no | custom (Hiwonder) | Hiwonder's code |
| /intelligent_kick/set_running | std_srvs/srv/SetBool | /intelligent_kick | yes | no | custom (Hiwonder) | Hiwonder's code |
| /intelligent_kick/set_target_color | interfaces/srv/SetPoint | /intelligent_kick | yes | no | custom (Hiwonder) | Hiwonder's code |
| /intelligent_kick/set_threshold | interfaces/srv/SetFloat64 | /intelligent_kick | no | no | custom (Hiwonder) | Hiwonder's code |
| /joystick_control/init_finish | std_srvs/srv/Trigger | /joystick_control | no | no | custom (Hiwonder) | Hiwonder's code |
| /kcf_track/init_finish | std_srvs/srv/Trigger | /kcf_track | no | no | custom (Hiwonder) | Hiwonder's code |
| /lidar_app/enter | std_srvs/srv/Trigger | /lidar_app | yes | no | custom (Hiwonder) | Hiwonder's code |
| /lidar_app/exit | std_srvs/srv/Trigger | /lidar_app | yes | no | custom (Hiwonder) | Hiwonder's code |
| /lidar_app/heartbeat | std_srvs/srv/SetBool | /lidar_app | yes | no | custom (Hiwonder) | Hiwonder's code |
| /lidar_app/init_finish | std_srvs/srv/Trigger | /lidar_app | no | no | custom (Hiwonder) | Hiwonder's code |
| /lidar_app/set_param | interfaces/srv/SetFloat64List | /lidar_app | yes | no | custom (Hiwonder) | Hiwonder's code |
| /lidar_app/set_running | interfaces/srv/SetInt64 | /lidar_app | yes | no | custom (Hiwonder) | Hiwonder's code |
| /line_following/enter | std_srvs/srv/Trigger | /line_following | yes | no | custom (Hiwonder) | Hiwonder's code |
| /line_following/exit | std_srvs/srv/Trigger | /line_following | yes | no | custom (Hiwonder) | Hiwonder's code |
| /line_following/get_target_color | std_srvs/srv/Trigger | /line_following | no | no | custom (Hiwonder) | Hiwonder's code |
| /line_following/heartbeat | std_srvs/srv/SetBool | /line_following | yes | no | custom (Hiwonder) | Hiwonder's code |
| /line_following/init_finish | std_srvs/srv/Trigger | /line_following | no | no | custom (Hiwonder) | Hiwonder's code |
| /line_following/set_color | interfaces/srv/SetString | /line_following | yes | no | custom (Hiwonder) | Hiwonder's code |
| /line_following/set_running | std_srvs/srv/SetBool | /line_following | yes | no | custom (Hiwonder) | Hiwonder's code |
| /line_following/set_target_color | interfaces/srv/SetPoint | /line_following | yes | no | custom (Hiwonder) | Hiwonder's code |
| /line_following/set_threshold | interfaces/srv/SetFloat64 | /line_following | no | no | custom (Hiwonder) | Hiwonder's code |
| /object_classification/init_finish | std_srvs/srv/Trigger | /object_classification | no | no | custom (Hiwonder) | Hiwonder's code |
| /object_classification/set_color | interfaces/srv/SetStringList | /object_classification | yes | no | custom (Hiwonder) | Hiwonder's code |
| /object_classification/set_shape | interfaces/srv/SetStringList | /object_classification | yes | no | custom (Hiwonder) | Hiwonder's code |
| /object_classification/start | std_srvs/srv/Trigger | /object_classification | yes | no | custom (Hiwonder) | Hiwonder's code |
| /object_classification/stop | std_srvs/srv/Trigger | /object_classification | no | no | custom (Hiwonder) | Hiwonder's code |
| /object_tracking/enter | std_srvs/srv/Trigger | /object_tracking | yes | no | custom (Hiwonder) | Hiwonder's code |
| /object_tracking/exit | std_srvs/srv/Trigger | /object_tracking | yes | no | custom (Hiwonder) | Hiwonder's code |
| /object_tracking/get_target_color | std_srvs/srv/Trigger | /object_tracking | no | no | custom (Hiwonder) | Hiwonder's code |
| /object_tracking/heartbeat | std_srvs/srv/SetBool | /object_tracking | yes | no | custom (Hiwonder) | Hiwonder's code |
| /object_tracking/init_finish | std_srvs/srv/Trigger | /object_tracking | no | no | custom (Hiwonder) | Hiwonder's code |
| /object_tracking/set_color | interfaces/srv/SetString | /object_tracking | yes | no | custom (Hiwonder) | Hiwonder's code |
| /object_tracking/set_running | std_srvs/srv/SetBool | /object_tracking | yes | no | custom (Hiwonder) | Hiwonder's code |
| /object_tracking/set_target_color | interfaces/srv/SetPoint | /object_tracking | yes | no | custom (Hiwonder) | Hiwonder's code |
| /object_tracking/set_target_tag | interfaces/srv/SetPoint | /object_tracking | yes | no | custom (Hiwonder) | Hiwonder's code |
| /object_tracking/set_threshold | interfaces/srv/SetFloat64 | /object_tracking | no | no | custom (Hiwonder) | Hiwonder's code |
| /pose_control_node/init_finish | std_srvs/srv/Trigger | /pose_control_node | no | no | custom (Hiwonder) | Hiwonder's code |
| /prevent_falling/init_finish | std_srvs/srv/Trigger | /prevent_falling | no | no | custom (Hiwonder) | Hiwonder's code |
| /ros_robot_controller/bus_servo/get_state | ros_robot_controller_msgs/srv/GetBusServoState | /ros_robot_controller | no | no | custom (Hiwonder) | Hiwonder's code |
| /ros_robot_controller/init_finish | std_srvs/srv/Trigger | /ros_robot_controller | no | no | custom (Hiwonder) | Hiwonder's code |
| /ros_robot_controller/pwm_servo/get_state | ros_robot_controller_msgs/srv/GetPWMServoState | /ros_robot_controller | no | no | custom (Hiwonder) | Hiwonder's code |
| /rosapi/action_servers | rosapi_msgs/srv/GetActionServers | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/delete_param | rosapi_msgs/srv/DeleteParam | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/get_param | rosapi_msgs/srv/GetParam | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/get_param_names | rosapi_msgs/srv/GetParamNames | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/get_ros_version | rosapi_msgs/srv/GetROSVersion | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/get_time | rosapi_msgs/srv/GetTime | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/has_param | rosapi_msgs/srv/HasParam | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/interfaces | rosapi_msgs/srv/Interfaces | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/message_details | rosapi_msgs/srv/MessageDetails | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/node_details | rosapi_msgs/srv/NodeDetails | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/nodes | rosapi_msgs/srv/Nodes | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/publishers | rosapi_msgs/srv/Publishers | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/service_node | rosapi_msgs/srv/ServiceNode | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/service_providers | rosapi_msgs/srv/ServiceProviders | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/service_request_details | rosapi_msgs/srv/ServiceRequestDetails | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/service_response_details | rosapi_msgs/srv/ServiceResponseDetails | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/service_type | rosapi_msgs/srv/ServiceType | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/services | rosapi_msgs/srv/Services | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/services_for_type | rosapi_msgs/srv/ServicesForType | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/set_param | rosapi_msgs/srv/SetParam | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/subscribers | rosapi_msgs/srv/Subscribers | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/topic_type | rosapi_msgs/srv/TopicType | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/topics | rosapi_msgs/srv/Topics | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/topics_and_raw_types | rosapi_msgs/srv/TopicsAndRawTypes | /rosapi | no | no | off the shelf | part maker's document |
| /rosapi/topics_for_type | rosapi_msgs/srv/TopicsForType | /rosapi | no | no | off the shelf | part maker's document |
| /self_balancing/enter | std_srvs/srv/Trigger | /self_balancing | yes | no | custom (Hiwonder) | Hiwonder's code |
| /self_balancing/exit | std_srvs/srv/Trigger | /self_balancing | yes | no | custom (Hiwonder) | Hiwonder's code |
| /self_balancing/heartbeat | std_srvs/srv/SetBool | /self_balancing | yes | no | custom (Hiwonder) | Hiwonder's code |
| /self_balancing/init_finish | std_srvs/srv/Trigger | /self_balancing | no | no | custom (Hiwonder) | Hiwonder's code |
| /self_balancing/set_running | std_srvs/srv/SetBool | /self_balancing | yes | no | custom (Hiwonder) | Hiwonder's code |
| /set_pose | robot_localization/srv/SetPose | /ekf_filter_node | no | no | off the shelf | part maker's document |
| /toggle | robot_localization/srv/ToggleFilterProcessing | /ekf_filter_node | no | no | off the shelf | part maker's document |
| /track_and_grab/init_finish | std_srvs/srv/Trigger | /track_and_grab | no | no | custom (Hiwonder) | Hiwonder's code |
| /track_and_grab/set_color | interfaces/srv/SetString | /track_and_grab | yes | no | custom (Hiwonder) | Hiwonder's code |
| /track_and_grab/start | std_srvs/srv/Trigger | /track_and_grab | yes | no | custom (Hiwonder) | Hiwonder's code |
| /track_and_grab/stop | std_srvs/srv/Trigger | /track_and_grab | yes | no | custom (Hiwonder) | Hiwonder's code |
| /voice_control/get_offline_result | xf_mic_asr_offline_msgs/srv/GetOfflineResult | /voice_control | no | no | custom (Hiwonder) | Hiwonder's code |
| /voice_control_move/init_finish | std_srvs/srv/Trigger | /voice_control_move | no | no | custom (Hiwonder) | Hiwonder's code |
| /yolo/init_finish | std_srvs/srv/Trigger | /yolo | no | no | custom (Hiwonder) | Hiwonder's code |
| /yolo/start | std_srvs/srv/Trigger | /yolo | no | no | custom (Hiwonder) | Hiwonder's code |
| /yolo/stop | std_srvs/srv/Trigger | /yolo | no | no | custom (Hiwonder) | Hiwonder's code |
| /yolo_detect_demo/init_finish | std_srvs/srv/Trigger | /yolo_detect_demo | no | no | custom (Hiwonder) | Hiwonder's code |
| /yolo_detect_demo/start | std_srvs/srv/Trigger | /yolo_detect_demo | no | no | custom (Hiwonder) | Hiwonder's code |
| /yolo_detect_demo/stop | std_srvs/srv/Trigger | /yolo_detect_demo | no | no | custom (Hiwonder) | Hiwonder's code |
<!-- END GENERATED -->

</details>

### Services that every node has

ROS 2 gives a node six standard services for its parameters, the settings of a program: `describe_parameters`,
`get_parameters`, `get_parameter_types`, `list_parameters`, `set_parameters` and
`set_parameters_atomically`, each under the node's name. They make up 180 of the 261 services that
the robot listed on 2026-12-29. Use the `ros2 param` commands on
[parameters](ros2-parameters.md#reading-and-changing-a-parameter) instead of calling them. Some of the maker's programs also hold
helper nodes that only send. These offer the six services too but never answer
([which ones](../rebuild/ros-setup-processes.md#how-a-program-serves-its-nodes)).

How this is known: measured.

### Documentation of the public services

Not every service here is the maker's. For those that come from public software, look up the full description at its source:

| Services | Where they are described |
|---|---|
| `/rosapi/...` | [rosbridge_suite](../overview/references.md#robotwebtools-rosbridge-source) |
| `/set_pose`, `/enable` and `/toggle` of the position filter | [robot_localization](../overview/references.md#cra-robot-localization-source) |
| Services and actions in general | [ROS 2 Humble documentation](../overview/references.md#ros2-humble-documentation) |

### The list as the robot printed it

Three published readings show what existed on the examined robot:

- [ros-services.txt](../evidence/2026-12-29-computer-and-container/ros-services.txt): the 261
  services that `ros2 service list -t` printed on 2026-12-29, with their types.
- [ros-actions.txt](../evidence/2026-12-29-computer-and-container/ros-actions.txt): the three
  actions.
- [ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json): which node
  answers each service.

That reading was taken with the control board on USB power only, so the battery fed neither the board nor the
servos; the maker's programs were running as started at power-on.

**Next:** [ROS 2 message types](ros2-message-types.md) for the fields of the requests and replies, or
[control layers](control-layers.md#when-two-sources-command-at-once) for what happens when two programs command the robot at once.

## Open questions

Because no service or action was tried on the robot, the time to a reply is not known, and what happens on failure or cancel is only what the code
suggests. Try a call yourself before your program depends on it, with the robot on a stand if it can move.

<!-- BEGIN GENERATED unknowns files=data/api/services.yaml,data/api/actions.yaml -->
**Read it from the robot while it is switched on** (4)

- `data/api/services.yaml` ros-robot-controller-bus-servo-get-state, typical time s: seconds for the position of one servo and of all
- `data/api/services.yaml` arm-kinematics-set-pose-target, typical time s: seconds to the reply
- `data/api/services.yaml` awake-node-set-mic-type, persists: needs a six-microphone array: switch it off and on after the call
- `data/api/services.yaml` awake-node-set-wakeup-word, persists: needs a six-microphone array: switch it off and on after the call and say the new word
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Calling a service: needs, reply and failure:** measure the time to the reply for the services that only read or that change a setting.
- TODO(robot-on): **Calling a service: needs, reply and failure:** establish what a caller sees when the control board does not answer.
- TODO(saved-files): **Actions:** enter the actions that appear only when arm planning is started by hand, and the further actions of Nav2.
- TODO(robot-on): **Actions:** with the robot on a stand, ask each action to cancel and enter whether the motion goes on, as the code suggests.
- TODO(robot-on): **Calling a service: needs, reply and failure:** find out what happens when two programs call the same service at the same moment.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>33 places cited</summary>

  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions get_bus_servo_state and get_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_read_position and bus_servo_read_and_unpack (and the two functions called that do not exist)
  - src/driver/ros_robot_controller_msgs/msg/BusServoState.msg
  - src/app/app/common.py, class Heart
  - src/driver/controller/controller/move_controller.py, function set_pose1_callback
  - src/driver/controller/controller/step_controller.py, function set_build_in_pose
  - src/driver/controller/controller/build_in_pose.py
  - src/driver/controller/controller/init_pose.py, function get_node_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function get_bus_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_read_and_unpack
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function get_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function get_node_state
  - src/driver/servo_controller/servo_controller/controller_manager.py, function get_node_state
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_pose_target_srv
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_pose_target
  - src/driver/arm_kinematics/arm_kinematics/kinematics_control.py, function set_pose_target
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_joint_value_target_srv
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function get_current_pose_srv
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function get_servo_position
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function get_link_srv
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_link_srv
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function get_joint_range_srv
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_joint_range_srv
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function get_node_state
  - src/app/app/common.py, class ColorPicker
  - src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py, function follow_trajectory_callback
  - src/driver/servo_controller/config/servo_controller.yaml
  - src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py, function __init__
  - src/navigation/launch/include/navigation_base.launch.py
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py, class JointTrajectoryActionController

  </details>

- [Hiwonder's manual, chapter 6](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/6_ROS+OpenCV_Course.html) ([details](../overview/references.md#maker-manual-chapter-6)): page 43
- [Hiwonder's manual, chapter 8](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/8_Robotic_Arm_Vision_Applications.html) ([details](../overview/references.md#maker-manual-chapter-8)): page 14
- [Pull request 3 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/3) ([details](../overview/references.md#maker-code-pull-request-3)): (open, not merged)
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware)): address 0x08011838
- [ROS 2 Humble documentation](https://github.com/ros2/ros2_documentation/tree/humble) ([details](../overview/references.md#ros2-humble-documentation))
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source))
  - rclpy/rclpy/executors.py, class SingleThreadedExecutor (an error in a service's program is raised again and ends the node)
  - rclpy/rclpy/executors.py, class MultiThreadedExecutor
  - rclpy/rclpy/executors.py, class SingleThreadedExecutor
  - rclpy/rclpy/action/server.py, function default_cancel_callback
- [rosbridge_suite](https://github.com/RobotWebTools/rosbridge_suite) ([details](../overview/references.md#robotwebtools-rosbridge-source))

  <details>
  <summary>25 places cited</summary>

  - rosapi/scripts/rosapi_node, function get_topics
  - rosapi/scripts/rosapi_node, function get_interfaces
  - rosapi/scripts/rosapi_node, function get_topics_for_type
  - rosapi/scripts/rosapi_node, function get_topics_and_raw_types
  - rosapi/scripts/rosapi_node, function get_services
  - rosapi/scripts/rosapi_node, function get_services_for_type
  - rosapi/scripts/rosapi_node, function get_nodes
  - rosapi/scripts/rosapi_node, function get_node_details
  - rosapi/scripts/rosapi_node, function get_action_servers
  - rosapi/scripts/rosapi_node, function get_topic_type
  - rosapi/scripts/rosapi_node, function get_service_type
  - rosapi/scripts/rosapi_node, function get_publishers
  - rosapi/scripts/rosapi_node, function get_subscribers
  - rosapi/scripts/rosapi_node, function get_service_providers
  - rosapi/scripts/rosapi_node, function get_service_node
  - rosapi/scripts/rosapi_node, function get_message_details
  - rosapi/scripts/rosapi_node, function get_service_request_details
  - rosapi/scripts/rosapi_node, function get_service_response_details
  - rosapi/scripts/rosapi_node, function set_param
  - rosapi/scripts/rosapi_node, function get_param
  - rosapi/scripts/rosapi_node, function has_param
  - rosapi/scripts/rosapi_node, function delete_param
  - rosapi/scripts/rosapi_node, function get_param_names
  - rosapi/scripts/rosapi_node, function get_time
  - rosapi/scripts/rosapi_node, function get_ros_version

  </details>

- [robot_localization](https://github.com/cra-ros-pkg/robot_localization/tree/humble-devel) ([details](../overview/references.md#cra-robot-localization-source))
  - src/ros_filter.cpp, function setPoseSrvCallback
  - src/ros_filter.cpp, function enableFilterSrvCallback
  - src/ros_filter.cpp, function toggleFilterProcessingCallback
- [Nav2](https://github.com/ros-navigation/navigation2/tree/1.1.14) ([details](../overview/references.md#nav2-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
