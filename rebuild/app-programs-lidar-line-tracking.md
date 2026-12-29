<!--
title: "App programs: frame, lidar and balancing"
description: "How to write the frame of the app's modes, and the lidar and balancing modes -- services, replies, start, heartbeat, debug mode, every rule and constant, and tests."
part: rebuild
status: draft
order: 72
group: The robot programs
-->
# App programs: frame, lidar and balancing

The mode programs let the robot act on what its sensors report, without a person steering. Four of them share one way of being entered, watched and left, which this page calls the frame.
Each waits until a client, the phone app or a program of yours, enters its mode. Then it sends commands to the walking program and the servo program.

Here you write the frame and two modes. The lidar mode avoids, follows or faces the nearest thing; balancing tilts the body against a slope.
[Line following and object tracking](app-programs-line-and-object.md), which use the camera, have their own page. Only ROS, OpenCV and NumPy are ready-made.
Remember that all but balancing walk by velocity commands: if such a program fails, the robot walks on.

This page rests on the maker's code, read completely, as it is on the examined robot. No mode was run on the robot. For the tests the original lidar and balancing programs were run on a desk computer, with ROS replaced by lists and the clock set by hand. So the rules and numbers are complete, but how well a mode works on the floor is not known.
Read first: [shared libraries](maker-libraries.md) for the controller, the color picker and the heartbeat, and [walking](../api/walking.md) for what the commands do.

<!-- BEGIN GENERATED hazards id=app-mode-keeps-walking form=short -->
- HAZARD: A running app mode (line following and others) keeps the robot walking if the program or phone that started it disappears. ([full text](../api/maker-applications.md#start-and-leave-a-mode))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

The drawing shows which sensor reaches which program. Three programs move the legs through the walking program; only balancing goes past it.
Not drawn is what all four share: the client's calls, and the arm pose that each sends to the servo program.

```mermaid
flowchart TB
  L["lidar<br/>/scan"] --> A
  L --> F
  C["camera<br/>/depth_cam/rgb/image_raw"] --> F
  C --> O
  I["motion sensor<br/>/ros_robot_controller/imu_raw"] --> B
  A["/lidar_app"]
  F["/line_following"]
  O["/object_tracking"]
  B["/self_balancing"]
  A -->|"velocity, stance"| W["walking program<br/>/controller"]
  F -->|"velocity, stance"| W
  O -->|"velocity, stance, gait"| W
  W -->|"leg positions"| S["servo program<br/>/controller_manager"]
  B -->|"leg positions"| S
```

## How one scan becomes a motion

Each program is one ROS *node*, a running program with a name. A client calls its *services*, which are requests with a reply. Sensor readings and commands travel on *topics*, which are named channels ([ROS 2 basics](../api/ros2-basics.md#how-a-reading-reaches-your-program)).

Follow one scan, the distances that the lidar measures in one turn. A client calls the service `/lidar_app/enter`. The program sets its settings back and starts to listen to the topic `/scan`.
It puts the arm in its usual pose and has the legs take the standard stance. The client then calls `/lidar_app/set_running` with 2, which means follow.

From the next scan on, the program looks at the 90 degrees ahead and finds the nearest reading, say a person's leg at 0.5 m, 30 degrees to the left. It works out a turning rate of
0.18 rad/s toward it and a speed of 0.05 m/s, and sends both as one velocity to the walking program (`/controller`). It does so again for every scan, about ten times a second.
This ends when the client sends 0 or leaves the mode. It also ends when a client that has begun to send a *heartbeat*, a regular sign of life, stops renewing it.

The other modes have the same shape: enter, listen, work out one command for each message of the sensor, send it. This has three consequences:

- **A mode works at the pace of its sensor.** If the sensor falls silent, no new command comes, and the last one goes on.
- **No mode knows of another.** Two entered modes both send, so a client must leave one before it enters the next.
- **Ending the program does not end the walk.** Somebody must send a [stop](../api/walking.md#stop-the-robot) or a stance.

How this is known: Hiwonder's code (`lidar_controller.py` for the example).

## What you need

All four programs are Python and run in [the container](../software/container.md), the Docker container that holds ROS 2. The table names what they import. The lower five rows are parts of the maker's; the page named in each says how to make it.

| What | Version, or page that specifies it | Used for |
|---|---|---|
| Python, `rclpy` | 3.10.12, 3.3.13 | all four |
| `cv2` (OpenCV) | loads as 4.12.0 | line following, object tracking |
| `cv_bridge`, `numpy` | those of the container; NumPy is 1.24.4 | pictures and scans as arrays |
| `sdk`, `app.common` | [shared libraries](maker-libraries.md) | `PID`, `set_range`, `get_yaml_data`, `range_rgb`, `Heart`, `ColorPicker` |
| `controller.controller_client`, `controller.step_controller`, `controller.build_in_pose` | [commands](walking-program-commands.md) for the first two, [stances](walking-program-leg-geometry.md#the-built-in-stances) for the third | commands to the walking program; leg poses of balancing |
| `kinematics.kinematics_calculate` | [leg geometry](walking-program-leg-geometry.md#shifting-and-tilting-the-body) | tilting a stance |
| `servo_controller.bus_servo_control` | [servo program](servo-program.md#a-helper-for-other-programs) | arm pose |
| `interfaces`, `servo_controller_msgs` | [interface definitions](interface-definitions.md) | service and message types |

The original object tracking also imports `arm_kinematics` and `arm_kinematics_msgs`, and balancing SciPy. Neither uses them for anything, so leave them out.

How this is known: the versions are those of the examined robot, measured; the uses are Hiwonder's code.

## The frame all modes share

With these parts at hand, write the frame first, because a client meets nothing else. A program that keeps to this section behaves like an original mode from outside, whatever it does inside.

### Interfaces

A client drives every mode by the same service names. In the table `<mode>` stands for the node name of the program: `lidar_app` (program `lidar_controller`), `line_following`,
`object_tracking` or `self_balancing`.

| Service | Type | In |
|---|---|---|
| `/<mode>/enter`, `/<mode>/exit`, `/<mode>/init_finish` | `std_srvs/srv/Trigger` | all |
| `/<mode>/heartbeat` | `std_srvs/srv/SetBool` | all |
| `/<mode>/set_running` | `std_srvs/srv/SetBool`; for `lidar_app` `interfaces/srv/SetInt64` | all |
| `/lidar_app/set_param` | `interfaces/srv/SetFloat64List` | lidar |
| `/<mode>/set_color` | `interfaces/srv/SetString` | line, object |
| `/<mode>/set_target_color` | `interfaces/srv/SetPoint` (a `geometry_msgs/Point`; z is not used) | line, object |
| `/<mode>/get_target_color` | `std_srvs/srv/Trigger` | line, object |
| `/<mode>/set_threshold` | `interfaces/srv/SetFloat64` | line, object |

The exception among the common ones is `set_running` of the lidar program. It takes a number instead of true or false, and with it a client also chooses between three modes.

The topics are what a program hears and sends. "Queue" is the number of messages that may wait. "Reliable" and "best effort" are
[delivery settings](../api/ros2-basics.md#delivery-settings), which say whether a lost message is sent again.

| Topic | Type | Direction, queue | In |
|---|---|---|---|
| `/scan` | `sensor_msgs/msg/LaserScan` | listens, 1, best effort | lidar, line |
| `/depth_cam/rgb/image_raw` | `sensor_msgs/msg/Image` | listens, 1, reliable | line, object |
| `/ros_robot_controller/imu_raw` | `sensor_msgs/msg/Imu` | listens, 1, reliable | balancing |
| [`/controller/cmd_vel`](../api/walking.md#controllercmd_vel-topic) | `geometry_msgs/msg/Twist` | sends, 1, reliable | lidar, line, object |
| `/controller/traveling` | `kinematics_msgs/msg/Traveling` | sends, 1, reliable, through the helper node | lidar, line, object |
| `/servo_controller` | `servo_controller_msgs/msg/ServosPosition` | sends, 1, reliable | all |
| `/<mode>/image_result` | `sensor_msgs/msg/Image` | sends, 1, reliable | line, object |
| `/step_controller/cmd_param` | `interfaces/msg/CmdParam` | sends, 1, reliable | object |

The helper node is `ControllerClient`, a class of the maker's that sends commands to the walking program; [Start](#start) says when it is made.

Both tables show full names. The programs write some of them in [another form](ros-setup.md#how-the-makers-programs-write-names), which matters only if you start a mode in a name space. All four, object tracking included, write:

- `~/` and the last part for every service of their own and for `image_result`; only the heartbeat is written as node name and `heartbeat`, as in `lidar_app/heartbeat`;
- `servo_controller`, and in the helper node `controller/traveling`, without the first slash;
- every other topic with it.

### Two commands that every mode uses

Two commands bring the robot into a known posture: one for the arm, one for the legs. The *arm pose* is one `ServosPosition` message with `duration` 1.0 and `position_unit` `pulse`. It holds
six positions in [counts](servo-program.md#angles-and-counts), the servos' own unit, in this order:

| Servo | 24 | 23 | 22 | 21 | 20 | 19 |
|---|---|---|---|---|---|---|
| Position | 500 | 500 | 150 | 130 | 720 | 500 |

This is the arm's usual pose, and all four modes use the same one.

The *stance* is one `Traveling` message with `gait` -2, `time` 1.0 and `steps` 0. It ends a walk at once and brings the legs to [`DEFAULT_POSE`](walking-program-leg-geometry.md#the-built-in-stances),
the standard stance, in 1 s. The rest of the message holds the defaults of `ControllerClient`: `stride` 30, `height` 15, `direction` 0, `rotation` 0, `interrupt` true,
`relative_height` false.

Balancing sends no such message. It holds a `StepController`, the class that does the work inside the walking program, and asks this object for `DEFAULT_POSE` in 1 s.

### Start

At power-on `start_app.launch.py` starts the lidar, line following and balancing programs, among others; you start object tracking by hand. The package `app` and its launch files have [their own page](app-programs-launch-files.md).
Nothing moves when a program starts, except for balancing in [debug mode](#debug-mode); it only gets ready to be entered. Its steps are:

1. Start ROS and make the node.
2. Wait for the program that will carry out the commands. There is no time limit, and until it is there the mode offers none of its services.
   - Lidar, line and object make a `ControllerClient`. It is a second node named `controller_client`, and it waits for the service `/controller/set_pose_1`.
   - Balancing makes a `StepController`, then waits for the service `/controller_manager/init_finish`.
3. Make publishers and services. The service `init_finish` comes last, because its existence tells others that the program is ready.
4. Write the word `start` to the log.
5. Run all callbacks, the functions that answer calls and messages, in one thread (`rclpy.spin` of the mode's node). The helper node is not spun; it only sends.

No sensor is listened to before `enter`, except in balancing, which listens from the start.

The single thread decides what a client sees. A service call waits until the picture or scan in work is finished, and no two callbacks run at the
same time. In all but balancing the maker also guards the settings with a lock that the same thread may take twice; it matters only for a click in the [debug window](#debug-mode). The original puts
balancing's `enter` and `exit` into a reentrant callback group, which would let callbacks overlap. With one thread that changes nothing, so you may leave it out.

The call forms of the helpers are on the pages of their programs: [`set_servo_position`](servo-program.md#a-helper-for-other-programs),
[`ControllerClient`](walking-program-commands.md#the-class-controllerclient), [`StepController`](walking-program-commands.md#methods-of-stepcontroller) and [`PID`](maker-libraries.md#controller-sdkpid).

### Replies

Once ready, a program answers every call before the motion has ended. So a reply says that the call was taken, not that the robot has arrived. Copy the texts below if clients may read them.

| Call | `success` | `message` |
|---|---|---|
| `enter`, `exit`, `set_running`, `set_target_color`, `set_color`, `set_threshold` | true | the name of the service, for example `set_running` |
| `get_target_color`, color known | true | three whole numbers with commas and no spaces, `200,30,30` |
| `get_target_color`, no color | false | `get_target_color` |
| `heartbeat` | true | `start` |
| `init_finish` | true | empty |

The lidar program's `set_running` and `set_param` can also answer false; see [its services](#settings-and-services).

### Heartbeat, leaving and ending

The heartbeat is what ends a mode when its client disappears. Each program makes a [`Heart`](maker-libraries.md#heartbeat-of-a-mode-appcommonheart), the maker's class for this, with the service `<mode>/heartbeat` and a time of 5 s.
Nothing is watched until the first call with true. From then on each true renews the 5 s. When they run out, `Heart` calls the same function as the service `exit`, once. It does this also if the mode was never entered.

The call `exit` itself does not switch the watch off. If a client sends true and then calls `exit`, the stance is taken a second time 5 to 6 s after that last true. A client avoids this by sending `heartbeat` false at the end.

Nothing watches the program itself. When it ends, by Ctrl+C or because the launch ends, it sends nothing, and a walk under way goes on.
An error that is not caught, for example in a service or scan callback, also ends the program, and likewise without a stop. In your copy [end with a stop](app-programs-launch-files.md#end-a-program-with-a-stop).

What the programs write to the log at an entry, a call or a turn belongs to no interface, so word it as you like.

How this is known: Hiwonder's code (the four programs, `common.py`, `controller_client.py`). Names, types and `cmd_vel` publishers were measured for the three programs that run at power-on (`ros-graph.json`); object tracking is not among them.

## Lidar: avoid, follow and guard

The first mode inside the frame needs only distances. It looks at a sector ahead of the robot, never at the rest, and does one of three things. *Avoid* walks ahead and turns away
from obstacles. *Follow* keeps the nearest thing at a set distance. *Guard* turns toward it but does not walk.

Between scans the program remembers the mode number, three settings, the last turn, a time until which it rests, and two controllers.

### Settings and services

Three settings shape all three modes. `enter` and `exit` set them back, and `set_param` changes them:

| Setting | After `enter` or `exit` | Allowed in `set_param` | Meaning |
|---|---|---|---|
| threshold T | 0.6 m | 0.3 to 1.5, ends included | distance at which something counts |
| scan angle | 90 degrees | 0 to 90, ends included | full width of the sector, half to each side; for all three modes |
| speed V | 0.05 m/s | above 0, no upper limit | walking speed; the turning rates follow from it |

Before the first `enter` T is 0.3. Beware of V: it has no upper limit, and turning speeds up with it.

**`enter`** does this in order:

1. Set the mode number to 0, the settings to the table, the last turn to none and the rest time to 0. Clear both controllers.
2. Subscribe to `/scan`.
3. Send the arm pose, then the stance.

**`exit`** makes the same reset and sends the stance. The original goes on listening to `/scan` until the program ends, and does nothing with it. So `/lidar_app` still stands among the listeners of `/scan` after `exit`, unlike `/line_following`.

**`set_running`** takes 0 (off), 1 (avoid), 2 (follow) or 3 (guard), stores the number and answers true. With any other number it keeps the old one and answers false with
`Invalid running mode 7` (the number you sent). In both cases it sends the stance.

- It does not wait for the stance: a turn or walk command can follow with the next scan, about 0.1 s later.
- It leaves the settings, both controllers, the last turn and a rest under way as they are. So mode 1 chosen again during a rest stays silent until the rest ends.
- In [Hiwonder's public code](../overview/references.md#maker-code) it differs: it takes the stance only for 0, and also ends a rest under way.

**`set_param`** takes a list of three numbers: T in meters, the scan angle in degrees, V in m/s. It checks them in this order and stops at the first that is out of range. It stores the three only when all have passed, so a refused call changes nothing. No stance is sent. The reply is `success` false in every case, also when the values were taken; only `message` tells the outcome:

| Case | `message` |
|---|---|
| taken | empty |
| threshold out of range | `New threshold (1.60) is out of range (0.3 ~ 1.5)`, the value with two decimals |
| angle out of range | `New scan angle ({:.2f}) is out of range (0 ~ 90)`; the braces are really sent, by an oversight |
| speed 0 or below | `Invalid speed` |

A list that does not hold exactly three numbers ends the original program. Refuse it in yours, with `success` false and a text of your own such as `Three numbers are needed`. Never leave that text empty, because an empty one tells a client that the values were taken.

Two small angles are taken without a warning and switch something off. With 0 the sector holds no reading, so no mode sends anything. With 30 or less follow and guard never turn, because they turn only toward a thing more than 15 degrees to a side.

### The sector

Every mode begins by cutting the sector out of the scan. The drawing shows it with the settings after `enter`. The colored bands show what the follow mode does with a thing at that distance.

![The sector ahead of the robot from above: 45 degrees to each side, with arcs at 0.6, 0.3 and 0.2 m; follow walks ahead for a thing between the outer two arcs and back for one between the inner two](../images/app-programs-lidar-line-tracking/sector-ahead-of-the-robot.svg)

Let d be `angle_increment` of the scan in radians, the angle between two readings. Let r be the list `ranges` and s the scan angle in radians. Reading 0 is straight ahead and the numbers rise to the left.

1. The number of readings on each side is n = whole part of (s / 2 / d + 0.5), but at most the whole part of (45 degrees in radians / d).
2. Left side: r[0] to r[n - 1]. Right side: the last n readings, taken from the end backward. Something straight ahead counts as left.
3. Drop readings that are 0, not a number or infinite when you look for the nearest and when you count valid readings. They keep their place in the row, which matters for the bearing below.
4. "Nearest" is the smallest single reading that is left. There is no mean and no filter.

Two things follow. A thing nearer than 0.2 m is not seen, because `/scan` reports it as minus infinity. And a single false reading can start a turn, because nothing is averaged.

### Mode 1, avoid

Avoid walks ahead until a side is blocked, then turns on the spot for a fixed time without looking, and looks again. This program calls that time a rest, because it sends nothing while it lasts.

A scan is passed over while the rest runs, and also if either side has fewer than two valid readings; then nothing is sent. Otherwise compare the nearest reading of each side with T.
Let w = 4 V, so 0.2 rad/s at the start. A turn is a velocity with only `angular.z` set, w or -w. The rests are in seconds:

| Left | Right | Command | Then rest for | Last turn becomes |
|---|---|---|---|---|
| at most T | above T | turn right, -w; but +w if the last turn is "right side" or "both" | (pi / 2) / w / 4 | "left side" |
| at most T | at most T | turn left, +w | pi / w / 4 | "both" |
| above T | at most T | turn left, +w; but -w if the last turn is "left side" or "both" | (pi / 2) / w / 4 | "right side" |
| above T | above T | walk ahead at V | nothing | none |

The turn goes on during the rest, which is 1.96 s or 3.93 s at V = 0.05. The maker's notes mean 90 and 180 degrees; with the division by 4 the commanded turn is 22.5 and 45 degrees.

The last turn matters when an obstacle moves from one side to the other: the robot then keeps turning the same way. After "both" it has an odd effect. If only the right side is still blocked, the robot turns back to the right.

The original measures the rest with the clock of the day (`time.time()`), so a jump of that clock lengthens or ends a turn. A clock that cannot jump is better and looks the same from outside.

### Mode 2, follow

Follow turns toward the nearest thing and keeps it at the distance T / 2, which is 0.3 m at the start. It works without rests: every scan gives one velocity. At least one valid reading in the sector is needed; otherwise nothing is sent.

Let D be the nearest reading and b its bearing in radians, left positive. If several are equal, take the one farthest to the right. The original counts b = -s / 2 + d k, where k is the place of the reading, from 0, in the sector ordered from right to left.
All 2 n readings count for k, also the dropped ones, so b is the true bearing whatever gaps the scan has.

Two controllers turn the errors into a rate and a speed. Each is a [`PID`](maker-libraries.md#controller-sdkpid) object, which adds a share P of the error, a share I of its sum over time and a share D of its change.
Here nearly everything comes from P:

| Controller | P | I | D |
|---|---|---|---|
| turn | 0.35 | 0 | 0.00001 |
| distance | 0.35 | 0 | 0.000001 |

For each scan:

1. Turn: if D < T and b is more than 15 degrees to either side, update the turn controller with -b and limit its output to 10 V either way. That is 0.35 b. Otherwise the rate is 0 and the controller is cleared.
2. Distance: if D < T and D is more than 0.02 m from 0.2 m, update the distance controller with T / 2 - D and limit its output to V either way. That is 0.35 (D - T / 2).
   Otherwise the speed is 0 and the controller is cleared.
3. Set a turning rate below 0.05 rad/s and a speed below 0.012 m/s, in either direction, to 0.
4. Send both in one velocity. Turn them into Python floats first: with NumPy 2 the distance stays a 32-bit number, which a ROS message refuses (inferred). The robot has NumPy 1.24.4, where it works as it is.

So the robot walks backward when the thing is nearer than T / 2. The dead zone of step 2 is fixed at 0.2 m and does not move with T.

### Mode 3, guard

Guard is follow without the walking. At least two valid readings are needed. D, b and step 1 of follow are the same, and so is the limit of 0.05 rad/s. The speed is always 0.

Follow and guard also send a velocity of zero when nothing is within T or it lies ahead. By [the walking program](../api/walking.md) a zero velocity makes the robot step in place,
so it does not stand still while one of these modes runs.

How this is known: Hiwonder's code (`lidar_controller.py`). That a zero velocity steps in place is read from the walking program, not tried.

## Balancing

Balancing uses the motion sensor instead of the lidar, and it does not walk. While the body leans, part of gravity shows in the sensor's sideways and forward acceleration. The mode turns these two
numbers into two angles and moves all six feet so that the body tilts the other way.

It drives the legs through its own `StepController`, so the walking program knows nothing of the tilt. That class calls the maker's compiled library `kinematics.so`, which turns foot positions into servo positions; [leg geometry](walking-program-leg-geometry.md) says how to write it.

### Services of balancing

The mode has only the common services. They do this:

- **`enter`**: ask for `DEFAULT_POSE` in 1 s, then send the arm pose. The controllers are not cleared.
- **`exit`**: ask for `DEFAULT_POSE` in 1 s, then set running to false. In this order one more correction can go out after the stance and leave the body tilted, because the thread below works
  on its own (inferred). In yours set running to false first and let a correction in work finish.
- **`set_running`**: store the value. False leaves the body as tilted as it is. True without `enter` works too, and the legs then jump to the tilted standard stance in 0.02 s.

So a client should call `enter`, wait until the stance is taken, and only then call `set_running` with true.

### From an acceleration to six feet

The corrections do not run in the callbacks. Each motion sensor message goes into a store of two; if it is full, the oldest is thrown away. The store fills also while the mode is off.
A thread of its own, which runs from the start of the program, takes the messages out:

1. While not running, look again every 0.02 s.
2. While running, take the oldest message, and wait up to 1 s for one.
   - If none comes and the mode still runs, try again.
   - If none comes and the mode was switched off meanwhile, the thread ends. This is [a fault](#balancing-can-stop-for-good-after-the-motion-sensor-was-silent).
   - A message that does come is still worked out and sent, even if the mode was switched off while the thread waited.
3. Update two `PID` controllers with the raw accelerations a_x and a_y of the message in m/s2. The wanted value of both is 0. There is no filter, no use of the turning rates, no dead zone and no limit.
4. Take the two outputs as the angles A and B in radians and work out six new feet with the formulas below. Always begin from `DEFAULT_POSE`, the level stance, never from the last tilt.
5. Hand the feet to `set_pose_base(feet, 0.02)` of the `StepController`, which moves all 18 leg servos in 0.02 s and does not note the pose. If a foot cannot be reached, no leg gets a command for this message; log the error and go on with the next.

These are the gains of step 3:

| Controller | Input | P | I | D | Turns the feet about |
|---|---|---|---|---|---|
| A | `linear_acceleration.x` | 0.05 | 0.0005 | 0.00001 | the body's x axis (ahead) |
| B | `linear_acceleration.y` | 0.032 | 0.0005 | 0.00001 | the body's y axis (left) |

For step 4, each foot p = (x, y, z) in mm is first turned about x by A, then about the fixed y by B. The result is (x', y', z'):

```text
y1 = y cos A - z sin A        z1 = y sin A + z cos A
x' = x cos B + z1 sin B       y' = y1       z' = -x sin B + z1 cos B
```

In the original this is `kinematics_calculate.transform_euler(DEFAULT_POSE, (0, 0, 0), 'xyz', (A, B, 0), degrees=False)`.

### What the numbers do to the body

There is one correction for each message, about 44 a second. Three properties follow from the gains, and a copy must show them too.

**The mode does not level the body.** At rest it takes off about a third of a sideways slope (1 - 1 / (1 + 0.05 x 9.81)) and about a quarter of a slope from front to back (inferred).

**The first correction after a pause is a little off.** The sum of the I part is limited to 20 either way, which is 0.01 rad. It is not cleared on `enter`, and the time since the last update counts. So the first correction after a pause has this part at its limit unless the acceleration was near zero.

**The signs depend on the sensor's axes.** They hold if its x axis points to the robot's right and its y axis ahead, as [the motion sensor page](../hardware/imu.md#mounting-and-axes) states.
If the right side sinks, a_x is negative and A is positive; the right feet go down against the body and lift that side. If the nose sinks, a_y is negative and B is positive, and the front feet push down. Do not go by the names in the maker's code: it calls A pitch and B roll, the wrong way round.

How this is known: Hiwonder's code (`self_balancing.py`, `kinematics_calculate.py`, `step_controller.py`, `build_in_pose.py`). The foot formula was read from the machine code of the closed library `kinematics.so`. The rate
was measured on 2026-12-28. The signs were not tried on the robot.

## Debug mode

Each launch file of the four programs takes an argument `debug`, and three of the four programs change what they do when it is true. The lidar program has no such parameter.

**Balancing** begins by itself. It calls `enter` at the start and `set_running` with true 2 s later, so the robot moves without a client. The other services exist by then, but the node answers no call and takes no sensor message during these 2 s. `init_finish` comes only after them, so a program that waits for it goes on later.

**Line following and object tracking** show their pictures in a window named `image` and send none on `image_result`, although the topic still exists. A thread of its own does this. A store of two pictures links it to the callback; the oldest is thrown away. For each picture:

1. Wait for a picture, however long that takes. Without pictures, so before `enter` and after `exit`, the window takes no key and no click.
2. Turn it from red-green-blue into blue-green-red, because OpenCV's window expects that order, stretch it from 640 x 400 to 960 x 600, and show it with `imshow`. No `namedWindow` is called, so the first `imshow` makes the window in OpenCV's default way, as large as the picture.
3. With the first picture only, connect the mouse. Pressing the left button at (x, y), not letting it go (`EVENT_LBUTTONDOWN`), acts like `set_target_color` with (x / 960, y / 600).
4. Call `waitKey(1)`. If it reports a key, leave the loop and shut ROS down, which ends the program without a stop. A robot that walks then walks on.
5. With the first picture only, move the window to column 960, row 0 of the screen, and run `wmctrl -r image -b add,above`, which keeps it in front.

How this is known: Hiwonder's code.

## Check your copy

Test the decisions without a robot first: replace the publishers by lists and hand the callbacks made-up messages. A copy that gives these numbers decides like the original.

### Decisions of the lidar mode

Use a scan of 504 readings, `angle_increment` 0.0124666, all readings 2.0 m unless stated. Call `enter`, then `set_running` with the mode. The rows marked "next" follow the row above them without a new `enter`, after its rest.

Set by hand every clock that your copy reads. The original reads only `time.time()`, also in `Heart` and `PID`; if yours uses a clock that cannot jump for the rests or the heartbeat, set that one to the same time.
Let at least 0.1 s pass between `enter` and the first scan. Otherwise the D part of the turn controller, which divides by that time, can push a right copy out of the limits.

| Mode | Scan | Expected `linear.x`, `angular.z` |
|---|---|---|
| 1 | nothing near | 0.05, 0 |
| 1 | 0.4 m at 20 degrees left | 0, -0.2; silent for 1.963 s |
| 1, next | 0.4 m at 20 degrees right | 0, -0.2; silent for 1.963 s |
| 1, next | the same again | 0, +0.2 |
| 1 | 0.4 m on both sides | 0, +0.2; silent for 3.927 s |
| 1 | 0.3 m at 50 degrees | 0.05, 0 |
| 1, 2, 3 | all readings not a number | nothing |
| 2 | 0.5 m ahead | 0.05, 0 |
| 2 | 0.5 m at 30 degrees left | 0.05, +0.183 (within 0.005) |
| 2 | 0.4 m ahead | 0.035, 0 |
| 2 | 0.34 m ahead | 0.014, 0 |
| 2 | 0.31 m or 0.21 m ahead | 0, 0 |
| 2 | 0.25 m ahead | -0.0175, 0 |
| 2 | 0.8 m at 30 degrees left | 0, 0 |
| 3 | 0.5 m at 30 degrees right | 0, -0.183 (within 0.005) |
| 3 | one valid reading | nothing |
| 2 | 0.5 m at 30 degrees left and the same at 30 degrees right | 0.05, -0.183 (within 0.005): of equals the one farthest to the right |
| 1, 2, 3 | after `set_param` with [0.6, 0, 0.05]: 0.4 m ahead | nothing |
| 2 | after `set_param` with [0.6, 30, 0.05]: 0.5 m at 14 degrees left, 0.4 m at 15 degrees right | 0.035, 0 |
| 2 | 0.5 m at 30 degrees left (reading 42, counted from 0); readings 5 to 24 not a number, readings 444 to 463 zero | 0.05, +0.183; a copy that leaves dropped readings out of k gives 0 for the turn |

Then test the services:

- `set_param` with [0.3, 0, 0.1] must be taken. With [1.6, 45, 0.1], [0.5, 91, 0.1] and [0.5, 45, 0] it must be refused, each with its text.
- The values must act. After `enter`, `set_param` with [1.0, 90, 0.1] and mode 2, a thing 0.8 m away at 30 degrees left gives 0.1, +0.183. With [0.6, 40, 0.05] a thing 0.5 m away at 30 degrees left gives 0, 0, because it is outside the sector.
- After `enter`, `set_param` with [1.0, 91, 0.1] must be refused and leave the threshold at 0.6: in mode 2 a thing 0.8 m ahead then gives 0, 0.
- `set_running` with 7 must answer false, keep the mode and send a stance.
- In a rest of mode 1, `set_running` with 1 must send a stance, and the next scan must bring nothing. After `enter` and `set_running` with 1 in the same rest, the next scan must bring a velocity.
- After `heartbeat` with true and then `exit`, one more stance must come at the first tick of the 1 s timer that is more than 5 s after the heartbeat, and no further one.
- With two entries and one scan in mode 2, one velocity must go out; the original sends two, which is [a fault](#each-entry-into-the-lidar-mode-adds-one-more-listener).

### Feet of the balancing mode

This table tests the gains, the signs and the foot formula together. Start the program anew for each row, because the sum of the I part carries over, and hand it the first message at least 40 s after its start.
Feet 1 to 6 are left front, middle, rear, then right rear, middle, front; two of them are enough to compare:

| a_x, a_y in m/s2 | A, B in rad | Left front foot in mm | Right front foot in mm |
|---|---|---|---|
| 0, 0 | 0, 0 | 163.6, 140.8, -70.0 | 163.6, -140.8, -70.0 |
| 0.5, -1.0 | -0.0350, 0.0420 | 160.3, 138.3, -81.7 | 160.7, -143.2, -71.8 |
| -1.7, 0 | 0.0950, 0 | 163.6, 146.8, -56.3 | 163.6, -133.5, -83.0 |
| 0, -1.7 | 0, 0.0644 | 158.8, 140.8, -80.4 | 158.8, -140.8, -80.4 |

### Balancing on the robot

The sensor's axes can only be tested on the robot, and this test was not tried. The danger is a fall: with a wrong sign the body tilts with the slope instead of against it. So do it with two people: one tilts the board, the other keeps a hand ready beside the body all the time and has the call of `exit` typed ready. If the robot begins to fall, catch the body and not a leg.

1. Put the robot on a board on the floor.
2. Call `enter` and wait 2 s, until it stands.
3. Call `set_running` with true.
4. Tilt the board slowly by about 5 degrees. The body must turn against the slope, not with it.
5. Call `exit` at once if it turns with the slope, and otherwise when you are done.

How this is known: the original `lidar_controller.py` and `self_balancing.py` gave these numbers and texts on 2026-12-29 on a desk computer, with stand-ins for ROS and a clock set by hand. For balancing the turn of the feet came from SciPy, because the closed library `kinematics.so` does not run there. The remark on two entries follows from the code. Nothing was run on the robot.

## What a rebuild should not copy

The tables above show the original, faults included. No other program depends on these two:

<!-- BEGIN GENERATED problems page=rebuild/app-programs-lidar-line-tracking.md -->
### Balancing can stop for good after the motion sensor was silent

- **Affects:** `/self_balancing`
- **What you see:** After balancing was switched off while the motion sensor sent nothing, switching it on again does nothing.
- **Why:** The working thread ends if no message comes for 1 second and the mode was switched off in that second. Nothing starts it again.
- **What to do:** Start the program again. In your own copy go back to waiting instead of ending the thread.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/self_balancing.py, function main

### Each entry into the lidar mode adds one more listener

- **Affects:** `/lidar_app/enter`
- **What you see:** After the mode was entered several times each scan is handled several times, so commands repeat and the computer works more. Leaving the mode does not end it.
- **Why:** `enter` subscribes to the scan each time, and `exit` never unsubscribes.
- **What to do:** Start the program again after many entries. In your own copy subscribe once.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/lidar_controller.py, functions enter_srv_callback and exit_srv_callback
<!-- END GENERATED -->

Two more repairs are worth making:

- **The reply of `set_param`.** Answer true when the values were taken; the original [reports failure](../api/maker-applications.md#setting-the-lidar-mode-parameters-reports-failure-and-can-end-the-mode).
- **The missing stop.** Send one (`Traveling` with `gait` 0 and `time` 1.0) when the program ends or the sensor falls silent. The original has no time for silence; about 1 s, ten scans, is a suggestion of this page.
  Count as silence also scans that come but hold too few valid readings for the mode, because the original sends nothing for them and walks on. A scan that is passed over during a rest is not silence.
  Send the stop only after a velocity of your own, so that you do not end somebody else's walk. At the program's end it needs [some care](app-programs-launch-files.md#end-a-program-with-a-stop), because ROS shuts down first.

These repairs change nothing in the tables except the `success` of a `set_param` that was taken. A client that goes by the empty `message` notices no difference.

## What it must copy to stay compatible

Clients and the other programs rely on the following, so keep it exactly:

- All names and types of the services, the node names, and the meaning of the four mode numbers.
- `init_finish` as the last service, and services that answer before the motion ends.
- The heartbeat: off until the first true, then 5 s, and the same end as `exit`.
- An empty `message` as the sign that `set_param` took the values, as long as clients have to work with original robots too.

**Next:** [line following and object tracking](app-programs-line-and-object.md), then
[ball kicking and hand signs](app-programs-kick-gestures-actions.md); all of them are entered and left as above.

## Open questions

The programs are determined; how they behave on the floor is not known, because no mode was run.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Check your copy:** with the robot on a stand (its legs will walk in the air), enter each original mode, feed the made-up messages of the tables with the real sensor's program stopped, and record `/controller/cmd_vel`, or the leg positions for balancing; enter any row that differs.
- TODO(robot-on): **Balancing:** by the steps under "Balancing on the robot", with a second person ready to catch the body, tilt by 5 degrees sideways and then forward, and enter which way the body turns and how much of the slope is left.
- TODO(robot-on): **Mode 1, avoid:** after the stop and `exit` have worked on a stand, on a free floor away from edges and with somebody beside the robot, measure how far the robot turns in one rest of 1.96 s and of 3.93 s.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/app/app/common.py, class Heart
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
