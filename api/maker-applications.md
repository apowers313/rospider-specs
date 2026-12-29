<!--
title: Maker applications
description: "Which ready-made programs the maker supplies -- phone app modes, PC program, gamepad and keyboard, examples, mapping, navigation, voice, AI and desktop tools -- and how each is started and left."
part: api
status: draft
order: 9
group: Use the robot
-->
# Maker applications

The maker's applications let the robot follow a line, kick a ball, make a map or obey spoken orders before you have written a program.
They come with the robot: the modes behind the phone app, about forty examples, mapping and navigation, voice and AI programs,
and tools with a window. They stand where a program of yours would stand, above the maker's walking and servo programs, and send those the same
commands. So most of them move the robot, many as soon as they start. Remember one consequence: when such a program loses its target, its
client or its connection, the walk that it began can go on.

This page rests on the maker's code and manual and on the phone and PC programs themselves, all read. None of these programs was run for it; only
the names of the services and files were measured on the examined robot. Read first: [control layers](control-layers.md), and
[how to get a shell in the container](ros2-basics.md#get-a-shell), the Docker container in which ROS 2 runs.

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

## How a ready-made program moves the robot

In the drawing, find the boxes with rounded ends: an order begins there and runs down to the servos. Some programs wait since power-on and only need to be told to act.
Others run only when you start them. Two tools with a window go past ROS 2, straight to the control board.

```mermaid
flowchart TB
  remote(["Phone app, or a<br/>program of yours"]) -- "enter, run, exit" --> wait["Started at power-on:<br/>app modes, dances,<br/>gamepad program"]
  you(["You, with<br/>ros2 launch"]) -- "starts" --> more["Examples, mapping,<br/>navigation, voice and AI"]
  remote -- "walks" --> walk["Walking program<br/>/controller"]
  pc(["PC program"]) -- "walks" --> walk
  wait -- "walks" --> walk
  more -- "walks" --> walk
  walk -- "leg positions" --> servo["Servo program<br/>/controller_manager"]
  wait -- "arm poses" --> servo
  more -- "arm poses" --> servo
  servo --> driver["Board driver<br/>/ros_robot_controller"]
  driver -- "serial link" --> board["Control board<br/>and servos"]
  tools(["Motion editor,<br/>servo_tool"]) -- "serial link" --> board
```

Follow the mode that walks along a line. At every start of the robot its program, the node `/line_following`, starts too, and waits. A node is a
running [ROS 2](ros2-basics.md) program; a service is a request to one, with a reply. When the phone app or you call the service `/line_following/enter`, the program puts the arm in a pose
and begins to listen to the camera and to the lidar, the scanner that measures distances around the robot. Another call picks the color of the line from a point of the picture.

Then `/line_following/set_running` with `true` lets it act. From now on each camera picture that shows the line gives one command: a velocity on the topic `/controller/cmd_vel`.
A topic is a named channel for messages. The walking program (`/controller`) turns the velocity into positions of the 18 leg joints. The servo program (`/controller_manager`) limits them, and
the board driver (`/ros_robot_controller`) sends them to the control board, which tells the servos. `/line_following/exit` ends the
mode, and the robot takes its standard stance, the usual way it stands.

An example comes in another way. No program waits for your call, so you start it with a launch file, a file that starts several programs at once. Nearly
every such file also starts the walking and servo programs. That is why you must stop the robot's own first, or two copies command the same legs.

This has three consequences:

- **The way in decides the preparation.** For a mode the robot's programs must run; for nearly every example they must be stopped.
- **No program owns the robot.** Two entered modes both send walking commands, and [nothing decides between them](control-layers.md#when-two-sources-command-at-once).
- **Ending a program does not end its walk.** Many walk by velocity, and the last velocity holds until a [stop](walking.md#stop-the-robot).

How this is known: [Hiwonder's code](../overview/references.md#maker-code) and the robot's own copy of it (`line_following.py`); not tried.

## Which program to use

So before you start anything, you need to know which way in it takes. Find what you want on the left. The last column says what must happen first to the
[robot's own programs](../software/operations.md#stop-the-robots-programs), those that start at power-on.

| You want to | Use | It begins with | The robot's own programs |
|---|---|---|---|
| Drive by hand | [phone app](#phone-app-modes), [PC program](#the-pc-program), [gamepad or keyboard](#gamepad-and-keyboard-control) | the app, the program or the pad; for the keyboard `ros2 launch` | keep running |
| Let it act by itself, from a phone or your program | a [mode](#start-and-leave-a-mode) | the mode's `enter` service | keep running |
| Make a map, or walk to a place on it | [mapping and navigation](#mapping-and-navigation) | `ros2 launch`, or an icon on the desktop | stop them; the icons do it themselves |
| See or teach one ability | an [example](#examples) | `ros2 launch` | stop them |
| Give spoken orders | [voice and AI programs](#voice-and-ai-programs) | `ros2 launch` | stop them |
| Make motions, set up servos, tune colors | [desktop tools](#desktop-tools) | an icon, or `python3` in the container | keep running |
| Wave, dance or take a stance | [stored motions](stored-motions.md) | one message with a name | keep running |

Programs that you stopped do not come back when the example ends; [start them again](../software/operations.md#start-the-robots-programs-again).
What the robot starts by itself at power-on is on [start-up](../software/startup.md), and every launch file is on [ROS 2 launch files](ros2-launch-files.md).

How this is known: Hiwonder's code and manual.

## Start and leave a mode

Of all these, a mode is the easiest to use from a program of your own, because it is already running and answers to services.
Five modes share one pattern of calls: `lidar_app`, `line_following`, `hand_gesture`, `intelligent_kick` and `self_balancing`. The program `hand_trajectory`, which recognizes the hand signs for
`hand_gesture`, has nearly the same. Put the name in place of `<mode>`:

| Service | What it is for |
|---|---|
| `/<mode>/enter` | begin the mode |
| `/<mode>/set_running` | let it act (`true`), or pause it (`false`); `lidar_app` takes a number instead: 1 avoid, 2 follow, 3 guard, 0 off; `hand_trajectory` has `start` and `stop` instead |
| `/<mode>/heartbeat` | tells the mode that its client is still there; not on `hand_trajectory` |
| `/<mode>/exit` | leave the mode |

The drawing shows what these calls do. The way back without `exit` exists only after a first heartbeat.

```mermaid
stateDiagram-v2
  direction TB
  Waiting: Waiting since power-on
  Entered: Entered, arm in its pose
  Acting: Acting on its own
  [*] --> Waiting
  Waiting --> Entered: enter
  Entered --> Acting: set_running true
  Acting --> Entered: set_running false
  Entered --> Waiting: exit, or 5 s without heartbeat
  Acting --> Waiting: exit, or 5 s without heartbeat
```

**Entering a mode can move the robot at once,** even before it is told to run. Every mode except `hand_trajectory` puts the arm in a pose, and most also
put the legs in the standard stance. Leaving makes most of them take that stance too. So put the robot on the floor, give it room, and stay beside it.

The greater danger comes when the caller is gone. The phone app sends the heartbeat about every 2 seconds, so a mode begun from the phone should end by itself if the phone disappears (inferred).
A mode that you begin by hand has no such limit until you send the first heartbeat:

<!-- BEGIN GENERATED hazards id=app-mode-keeps-walking -->
- HAZARD: **A phone app mode can go on walking without its client.** Do not start an app mode through its `enter` and `set_running` services and then leave it without a client that watches it. The time limit of 5 seconds that ends a mode is off until the first `heartbeat` call with `true`. Line following sends no stop either when it loses the line or when the lidar sees something nearer than 0.4 m; it only stops sending new velocities, and the last one goes on. The same follows from a key pressed in its picture window during a walk: the program ends without a stop. In the hand gesture mode a second hand movement during a walk ends the timer that would have stopped the first. In the ball kicking mode one more velocity can follow the stop of `set_running` with `false`, and the `exit` after it is what ends that walk. Call the mode's `heartbeat` service with `true` at least every 2 seconds from the start, so that the mode ends by itself about 5 seconds after your program stops, and call `set_running` with `false` (`/lidar_app/set_running` takes a number instead, 0 for off) and then `exit` when you are done. `/hand_trajectory` has neither `heartbeat` nor `set_running`. To recover: Call the mode's `exit` service, then publish a `Traveling` message on `/controller/traveling` with `gait` -2 and `time` 1.0. Read from the code; not tried on the robot. That the last velocity goes on follows from the walking program, see the hazard on velocity commands. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

The commands below take `line_following` once through the drawing, with the robot's own programs running. Go through them first with the robot on a stand and its feet clear, and type the [stop](walking.md#stop-the-robot) into another shell before you call `set_running`. The point `x: 0.5, y: 0.8` is in the middle and four fifths down the picture. Give them in
[a shell in the container](ros2-basics.md#get-a-shell) (not tried on the robot), and send the heartbeat from a program or a second shell, because it must come again every 2 seconds:

```sh
ros2 service call /line_following/enter std_srvs/srv/Trigger
ros2 service call /line_following/heartbeat std_srvs/srv/SetBool "{data: true}"     # again every 2 seconds
ros2 service call /line_following/set_target_color interfaces/srv/SetPoint "{data: {x: 0.5, y: 0.8}}"
ros2 service call /line_following/set_running std_srvs/srv/SetBool "{data: true}"   # it walks now
ros2 service call /line_following/set_running std_srvs/srv/SetBool "{data: false}"
ros2 service call /line_following/exit std_srvs/srv/Trigger
```

By the code you should see the arm move after `enter`, and the legs walk after `set_running` with `true`. The replies prove little: they say success before the motion
has ended, and also when no color was chosen. Ask `/line_following/get_target_color` whether a color was taken.

Do not count on `line_following` to stop at an obstacle or at the end of the line, as the hazard above says. `lidar_app` has a gap of the same kind: it sends nothing while the lidar has
no valid reading in the sector ahead (avoid: fewer than two on either side), so the last velocity holds there too (inferred).

**Entering one mode does not leave another,** and no topic tells which mode is active. So leave one before you enter the next.

The manual starts a mode in another way: with its own launch file and `debug:=true`, which opens a window in which you click the color. Then stop the
[robot's programs](../software/operations.md#stop-the-robots-programs) first, because they hold the same names. Two traps come with it:

- A key pressed in the window of `line_following` or `object_tracking` ends the program without a stop, so a robot that walks goes on walking.
- `self_balancing` started with `debug:=true` takes a stance and begins to balance after about 2 seconds, without any call.

All services, each with what it does and what it needs first, are under [reference](#services-of-the-modes). How each mode decides, with every number, is on the
rebuild pages for [lidar and balancing](../rebuild/app-programs-lidar-line-tracking.md),
[line following and object tracking](../rebuild/app-programs-line-and-object.md),
[ball kicking and hand signs](../rebuild/app-programs-kick-gestures-actions.md) and [dances](../rebuild/app-programs-dances.md).

How this is known: the names are measured (`evidence/2026-12-29-computer-and-container/ros-services.txt`). What the modes do is read in the robot's own files in the
container folder `/home/ubuntu/ros2_ws/src/app/app` (`line_following.py`, `lidar_controller.py` and others); not tried. The phone app's heartbeat is read in
[its program](../rebuild/phone-app-and-pc-program.md#what-the-apps-dances-and-modes-send).

## Phone app modes

The phone app, WonderNex, is the maker's own client for these modes: its screens make the calls that you have just seen. It also starts three dances and drives the robot by hand.
This table tells what each mode and the dances do and how they are begun. Their programs all run since power-on, and all of them move the robot.

<!-- BEGIN GENERATED table file=data/api/applications.yaml columns=name,purpose,enter where=kind:phone-app-mode -->
| Name | Purpose | How to enter |
|---|---|---|
| Lidar (lidar_app) | Avoids obstacles, follows the nearest thing, or turns toward it (guard). | /lidar_app/enter, then /lidar_app/set_running with 1 (avoid), 2 (follow) or 3 (guard) |
| Line Following (line_following) | Walks along a line of a color that you pick in the picture. It is no protection against obstacles or drops: when the lidar sees something nearer than 0.4 m, or the line is lost, it only stops sending velocities, and by the code the robot walks on with the last one. | /line_following/enter, then /line_following/set_target_color or set_color, then /line_following/set_running with true |
| Auto Shooting (intelligent_kick) | Looks for a ball of a color that you pick in the picture, walks to it and kicks it. | /intelligent_kick/enter, then /intelligent_kick/set_target_color or set_color, then /intelligent_kick/set_running with true |
| Gesture Control (hand_gesture) | Hand signs start stored motions: rock attack, OK wave, two (V sign) yes, thumbs_up twist_l. A hand moved across the picture makes the robot walk that way. | /hand_gesture/enter, then /hand_gesture/set_running with true |
| Robot Performance: balancing (self_balancing) | Keeps tilting the body against the tilt that the motion sensor measures. | /self_balancing/enter, then /self_balancing/set_running with true |
| Robot Performance: dances (dance_1, dance_2, dance_3) | Performs one of three dances. | Publish the name of the dance on /controller/run_actionset |

- **Lidar (lidar_app):** The manual's names for the three are obstacle avoidance, following and guarding.
- **Auto Shooting (intelligent_kick):** In the code it is named intelligent_kick.
- **Gesture Control (hand_gesture):** The example hand_gesture is another program with other signs.
- **Robot Performance: dances (dance_1, dance_2, dance_3):** It needs no enter request and has no heartbeat.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

The dances are the exception: they are played by name like a [stored motion](stored-motions.md), so nothing has to be entered or left.

If the robot does something that you did not expect while the app is open, look up the screen here to see what it sends. "M" stands for `enter`, `set_running`, `heartbeat` and `exit`
of the mode. Everything in the third column travels over the [bridge for web clients](network-services.md#the-phone-apps-use-of-these-services), a program that passes messages between a network and ROS 2:

| Screen | Mode | It sends | Pictures it shows | Manual, chapter 1 |
|---|---|---|---|---|
| Robot Control | none | topics `/controller/traveling`, `/controller/pose_transform_euler`, `/controller/run_actionset`, `/servo_controller` | `/depth_cam/rgb/image_raw` | section 1.3.4.3 |
| Robot Performance | `self_balancing` | M; topic `/controller/run_actionset` for the three dances | none | section 1.3.4.4 |
| Lidar | `lidar_app` | M; `/lidar_app/set_param` | `/depth_cam/rgb/image_raw` | section 1.3.4.5 |
| Line Following | `line_following` | M; `set_target_color`, `get_target_color`, `set_threshold` | `/line_following/image_result` | section 1.3.4.6 |
| Auto Shooting | `intelligent_kick` | M; the same three | `/intelligent_kick/image_result` | section 1.3.4.7 |
| Gesture Control | `hand_gesture` | M | `/hand_trajectory/image_result` | section 1.3.4.8 |

The first screen, Robot Control, drives the robot by hand and needs the most care. While you hold its joystick it walks without a step count (`steps` 0), until the app
tells it to stop. If the phone loses the network in that moment, the robot walks on, because no heartbeat guards this screen. Leaving the screen moves the robot too: it takes the standard stance and the arm goes to its rest pose.

You can add a motion of your own to the app's list. The manual says to type the file name with its ending, `clap.d6a`. The robot adds the ending itself, so `clap` should be
right (inferred).

On 2026-12-29 the app had version 1.1.3 for [Android](../overview/references.md#maker-android-app) and 1.1.2 in the
[iPhone store](../overview/references.md#maker-iphone-app). The manual's chapter 1 calls it WonderAi. It also holds screens and names for a light ring, head servos and augmented reality.
They belong to other robots of the maker, and this one has nothing behind them.

How this is known: inferred, from the program of the Android app, read and not run; the sections are those of the
[manual, chapter 1](../overview/references.md#maker-manual-chapter-1). That all these topics and services exist on the robot is measured. What the modes do is Hiwonder's code.

## The PC program

A Windows computer can drive the robot too, over the same [bridge](network-services.md#bridge-for-web-clients) as the phone app.
The program, [RoSpider Terminal](../overview/references.md#maker-pc-program) 1.0.0, is in Chinese only. It walks the robot and tilts its body; it has no
camera picture, arm or stored motions. The manual warns against using it together with the phone app.

**Move its height slider before any other posture slider.** The program starts with a height of 0 in its memory although the slider shows another number, and
sends it with the first posture:

<!-- BEGIN GENERATED hazards id=body-height-is-absolute form=short -->
- HAZARD: A message on `/controller/set_pose_euler` whose height is left at 0 lowers the body onto the floor. ([full text](walking.md#put-the-body-in-a-posture))
<!-- END GENERATED -->

Because its labels are Chinese, this table says what the controls send:

| Control | What it sends |
|---|---|
| The letters on the buttons (W, S: ahead, back; Z, C: left, right; A, D: turn; X: step on the spot) | `/controller/traveling` with `steps` 0; the keys of the keyboard do nothing |
| Letting a button go | `/controller/traveling` with `gait` -1: the robot takes the higher stance `SLAM_POSE` in 2 seconds |
| Sliders for tilt, height and shift | `/controller/set_pose_euler`, always with all six values |

The first row is a walk without end, as in the phone app, so here too the robot walks on if the connection breaks (inferred).

How this is known: inferred, from the program itself, read and not run. The manual describes it in the
[motion control course](../overview/references.md#maker-manual-chapter-2) section 2.14.

## Gamepad and keyboard control

Two more ways to drive need no phone. The gamepad works as soon as the robot has started, so
[touching it moves the robot](using-display-and-controls.md#gamepad); what each control does is described there.

The keyboard program runs beside the robot's own programs. It opens a window of its own (`xterm`), so start it on the robot's desktop, in the container (not tried on the robot):

```sh
ros2 launch peripherals teleop_key_control.launch.py
```

**The robot moves as soon as it starts:** it takes the stance `DEFAULT_POSE_M`, 25 mm higher than the standard one. Then W and S walk ahead and back at 0.04 m/s, and
A and D turn at 0.2 rad/s, while the key is held.

**When you let go or quit it, it sends a velocity of zero, which does not stop the legs.** Use the [stop](walking.md#stop-the-robot) then.

If you cannot decide between phone, PC, gamepad and keyboard, the folded table sets them side by side. The remarks under it also tell what single buttons do.

<details>
<summary>The ways to drive by hand: purpose, how each is begun and left, and remarks</summary>

<!-- BEGIN GENERATED table file=data/api/applications.yaml columns=name,purpose,enter,leave where=kind:remote-control -->
| Name | Purpose | How to enter | How to leave |
|---|---|---|---|
| WonderNex (phone app) | Drives the robot, starts its modes and stored motions, and shows the camera picture, from a phone or tablet. | Install it, join the robot's network, choose the robot in the app | Leave the screen; the robot then takes its standard pose, legs and arm |
| Robot Control (screen of the phone app) | A joystick for walking, buttons for turning, body height and tilt, sliders for the six arm servos, and four stored motions: wave, kick, stepping, attack. | Open the screen in the app | Leave the screen |
| RoSpider Terminal (PC program) | Drives the robot and sets its body height and tilt from a Windows computer. | Install it, join the robot's network, type the robot's address, connect | Close it |
| Gamepad control (joystick_control) | Drives the robot, sets the pace and the step height, tilts the body, and moves the arm in a second mode. | Always on after a normal start. START takes the standard pose; SELECT held and START pressed changes between walking and arm mode | It runs as long as the robot's programs run |
| Keyboard control (teleop_key_control) | Walks the robot from a terminal: w ahead, s back, a turn left, d turn right. | In the container: `ros2 launch peripherals teleop_key_control.launch.py` | Ctrl+C in its window stops the driving; a second Ctrl+C ends the program |

- **WonderNex (phone app):** Read from the program file of version 1.1.3 for Android; the app was not used on the examined robot. It never subscribes to a topic. The manual calls it WonderAi in chapter 1 and WonderNex in chapter 2. Leaving the screen Robot Control sends the standard pose, so the robot moves then.
- **Robot Control (screen of the phone app):** The joystick sends walking commands with 0 steps, so the robot walks until the app sends the stop. The app sends a motion's name as you typed it and the robot adds the ending .d6a, so type a motion of your own without the ending; the manual shows it with the ending.
- **RoSpider Terminal (PC program):** Its window is in Chinese only; it shows no picture and does not move the arm. Its first message about the body's posture can ask for a height of 0; move the slider for the body height first (read in its code; see the hazards about /controller/set_pose_euler). The manual advises against using it and the phone app at the same time. Not used on the examined robot.
- **Gamepad control (joystick_control):** In walking mode L1 and L2 make a step quicker or slower, R1 and R2 make it higher or lower. After the start of the robot's programs, and until START is pressed, each of these four also makes the robot step on the spot; the same holds again once a stick was moved. START ends it (read in the code, not tried). In arm mode the buttons move one arm servo each by 10 counts at a time. One beep means walking mode or standard pose, two beeps arm mode.
- **Keyboard control (teleop_key_control):** When it starts, the robot takes the stance DEFAULT_POSE_M. When no key is pressed for 0.1 s it sends a velocity of 0.
<!-- END GENERATED -->

</details>

How this is known: Hiwonder's code; for the keyboard the robot's own file `teleop_key_control.py`. Not tried.

## Mapping and navigation

Driving by hand is also how you make a map: the robot records what its lidar sees while you walk it around, and later finds its way on that map. In
these steps you make a floor map, save it, and send the robot to a place. None of this has been run on the examined robot.

1. [Stop the robot's programs](../software/operations.md#stop-the-robots-programs), because the mapping and navigation launch files start their own. Then put the robot on the floor, with
   room to walk.
2. In [a shell in the container](ros2-basics.md#get-a-shell), start the mapping with `ros2 launch slam slam.launch.py`. The legs [take another stance](ros2-launch-files.md) at once.
3. Walk the robot around with the keyboard program or the gamepad.
4. Save the map from a second shell. It becomes two files in `/home/ubuntu/ros2_ws/src/slam/maps`. That folder already holds maps of the maker, among them `map_01`,
   so take another name:

   ```sh
   cd ~/ros2_ws/src/slam/maps && ros2 run nav2_map_server map_saver_cli -f "my_map" --ros-args -p map_subscribe_transient_local:=true
   ```

5. Stop the mapping with Ctrl+C, then start `ros2 launch navigation navigation.launch.py map:=my_map`.
6. Tell the robot where it stands, unless it stands where the map was begun, because its settings assume that place. The manual does this with the button "2D Pose Estimate" of the
   viewer RViz on a second computer.
7. Give the goal, with the button "2D Goal Pose" of the same viewer. A program publishes it on `/goal_pose` or uses the action
   `/navigate_to_pose` ([example](../rebuild/mapping-and-navigation-setup.md#giving-a-goal-from-a-program)).
8. [Stop the robot](walking.md#stop-the-robot) when it has arrived, because by the code the legs
   [go on stepping after the goal](../rebuild/mapping-and-navigation-setup.md#after-a-goal-the-legs-probably-go-on-stepping) (inferred).
9. End the navigation with Ctrl+C and [start the robot's programs again](../software/operations.md#start-the-robots-programs-again). The phone app and the modes need them.

**Do not rely on it to avoid obstacles.** Things that are not on the stored map
[may be missing](#the-local-map-of-the-navigation-may-show-no-obstacles) from what the robot sees while it follows a path.

You can also make a map in three dimensions, with `ros2 launch slam rtabmap_slam.launch.py`. It saves itself when you end it with Ctrl+C, but it deletes the older one when it starts.

These are all the programs of the group. The two icons on the desktop do the first steps for you, always with the map name `map_01`. So saving a map from the SLAM icon
[replaces the maker's map of that name](../software/scripts.md#mapping-and-navigation):

<!-- BEGIN GENERATED table file=data/api/applications.yaml columns=name,purpose,enter,leave where=kind:mapping-or-navigation -->
| Name | Purpose | How to enter | How to leave |
|---|---|---|---|
| Mapping in two dimensions | Makes a floor map from the lidar scans with slam_toolbox while you walk the robot about. | In the container: `ros2 launch slam slam.launch.py` | Save the map first, then Ctrl+C in its terminal |
| Mapping in three dimensions | Makes a 3-D map from the depth camera and the lidar with RTAB-Map while you walk the robot about. | In the container: `ros2 launch slam rtabmap_slam.launch.py` | Ctrl+C in its terminal; that also saves the map |
| Navigation on a floor map | Walks to goals on a stored floor map and around obstacles, with Nav2. | In the container: `ros2 launch navigation navigation.launch.py map:=map_01` | Ctrl+C in its terminal |
| Navigation on a 3-D map | Walks to goals on the map that the 3-D mapping stored, with Nav2 and RTAB-Map. | In the container: `ros2 launch navigation rtabmap_navigation.launch.py` | Ctrl+C in its terminal |
| SLAM (desktop icon) | Starts floor mapping with a view and keyboard control in one window with several tabs. | Click the icon on the robot's desktop | Close the window |
| Navigation (desktop icon) | Starts navigation on the map map_01 with a view. | Click the icon on the robot's desktop | Close the window |

- **Mapping in two dimensions:** To save the map as map_01, which replaces the stored one of that name: `cd ~/ros2_ws/src/slam/maps && ros2 run nav2_map_server map_saver_cli -f "map_01" --ros-args -p map_subscribe_transient_local:=true`. Four maps are stored there: map_01, map_011, map_03 and map_09. The view is rviz_slam.launch.py; the manual runs it on another computer.
- **Mapping in three dimensions:** It deletes an older map when it starts: the file /home/ubuntu/.ros/rtabmap.db in the container, which navigation on a 3-D map opens again. The view is rviz_rtabmap.launch.py.
- **Navigation on a floor map:** At the start it takes the robot to stand where the map was begun, at 0, 0. If it stands elsewhere, set its place in the view rviz_navigation.launch.py (2D Pose Estimate) before the goal (2D Goal Pose). On the robot's copy the local map may show no obstacles; see known problems.
- **Navigation on a 3-D map:** The view is rviz_rtabmap_navigation.launch.py.
- **SLAM (desktop icon), Navigation (desktop icon):** What the script does step by step is in data/software/scripts.yaml.
<!-- END GENERATED -->

The programs inside are public software with documentation of their own: [slam_toolbox](../overview/references.md#slam-toolbox-source),
[rtabmap_ros](../overview/references.md#introlab-rtabmap-ros-source) and the
[Nav2 manual](../overview/references.md#nav2-documentation). What each launch file starts, every setting, the maps and the known faults are on
[mapping and navigation set-up](../rebuild/mapping-and-navigation-setup.md).

How this is known: Hiwonder's document, its [mapping and navigation course](../overview/references.md#maker-manual-chapter-5) (viewer: section 5.3.5; map in three
dimensions: section 5.2.3); the folder and the launch files are measured.

## Examples

Beside the programs above, which you use as they are, stand the examples, the maker's lessons. Each shows one ability, from a gait, the order in which the feet step, to sorting objects with the arm. You start one, watch it, and read its program to learn
from it. All are started and ended in the same way (none was tried on the robot):

1. [Stop the robot's programs](../software/operations.md#stop-the-robots-programs), because nearly all examples start the servo and walking programs themselves.
2. Put the robot on the floor with free space around it, because the walking examples begin to walk without being asked.
3. In [a shell in the container](ros2-basics.md#get-a-shell), give `ros2 launch <package> <file>` with a name from the table below. This one should walk ahead for 5 seconds and stop:

   ```sh
   ros2 launch example tripod_gait.launch.py
   ```

4. End it with Ctrl+C in its terminal, also when the walk is over, because the programs started with it go on. If the robot still walks, send the [stop](walking.md#stop-the-robot) from a second shell
   first, because some walking examples send none when they are interrupted. It is the other way round with examples that send velocities, such as the two edge examples below, `apriltag_track` and
   `kcf`: end them first, because their next message would start the robot again. End `height_adjustment` first too, because it walks by itself and
   [a stop does not reach it](../rebuild/example-programs-body-and-vision.md) (inferred).
5. [Start the robot's programs again](../software/operations.md#start-the-robots-programs-again).

Three of the launch files must not be started as delivered:

<!-- BEGIN GENERATED hazards id=automatic-transport-moves-legs -->
- HAZARD: **The example automatic_transport moves leg servos as if they were an arm.** Do not start `automatic_transport.launch.py`, `transport_dietitianl.launch.py` or `vllm_transport_dietitianl.launch.py` as delivered on the examined robot. Its program was written for another of the maker's robots, whose arm has servos 1 to 5 and 10. On the ROSpider these are leg servos, and it moves them at the start without being asked, so a standing robot can fall over. It also sends a velocity of zero at the start, which by the walking code sets the legs stepping. Use the version in the maker's public code, which moves servos 19 to 24. It too moves the arm at once when it starts, and it drives the robot by velocity commands; it was not run either. To recover: End the program, support the body, then publish a `Traveling` message on `/controller/traveling` with `gait` -2 and `time` 2.0. Read from the code; not tried on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

Two examples of chapter 8 look for the edge of a floor or a bridge. Do not try them near a real edge first:

<!-- BEGIN GENERATED hazards id=edge-examples-old-floor-distance form=short -->
- HAZARD: The examples `prevent_falling` and `cross_bridge` walk as soon as they start, and may use an old floor distance. ([full text](walking.md#examples-of-the-maker-that-walk-by-themselves))
<!-- END GENERATED -->

The table lists the launch files by chapter of the manual, with the section that explains each. Unless another package is named, the package is `example`:

| Chapter | What it shows | Launch file (section) |
|---|---|---|
| [2, motion](../overview/references.md#maker-manual-chapter-2) | gaits, directions, speed | `tripod_gait.launch.py` (2.2), `ripple_gait.launch.py` (2.3), `forward_and_rorate.launch.py` (2.4), `left_and_right.launch.py` (2.5), `diagonally.launch.py` (2.6), `speed_control.launch.py` (2.7), `broken_line_walk.launch.py` (2.8), `square_walk.launch.py` (2.9) |
| 2, motion | display, posture | `oled.launch.py` (2.10), `body_ik.launch.py` (2.17), `height_adjustment.launch.py` (2.19), `posture_adjustment.launch.py` (2.20), `body_wave.launch.py` (2.21), `body_circle.launch.py` (2.22); package `app`: `self_balancing_node.launch.py` (2.23) |
| [3, lidar](../overview/references.md#maker-manual-chapter-3) | avoid, follow, guard | package `app`: `lidar_node.launch.py` (3.3 to 3.5) |
| [6, camera pictures](../overview/references.md#maker-manual-chapter-6) | colors and tags | `color_recognition_node.launch.py` (6.2), `apriltag_recognition.launch.py` (6.3), `ar.launch.py` (6.4), `color_position.launch.py` (6.5), `apriltag_position.launch.py` (6.7), `apriltag_track.launch.py` (6.8), `kcf.launch.py` (6.10) |
| 6, camera pictures | following an object or a line | package `app`: `object_tracking_node.launch.py` (6.6), `line_following_node.launch.py` (6.9) |
| [7, machine learning](../overview/references.md#maker-manual-chapter-7) | objects, hands, faces, bodies | `yolo_detect_demo.launch.py` (7.2.7), `garbage_classification.launch.py` (7.2.8), `finger_trajectory.launch.py` (7.3.2), `hand_detect.launch.py` (7.3.3), `hand_gesture.launch.py` (7.3.4), `face_track.launch.py` (7.3.5), `pose_control.launch.py` (7.3.6) |
| [8, arm with camera](../overview/references.md#maker-manual-chapter-8) | gripping, carrying | `color_track_node.launch.py` (8.2), `navigation_transport.launch.py` and `automatic_pick.launch.py` (8.4), `track_and_grab.launch.py` (8.7), `object_classification.launch.py` (8.8), `object_volume_measurement.launch.py` (8.9); package `app`: `intelligent_kick_node.launch.py` (8.3) |
| 8, arm with camera | not falling, crossing a bridge; **both walk at once** | `prevent_falling.launch.py` (8.5), `cross_bridge.launch.py` (8.6) |

The walking examples of the first row end by themselves, except `broken_line_walk`. The camera examples run until Ctrl+C, and several need a screen
for their picture window. The manual mixes two versions of the software, so a screen or an argument can differ from the robot's.

What each example does, its arguments and its quirks are in this list. It also holds programs that the manual does not teach on the robot, such as the simulation for another computer:

<details>
<summary>Every example: purpose, command and remarks (44 programs)</summary>

<!-- BEGIN GENERATED table file=data/api/applications.yaml columns=name,purpose,enter,leave,moves_robot where=kind:example -->
| Name | Purpose | How to enter | How to leave | Moves the robot |
|---|---|---|---|---|
| forward_and_rorate | Walks ahead for 5 s, stops, turns to the left for 5 s, on the spot by the leg library's rules, stops. | In the container: `ros2 launch example forward_and_rorate.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes |
| left_and_right | Walks to the left for 5 s, then to the right for 5 s, then stops. | In the container: `ros2 launch example left_and_right.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes |
| diagonally | Walks for 5 s in the direction of the argument direction, in degrees: 45 unless changed, counted from straight ahead to the left. | In the container: `ros2 launch example diagonally.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes |
| speed_control | Walks ahead for 5 s with the step length stride (15 mm unless changed) and the step time period (1 s unless changed). | In the container: `ros2 launch example speed_control.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes |
| broken_line_walk | Walks a zigzag line without end, 4 s in each direction. | In the container: `ros2 launch example broken_line_walk.launch.py` | Ctrl+C in its terminal | yes |
| square_walk | Walks ahead, left, back and right for 4 s each without turning. | In the container: `ros2 launch example square_walk.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes |
| tripod_gait | Walks ahead for 5 s with the tripod gait. | In the container: `ros2 launch example tripod_gait.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes |
| ripple_gait | Walks ahead for 5 s with the ripple gait. | In the container: `ros2 launch example ripple_gait.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes |
| body_ik | Sends the foot of the left middle leg in and out three times. | In the container: `ros2 launch example body_ik.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes |
| height_adjustment | Walks ahead while the body rises and sinks by 60 mm ten times. | In the container: `ros2 launch example height_adjustment.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes |
| posture_adjustment | Tilts the body by 15 degrees and shifts it by 40 mm over standing feet. | In the container: `ros2 launch example posture_adjustment.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes |
| body_wave | Tilts the body round in a wave over standing feet. | In the container: `ros2 launch example body_wave.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes |
| body_circle | Moves the body in circles of 10 to 37 mm over standing feet. | In the container: `ros2 launch example body_circle.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes |
| oled | Writes two lines of text on the control board's display. | In the container: `ros2 launch example oled.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | no |
| object_tracking (package app) | Walks after an object of a color that you click in the picture. | In the container: `ros2 launch app object_tracking_node.launch.py debug:=true` | /object_tracking/exit, then Ctrl+C in its terminal | yes |
| color_detect | Finds areas of chosen colors in the camera picture and publishes them; a helper of the color examples. | In the container: `ros2 launch example color_detect_node.launch.py enable_display:=true` | Ctrl+C in its terminal | no |
| color_recognition | Beeps at a red, green or blue object and moves an arm joint for each: red servo 22, green servo 19, blue servo 23. | In the container: `ros2 launch example color_recognition_node.launch.py` | Ctrl+C in its terminal | yes |
| color_position | Shows where a block of the given color is in the picture. | In the container: `ros2 launch example color_position.launch.py color:=red` | Ctrl+C in its terminal | yes |
| color_track | Moves the arm so that a colored object stays in the middle of the picture; red unless changed. | In the container: `ros2 launch example color_track_node.launch.py` | Ctrl+C in its terminal | yes |
| apriltag_recognition | Finds printed AprilTags in the picture and publishes their number and place. | In the container: `ros2 launch example apriltag_recognition.launch.py` | Ctrl+C in its terminal | no |
| apriltag_position | Prints the number and the place in the picture of a printed AprilTag. | In the container: `ros2 launch example apriltag_position.launch.py` | Ctrl+C in its terminal | yes |
| apriltag_track | Walks after the printed AprilTag with the number target_tag, 1 unless changed. | In the container: `ros2 launch example apriltag_track.launch.py` | Ctrl+C in its terminal | yes |
| ar | Draws a 3-D model (bicycle, chair, fox, cow or wolf) or a box on a printed AprilTag in the picture. | In the container: `ros2 launch example ar.launch.py model:=bicycle` | Ctrl+C in its terminal | no |
| kcf | Turns the robot after an object that you box with the mouse in the picture. | In the container: `ros2 launch example kcf.launch.py` | Ctrl+C in its terminal | yes |
| face_track | Moves the arm so that the face nearest the middle of the picture stays there. | In the container: `ros2 launch example face_track.launch.py` | Ctrl+C in its terminal | yes |
| finger_trajectory | Shows the path that a raised index finger draws in the picture. | In the container: `ros2 launch example finger_trajectory.launch.py` | Ctrl+C in its terminal | no |
| hand_detect | Shows the joints of hands in the picture. | In the container: `ros2 launch example hand_detect.launch.py` | Ctrl+C in its terminal | no |
| hand_gesture (package example) | Plays a stored motion for a hand sign: gun attack, hand_heart twist_l, OK wave, fist forward_flutter. | In the container: `ros2 launch example hand_gesture.launch.py` | Ctrl+C in its terminal | yes |
| pose_control | The two front legs copy the arms of a person in front of the camera. | In the container: `ros2 launch example pose_control.launch.py` | Ctrl+C in its terminal | yes |
| garbage_classification | Recognizes printed waste cards of four kinds, grips each block with a card and puts it at the place for its kind. | In the container: `ros2 launch example garbage_classification.launch.py` | Ctrl+C in its terminal | yes |
| yolo_detect | Recognizes objects in the picture with one of the supplied models and publishes them. | In the container: `ros2 launch example yolo_detect.launch.py model_name:=yolo26n`, then call /yolo/start | Ctrl+C in its terminal | no |
| yolo_detect_demo | Shows what a YOLO model of your own recognizes in the picture. | In the container: `ros2 launch example yolo_detect_demo.launch.py model_name:=best` | Ctrl+C in its terminal | no |
| prevent_falling | Walks ahead by itself and turns where the floor ends. | In the container: `ros2 launch example prevent_falling.launch.py` | Ctrl+C in its terminal | yes |
| cross_bridge | Walks along a narrow bridge and keeps to its middle by the depth picture. | In the container: `ros2 launch example cross_bridge.launch.py` | Ctrl+C in its terminal | yes |
| track_and_grab | Follows a colored object with the arm, grips it and puts it aside; red unless changed. | In the container: `ros2 launch example track_and_grab.launch.py color:=red` | Ctrl+C in its terminal | yes |
| object_classification | Sorts boxes, balls and cylinders, or red and blue objects, to three places with the arm. | In the container: `ros2 launch example object_classification.launch.py category:=shape` | Ctrl+C in its terminal | yes |
| object_volume_measurement | Measures the volume of boxes, balls and cylinders. | In the container: `ros2 launch example object_volume_measurement.launch.py debug:=true` | Ctrl+C in its terminal | yes |
| automatic_pick (package example) | Walks to a red block and picks it up, and puts it down on request. | In the container: `ros2 launch example automatic_pick.launch.py` | Ctrl+C in its terminal | yes |
| navigation_transport (package example) | Navigates to a red block, picks it up, carries it to a second goal and puts it down. | In the container: `ros2 launch example navigation_transport.launch.py map:=map_01` | Ctrl+C in its terminal | yes |
| intelligent_transport | Fetches a red block from a fixed place on the map and carries it to one of two fixed places, chosen by the number of a printed AprilTag. | In the container: `ros2 launch example intelligent_transport.launch.py` | Ctrl+C in its terminal | yes |
| Contest course (competition) | By spoken command walks through a narrow gap, crosses a bridge, and picks up and puts down marked objects. | Not on the examined robot; it would be `ros2 launch competition competition.launch.py` | Ctrl+C in its terminal | yes |
| MoveIt 2 for the arm (robot_moveit_config) | Plans arm movements in a view, on another computer, and can hand them to the real arm. | On the other computer: `ros2 launch robot_moveit_config demo.launch.py` | Ctrl+C in its terminal | yes |
| Gazebo simulation (robot_gazebo) | Shows a simulated robot in a virtual world, on another computer. | On the other computer: `ros2 launch robot_gazebo worlds.launch.py` | Ctrl+C in its terminal | no |
| Training of a YOLO detector | Turns marked pictures into training data and trains an object detector. | In the container: `python3 ~/third_party_ros2/yolo/train.py`, with the arguments that the manual gives | It ends by itself | no |

- **forward_and_rorate:** The maker spells the name this way.
- **broken_line_walk:** It does not end by itself.
- **body_ik:** On the robot's copy each command to go out is followed at once by the next one to go in; only the last has time to run (read in the code; the public copy waits 2.5 s between them).
- **oled:** The program itself moves nothing, but its launch file starts the walking and servo programs a second time. To write on the display, publishing on /ros_robot_controller/set_oled needs neither.
- **object_tracking (package app):** It is built like the phone app's modes and has the same services, but does not run after a normal start and has no screen in the app. After the start call /object_tracking/enter, click the color, then call /object_tracking/set_running with true.
- **color_detect:** After its service stop, a start most likely fails or brings no picture back (read in the code; not tried); start the launch file again instead.
- **color_recognition:** After Ctrl+C it ends only when the launch program ends it by force; see known problems.
- **color_position:** It moves the arm once, into a pose for looking down. The robot's copy prints the position in the terminal; the public one also writes it into the picture.
- **apriltag_position:** It moves the arm once, into a pose for looking down.
- **apriltag_track:** It sends a velocity for every picture, zero when it sees no such tag, so by the walking code the legs step on the spot from the start.
- **kcf:** Press s in the picture window, draw the box, then press the space bar. It turns on the spot and does not walk toward the object. In spite of its name the robot's copy uses OpenCV's Nano tracker; the public one uses the method KCF.
- **hand_gesture (package example):** Not the phone app's program of the same name.
- **yolo_detect:** The robot's copy computes on the main processor; the public one needs TensorRT, which the container lacks.
- **yolo_detect_demo:** The names of your classes are written in the program, in CLASSES_NAMES_DEFAULT.
- **prevent_falling:** It begins to walk at once. With debug:=true it measures the floor distance, but the robot's copy saves it where the next start does not read it; see known problems.
- **cross_bridge:** It begins to walk at once. With debug:=true it measures the distance, but the robot's copy saves it in example/example/config, which the next start does not read.
- **object_classification:** Add debug:=true once to measure the distance of the floor, then start it again. With category:=color it fails; see known problems.
- **object_volume_measurement:** It moves the arm once. Its measured floor distance is saved where the next start does not read it, so start it with debug:=true every time.
- **automatic_pick (package example):** Call /automatic_pick/pick or /automatic_pick/place. With debug:=pick it first stores where a block must lie in the picture; debug:=place stores nothing on the robot's copy.
- **navigation_transport (package example):** The manual says one round for each start; by the code a goal after the block was put down starts another.
- **intelligent_transport:** The manual does not describe it. The places are written in the program and fit only the maker's own map.
- **Contest course (competition):** Only in the maker's public code.
- **MoveIt 2 for the arm (robot_moveit_config):** The package is not on the examined robot. For the real arm the manual starts controller.launch.py on the robot after stopping the robot's programs. Not tried.
- **Gazebo simulation (robot_gazebo):** It does not touch the real robot. The package is only in the maker's download, not in the public code. It asks for a further package, holonomic_sim, that is not in the download.
- **Training of a YOLO detector:** It computes on the main processor and takes long. The manual's picture and marking tools are collect_picture and roLabelImg.
<!-- END GENERATED -->

</details>

To change an example or write your own, read how it works inside, with all its rules and numbers:

- moving: [walking and posture](../rebuild/example-programs-body-and-vision.md);
- seeing: [camera examples](../rebuild/example-programs-camera-pictures.md), [depth camera](../rebuild/example-programs-depth-and-detection.md),
  [object detection](../rebuild/example-programs-object-detection.md), [hands, faces and bodies](../rebuild/example-programs-hands-and-bodies.md);
- fetching and carrying a block: [example programs that carry objects](../rebuild/example-programs-transport.md).

How this is known: Hiwonder's document and code; that each file of the table is on the examined robot is measured (`workspace-launch-files.txt` of 2026-12-29).

## Voice and AI programs

These programs put speech in front of the abilities above: you say what you want, and the robot walks, looks or carries. They need a
[voice unit](../hardware/sound.md), and most of them also a paid service on the internet. None starts by itself, with one exception:

<!-- BEGIN GENERATED hazards id=voice-device-moves-robot form=short -->
- HAZARD: If the maker's voice device is plugged in, every start of the robot also starts a program that walks on spoken words. ([full text](using-display-and-controls.md#spoken-orders))
<!-- END GENERATED -->

**Without a network** there is one program, `ros2 launch xf_mic_asr_offline voice_control_move.launch.py`. It takes fixed orders such as "go forward" and
"dance". With the six-microphone array it needs a free account, which by the manual [lasts 90 days](../rebuild/voice-programs.md#the-recognizer-voice_control), and a file from the maker of the speech program. After "come here" the robot
only turns to the voice; it does not walk to it.

**With a network and accounts of your own that cost money** you can speak in free sentences, to the programs of the package `large_models_examples`. The programs `llm_control_move`,
`llm_visual_patrol` and `llm_color_track` take spoken orders. The programs `vllm_with_camera`, `vllm_track`, `vllm_navigation` and `vllm_navigation_transport` also look through the camera.

All of them send your speech, and those that look also send camera pictures, to outside companies. With the speech language set to English, speech goes to OpenAI and pictures to OpenRouter. With Chinese,
speech goes to Alibaba Cloud and pictures to StepFun. The service of each single program is in the last table under [details of every program](#details-of-every-program).

Pick a program by its purpose, and look at "How to enter" before you type. `vllm_transport_dietitianl` must not be started on this robot as delivered, and `llm_control_progress` probably cannot start in the container
(inferred).

<!-- BEGIN GENERATED table file=data/api/applications.yaml columns=name,purpose,enter where=kind:voice-or-ai -->
| Name | Purpose | How to enter |
|---|---|---|
| llm_control_move | Walks as you say in free sentences, in counted steps. | In the container: `ros2 launch large_models_examples llm_control_move.launch.py` |
| llm_visual_patrol | Starts line following when you name the color of the line. | In the container: `ros2 launch large_models_examples llm_visual_patrol.launch.py` |
| llm_color_track | Starts to walk after a colored object when you name its color. | In the container: `ros2 launch large_models_examples llm_color_track.launch.py` |
| vllm_with_camera | Answers spoken questions about what the camera sees. | In the container: `ros2 launch large_models_examples vllm_with_camera.launch.py` |
| vllm_track | Finds the object that you describe in the picture and walks after it. | In the container: `ros2 launch large_models_examples vllm_track.launch.py` |
| vllm_navigation | Walks to places on a map that you name, and tells what it sees there. | In the container: `ros2 launch large_models_examples vllm_navigation.launch.py map:=map_01` |
| vllm_navigation_transport | Carries an object to a place on the map as you say, such as putting the red block into the blue box. | In the container: `ros2 launch large_models_examples vllm_navigation_transport.launch.py map:=map_01` |
| automatic_pick (package large_models_examples) | Sets up and tests how vllm_navigation_transport grips and puts down an object. | In the container: `ros2 launch large_models_examples automatic_pick.launch.py debug:=pick`, then the same with debug:=place |
| vllm_transport_dietitianl | Has an object fetched and placed as you say; written for another robot of the maker. | Do not start it on this robot as delivered. |
| Function calling (llm_control_progress) | Lets a language model choose among the robot's abilities: walking, navigation, line following, picking up. | In the container: `ros2 launch large_models_examples llm_control_progress.launch.py` |
| voice_control_move (offline voice control) | Walks on eight fixed phrases: go forward, go backward, turn left, turn right, move left, move right, dance, come here. | In the container: `ros2 launch xf_mic_asr_offline voice_control_move.launch.py`. At power-on startup_check.py starts it by itself if a voice module is connected |
| Stand-alone model demonstrations | Small programs that try speech recognition, speech output, text and picture models, and the wake word, without ROS. | In the container: `cd ~/large_models && python3 openai_llm_demo.py`, or another file of that folder |

- **vllm_with_camera:** It moves the arm once.
- **vllm_track:** The robot's copy follows the object on the main processor; the public one needs CUDA.
- **automatic_pick (package large_models_examples):** It uses no outside service itself.
- **vllm_transport_dietitianl:** Do not start it on this robot as delivered: it starts automatic_transport, which sends arm positions to leg servos. See the hazards.
- **Function calling (llm_control_progress):** It cannot start in the container as delivered: its program needs message types and the Python module pycuda, which are not there (inferred from its imports; not tried).
- **voice_control_move (offline voice control):** A walk lasts 4 s and ends with the standard stance. On come here it only turns toward the voice; the manual says that it also walks there. With the WonderEcho Pro, which reports no direction, come here ends the obeying instead, by the code. The word stop is in the grammar, but the program does nothing with it.
- **Stand-alone model demonstrations:** The files whose name begins with openai_ use OpenAI's service or one with the same interface. wakeup_demo.py needs no outside service.
<!-- END GENERATED -->

End any of them with Ctrl+C in its terminal. How the language model programs work inside, with every topic and service, is on
[speech and answers](../rebuild/large-model-programs.md) and the three pages after it.

How this is known: the robot's own files, among them `startup_check.py` and `voice_control_move.py`; not tried. The maker's instructions are in its
[voice control course](../overview/references.md#maker-manual-chapter-9) (offline orders: section 9.4) and
[AI model course](../overview/references.md#maker-manual-chapter-11) (section 11.2 and section 11.3).

## Desktop tools

The last group prepares the others: these tools make the motions, color limits and training pictures that the programs above use, and set up servos. They have windows, so use them on the robot's
own desktop. They lie in the folder `/home/ubuntu/software` and run in the container.

**Support the body and the arm before you open the motion editor,** because two of its buttons make the robot move or drop. The one for posing by hand makes every servo limp, so
[the body and the arm fall](servo-control.md#holding-force) unless they are supported. The one that resets the servos sends all of them to 500, the middle of their range, within a second.

Choose a tool by its purpose. The last column tells which ones move servos:

<!-- BEGIN GENERATED table file=data/api/applications.yaml columns=name,purpose,enter,moves_robot where=kind:desktop-tool -->
| Name | Purpose | How to enter | Moves the robot |
|---|---|---|---|
| Tool (settings program) | Shows and sets the switches of the robot: robot, lidar, camera and microphone type, and the speech language. | The icon Tool on the desktop, or in the container: `python3 ~/software/tool/main.py` | no |
| ROSpider (editor for stored motions, actionset_editor) | Moves single servos, makes, changes and plays stored motions, and reads and stores the servo offsets. | The icon ROSpider on the desktop, or in the container: `python3 ~/software/actionset_editor/main.py` | yes |
| servo_tool | Sets up single servos: ID, offset, limits, position. | In the container: `python3 ~/software/servo_tool/main.py` | yes |
| LAB_TOOL (color limits) | Sets the color limits that the color programs use, while you watch their effect in the picture. | In the container: `python3 ~/software/lab_tool/main.py` | no |
| collect_picture | Saves camera pictures of 640 x 480 for training a detector. | In the container: `python3 ~/software/collect_picture/main.py` | no |
| roLabelImg | Marks objects in pictures with turned boxes, for training a detector. | In the container: `python3 ~/software/roLabelImg/roLabelImg.py` | no |

- **Tool (settings program):** Save writes the file .typerc. Apply probably does nothing; restart the robot instead (see known problems).
- **ROSpider (editor for stored motions, actionset_editor):** If the robot's driver runs, the program tells it to stop receiving about 5 s before the window opens: until the window is closed with Yes, ROS gets no gamepad, button, motion sensor or battery messages. If the program is killed or crashes, reception stays off. The manual opens it while the robot's programs run; commands of those programs then still move the servos. The manual calls it PC software. Files are kept in ActionGroups beside it.
- **servo_tool:** First a notice waits for OK. Then, if the robot's driver runs, the program tells it to stop receiving, about 5 s before the window opens: until the window is closed with Yes or its quit button, ROS gets no gamepad, button, motion sensor or battery messages. If the program is killed or crashes, reception stays off. What it writes stays in the servo after power-off. Read the hazard about writing servo IDs first.
- **LAB_TOOL (color limits):** Save writes lab_config.yaml beside it.
- **collect_picture:** The folder is /home/ubuntu/my_data unless changed.
- **roLabelImg:** The public program with two small repairs by the maker, so that it runs with a newer Python. What each file holds is on the page File formats of the rebuild chapter.
<!-- END GENERATED -->

The two tools that move servos write to the control board themselves. That is why ROS gets no gamepad, button, motion sensor or battery messages while one is open, and why you
should close it by its window and not end it by force. Read about [writing servo IDs](../hardware/servos.md#replace-a-servo) before you use `servo_tool`.

Every control of each window, and what it does step by step, is on [how to write the desktop tools](../rebuild/desktop-tools.md).

How this is known: Hiwonder's code; not tried. The [motion control course](../overview/references.md#maker-manual-chapter-2) explains the motion editor in section 2.11 and
section 2.12, the [camera course](../overview/references.md#maker-manual-chapter-6) the color tool in section 6.1.

## Limits and known problems

The worst of these faults concern an edge: `prevent_falling` and `cross_bridge` load an old floor distance after you have measured a new one. The others make a program fail,
stay silent or mix up names.

<!-- BEGIN GENERATED problems page=api/maker-applications.md -->
### Setting the lidar mode parameters reports failure and can end the mode

- **Affects:** `/lidar_app/set_param`
- **What you see:** The service replies `success: false` also when it has taken the values. By the code a list that does not hold exactly three numbers ends the node.
- **Why:** The program never sets `success` to true, and unpacks the list without checking its length.
- **What to do:** Send three numbers (threshold, scan angle, speed), and judge the reply by its message: it is empty when the values were taken.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/lidar_controller.py, function set_parameters_srv_callback

### The local map of the navigation may show no obstacles

- **Affects:** navigation
- **What you see:** While the robot follows a path, obstacles that are not on the stored map may be missing from the local map.
- **Why:** In the robot's settings file the block `scan` stands beside `obstacle_layer` instead of inside it, so Nav2 uses its defaults: it listens on `/local_costmap/scan`, where nothing publishes, and even there it would keep only obstacles up to a height of 0 and clear none.
- **What to do:** Replace it by the whole `scan` block that stands inside `obstacle_layer` of the global map in the same file, indented the same way. Moving the present block is not enough: it holds only the topic and the type, so the greatest height would stay 0 and clearing off. Then look at `/local_costmap/costmap` with an object in front of the robot before you let it walk.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/navigation/config/nav2_params.yaml, local_costmap and global_costmap; [nav2-source](../overview/references.md#nav2-source) nav2_costmap_2d/plugins/obstacle_layer.cpp, max_obstacle_height

### Three depth camera examples do not use the calibration they save

- **Affects:** examples `prevent_falling`, `cross_bridge` and `object_volume_measurement`
- **What you see:** After a calibration with `debug:=true` the next start uses the old floor distance again. Two of them are meant to keep the robot from falling off an edge.
- **Why:** Each program saves its value in one file while its launch file loads another.
- **What to do:** Copy the saved number by hand: for `prevent_falling` from `example/example/config/plane_distance.yaml` to `example/config/plane_distance.yaml`, for `cross_bridge` the file `bridge_plane_distance.yaml` between the same two folders, for the volume example from `object_volume_measurement_plane_distance.yaml` to `object_classification_plane_distance.yaml`. The last file is also used by another example. Compare the loaded number with the real floor distance before you let the robot near an edge.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/include/prevent_falling_node.py, plane_distance; robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/prevent_falling.launch.py; robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/include/cross_bridge_node.py, plane_distance; robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/cross_bridge.launch.py; robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/include/object_volume_measurement.py; robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/object_volume_measurement.launch.py; [evidence/2026-12-29-computer-and-container/workspace-file-sizes.txt](../evidence/2026-12-29-computer-and-container/workspace-file-sizes.txt) plane_distance.yaml, twice

### The sorting example fails when asked to sort by color

- **Affects:** example `object_classification` with `category:=color`
- **What you see:** After the start pose the program stops with an error or stands still; no window opens. Sorting by shape is not affected.
- **Why:** At the place where it sets the colors it uses a message type under a misspelled name. Beyond that it takes the picture for red, green, blue, while the examined robot's camera sends blue, green, red, so red and blue change places.
- **What to do:** Start it with `start:=false category:=shape`, then call `/object_classification/set_color` with the names `red` and `blue`, and expect the two to be exchanged. Better correct both faults in the program.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/include/object_classification.py, functions init_process, color_comparison and main; [maker-code](../overview/references.md#maker-code) src/example/example/rgbd_example/include/object_classification.py; pending: reading of 2026-12-28, the encoding of /depth_cam/rgb/image_raw

### Object detection calls a plate a plastic bottle and a plastic bottle a plate

- **Affects:** `garbage_classification`, `yolo_detect` and `yolo_detect_demo` with the waste models
- **What you see:** On the topic, and in the sorting, the cards Plate and PlasticBottle change names, so each goes to the place for the other's kind. In the picture of `yolo_node` the names are right.
- **Why:** The maker's launch files list Plate before PlasticBottle. The models say in their own `metadata.yaml` that class 7 is PlasticBottle and class 8 is Plate. `yolo_node` publishes the name from the list, but draws the one from the model.
- **What to do:** Exchange the two names in the list `garbage_names` of `garbage_classification.launch.py` and `yolo_detect.launch.py`, and in the list of `yolo_detect_demo.py`.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/garbage_classification/garbage_classification.launch.py; robot:/home/ubuntu/ros2_ws/src/example/example/yolo_detect/yolo_detect.launch.py; robot:/home/ubuntu/ros2_ws/src/example/example/yolo_detect/yolo_detect_demo.py; robot:/home/ubuntu/ros2_ws/src/example/example/yolo_detect/models/26/320_size/best_garbage_26_openvino_model/metadata.yaml; robot:/home/ubuntu/ros2_ws/src/example/example/yolo_detect/models/v11/320_size/best_garbage_11_openvino_model/metadata.yaml

### The object detection example shows nothing until it is switched on

- **Affects:** `yolo_detect.launch.py`
- **What you see:** After the start no window opens, and nothing comes on `/yolo/object_detect`.
- **Why:** The program begins switched off unless its parameter `start` is true, and the launch file does not set it.
- **What to do:** Call `ros2 service call /yolo/start std_srvs/srv/Trigger` in the container. The launch file for your own models, `yolo_detect_demo.launch.py`, starts switched on.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/yolo_detect/yolo_detect.launch.py; robot:/home/ubuntu/ros2_ws/src/example/example/yolo_detect/yolo_node.py, functions __init__ and image_proc

### The shape sorting example uses its new calibration only at the next start

- **Affects:** example `object_classification` with `debug:=true`
- **What you see:** After the beep it sorts with the old floor distance.
- **Why:** The program saves the distance it measured but goes on with the one it loaded.
- **What to do:** Wait for the beep, end the example, and start it again without `debug:=true`.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/include/object_classification.py, function main

### The shape sorting example stops for good after a box that it cannot reach

- **Affects:** example `object_classification`
- **What you see:** It beeps, the arm moves at most to the place above the box, and then nothing more is sorted, although the window goes on.
- **Why:** For a turned box the program works out the turn of the gripper from the reply of the arm calculation before it looks whether there was a solution. Without one the list in the reply is empty, the thread of the grip ends with an error, and the mark that the arm is busy stays set.
- **What to do:** Move the box, then call `/object_classification/stop`, which clears the mark, and `/object_classification/set_shape` with the shapes you want.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/include/object_classification.py, functions move and stop_srv_callback; robot:/home/ubuntu/ros2_ws/src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_pose_target

### The face tracking example cannot be stopped by its service

- **Affects:** `/face_tracking/stop`
- **What you see:** By the code the call gets no answer, and the arm goes on following.
- **Why:** The function behind it uses a name that the file does not define, and nothing reads the switch that it sets.
- **What to do:** End the example with Ctrl+C.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/mediapipe_example/include/face_track.py, functions stop_srv_callback and main
<!-- END GENERATED -->

## Reference

Complete tables for looking up a service, a setting or a program by its exact name.

### Services of the modes

Every service of the modes, and of the example `object_tracking`, which is built like them but runs only after you start it. Look at "Needed first" before you call one.
The hazards named in the table are told in full [above](#start-and-leave-a-mode) and on [walking](walking.md#controllercmd_vel-topic).

<details>
<summary>All services: type, effect, what is needed first, and remarks</summary>

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect,precondition,moves_robot,hazards,known_by where=page:api/maker-applications.md -->
| Service | Type | Effect | Needed first | Moves the robot | Hazards | Known by |
|---|---|---|---|---|---|---|
| /lidar_app/enter | std_srvs/srv/Trigger | Puts the arm in a pose, takes the standard stance, resets the settings and starts listening to the lidar. | does not apply | yes | app-mode-keeps-walking | Hiwonder's code |
| /lidar_app/exit | std_srvs/srv/Trigger | Stops the mode, resets the settings and takes the standard stance; the program goes on listening to the lidar. | does not apply | yes | does not apply | Hiwonder's code |
| /lidar_app/heartbeat | std_srvs/srv/SetBool | With true, starts or renews a time limit of 5 seconds, after which the mode leaves itself as with exit; with false, switches the limit off. | does not apply | yes | app-mode-keeps-walking | Hiwonder's code |
| /lidar_app/set_running | interfaces/srv/SetInt64 | Chooses what the mode does: 0 nothing, 1 avoid obstacles while walking, 2 follow the nearest thing, 3 turn toward the nearest thing. Every call also takes the standard stance. | Call /lidar_app/enter first. | yes | velocity-command-never-ends; app-mode-keeps-walking | Hiwonder's code |
| /line_following/enter | std_srvs/srv/Trigger | Puts the arm in a pose and starts listening to the camera and the lidar; the chosen color is forgotten. | does not apply | yes | app-mode-keeps-walking | Hiwonder's code |
| /line_following/exit | std_srvs/srv/Trigger | Stops the mode, stops listening and takes the standard stance. | does not apply | yes | does not apply | Hiwonder's code |
| /line_following/heartbeat | std_srvs/srv/SetBool | With true, starts or renews a time limit of 5 seconds, after which the mode leaves itself as with exit; with false, switches the limit off. | does not apply | yes | app-mode-keeps-walking | Hiwonder's code |
| /line_following/set_running | std_srvs/srv/SetBool | With true, walks along the line of the chosen color; with false, stops and takes the standard stance. | Call /line_following/enter first. | yes | velocity-command-never-ends; app-mode-keeps-walking | Hiwonder's code |
| /hand_gesture/enter | std_srvs/srv/Trigger | Puts the arm in a pose, takes the standard stance and enters /hand_trajectory. | does not apply | yes | app-mode-keeps-walking | Hiwonder's code |
| /hand_gesture/exit | std_srvs/srv/Trigger | Takes the standard stance and leaves /hand_trajectory. | does not apply | yes | does not apply | Hiwonder's code |
| /hand_gesture/heartbeat | std_srvs/srv/SetBool | With true, starts or renews a time limit of 5 seconds, after which the mode leaves itself as with exit; with false, switches the limit off. | does not apply | yes | app-mode-keeps-walking | Hiwonder's code |
| /hand_gesture/set_running | std_srvs/srv/SetBool | With true, starts recognition, so that hand signs and hand movements make the robot act; with false, stops it. Both take the standard stance. | Call /hand_gesture/enter first. | yes | velocity-command-never-ends; app-mode-keeps-walking | Hiwonder's code |
| /intelligent_kick/enter | std_srvs/srv/Trigger | Takes the standard stance, then puts the arm in a pose; the chosen color is forgotten. | does not apply | yes | app-mode-keeps-walking | Hiwonder's code |
| /intelligent_kick/exit | std_srvs/srv/Trigger | Stops the mode, sends a velocity of zero and takes the standard stance. | does not apply | yes | does not apply | Hiwonder's code |
| /intelligent_kick/heartbeat | std_srvs/srv/SetBool | With true, starts or renews a time limit of 5 seconds, after which the mode leaves itself as with exit; with false, switches the limit off. | does not apply | yes | app-mode-keeps-walking | Hiwonder's code |
| /intelligent_kick/set_running | std_srvs/srv/SetBool | With true, looks for the ball by moving the arm, walks to it and kicks it; with false, stops and takes the standard stance. | Call /intelligent_kick/enter first. | yes | velocity-command-never-ends; app-mode-keeps-walking | Hiwonder's code |
| /self_balancing/enter | std_srvs/srv/Trigger | Takes the standard stance and puts the arm in a pose. | does not apply | yes | does not apply | Hiwonder's code |
| /self_balancing/exit | std_srvs/srv/Trigger | Stops the mode and takes the standard stance. | does not apply | yes | does not apply | Hiwonder's code |
| /self_balancing/heartbeat | std_srvs/srv/SetBool | With true, starts or renews a time limit of 5 seconds, after which the mode leaves itself as with exit; with false, switches the limit off. | does not apply | yes | does not apply | Hiwonder's code |
| /self_balancing/set_running | std_srvs/srv/SetBool | With true, keeps tilting the body against the tilt that the motion sensor measures; with false, stops where the body is. | Call /self_balancing/enter first. | yes | does not apply | Hiwonder's code |
| /hand_trajectory/enter | std_srvs/srv/Trigger | Starts listening to the camera and publishing the marked picture. | does not apply | yes | does not apply | Hiwonder's code |
| /hand_trajectory/exit | std_srvs/srv/Trigger | Stops recognition and stops listening to the camera. | does not apply | no | does not apply | Hiwonder's code |
| /hand_trajectory/start | std_srvs/srv/Trigger | Starts recognizing hand signs and hand movements in the camera pictures. | Call /hand_trajectory/enter too, or no pictures arrive. | yes | does not apply | Hiwonder's code |
| /hand_trajectory/stop | std_srvs/srv/Trigger | Stops recognizing hand signs and movements; pictures are still published. | does not apply | no | does not apply | Hiwonder's code |
| /lidar_app/set_param | interfaces/srv/SetFloat64List | Sets the distance threshold, the scan angle and the speed of the lidar modes. | The mode must be entered; entering it resets the three values. | yes | does not apply | Hiwonder's code |
| /line_following/set_target_color | interfaces/srv/SetPoint | Takes the color of the line from a point of the camera picture. | Call /line_following/enter first. | yes | app-mode-keeps-walking | Hiwonder's code |
| /line_following/set_color | interfaces/srv/SetString | Chooses the color of the line by its name. | Call /line_following/enter first. | yes | app-mode-keeps-walking | Hiwonder's code |
| /line_following/get_target_color | std_srvs/srv/Trigger | Reads the chosen color; changes nothing. | does not apply | no | does not apply | Hiwonder's code |
| /line_following/set_threshold | interfaces/srv/SetFloat64 | Sets how far a pixel may differ from the color taken from the picture and still count. | does not apply | no | does not apply | Hiwonder's code |
| /object_tracking/enter | std_srvs/srv/Trigger | Puts the arm in a pose, starts listening to the camera, takes the standard stance in 2 seconds and sets velocity walking to the ripple gait with 10 mm step height; the chosen color is forgotten. | Start app/object_tracking_node.launch.py; the program does not run after a normal start. | yes | app-mode-keeps-walking | Hiwonder's code |
| /object_tracking/exit | std_srvs/srv/Trigger | Stops the mode, stops listening and takes the standard stance. | Start app/object_tracking_node.launch.py; the program does not run after a normal start. | yes | does not apply | Hiwonder's code |
| /object_tracking/heartbeat | std_srvs/srv/SetBool | With true, starts or renews a time limit of 5 seconds, after which the mode leaves itself as with exit; with false, switches the limit off. | Start app/object_tracking_node.launch.py; the program does not run after a normal start. | yes | app-mode-keeps-walking | Hiwonder's code |
| /object_tracking/set_running | std_srvs/srv/SetBool | With true, walks after the object of the chosen color; with false, stops and takes the standard stance. | Call /object_tracking/enter first. | yes | velocity-command-never-ends; app-mode-keeps-walking | Hiwonder's code |
| /object_tracking/set_target_color | interfaces/srv/SetPoint | Takes the color of the object from a point of the camera picture, x and y from 0 to 1 from the upper left. | Call /object_tracking/enter first. | yes | app-mode-keeps-walking | Hiwonder's code |
| /object_tracking/set_color | interfaces/srv/SetString | Chooses the color of the object by its name: red, green, blue, black or white. | Call /object_tracking/enter first. | yes | app-mode-keeps-walking | Hiwonder's code |
| /object_tracking/get_target_color | std_srvs/srv/Trigger | Reads the chosen color; changes nothing. | Start app/object_tracking_node.launch.py; the program does not run after a normal start. | no | does not apply | Hiwonder's code |
| /object_tracking/set_threshold | interfaces/srv/SetFloat64 | Sets how far a pixel may differ from the color taken from the picture and still count. | Start app/object_tracking_node.launch.py; the program does not run after a normal start. | no | does not apply | Hiwonder's code |
| /object_tracking/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | Start app/object_tracking_node.launch.py; the program does not run after a normal start. | no | does not apply | Hiwonder's code |
| /intelligent_kick/set_target_color | interfaces/srv/SetPoint | Takes the color of the ball from a point of the camera picture. | Call /intelligent_kick/enter first. | yes | app-mode-keeps-walking | Hiwonder's code |
| /intelligent_kick/set_color | interfaces/srv/SetString | Chooses the color of the ball by its name. | Call /intelligent_kick/enter first. | yes | app-mode-keeps-walking | Hiwonder's code |
| /intelligent_kick/get_target_color | std_srvs/srv/Trigger | Reads the chosen color; changes nothing. | does not apply | no | does not apply | Hiwonder's code |
| /intelligent_kick/set_threshold | interfaces/srv/SetFloat64 | Sets how far a pixel may differ from the color taken from the picture and still count. | does not apply | no | does not apply | Hiwonder's code |
| /joystick_control/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | does not apply | no | does not apply | Hiwonder's code |
| /lidar_app/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | does not apply | no | does not apply | Hiwonder's code |
| /line_following/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | does not apply | no | does not apply | Hiwonder's code |
| /hand_gesture/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | does not apply | no | does not apply | Hiwonder's code |
| /hand_trajectory/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | does not apply | no | does not apply | Hiwonder's code |
| /self_balancing/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | does not apply | no | does not apply | Hiwonder's code |

- **/lidar_app/heartbeat, /line_following/heartbeat, /hand_gesture/heartbeat, /intelligent_kick/heartbeat, /self_balancing/heartbeat, /object_tracking/heartbeat:** The limit is off until the first true: a mode that is entered and never sent a heartbeat goes on without its client. Letting the limit run out makes the robot take the standard stance.
- **/line_following/enter:** It sends no stance: a walk under way goes on. If a color was last chosen by name, the robot is told to take the standard stance for every picture until a color is chosen again. The maker's manual (chapter 6) has users do this by hand: end the robot's programs, start the mode's own launch file with debug:=true, call this service, then call /line_following/set_running with true. After a normal start the mode's program runs already.
- **/line_following/set_running:** When the line is lost, or the lidar sees something nearer than 0.4 m, the program sends no stop; it only stops sending new velocities, so the robot walks on at the last one.
- **/hand_gesture/set_running:** By the code a second hand movement recognized while the robot still walks for the first one ends the timer but not the walk: the robot walks on until false is sent or the mode is left.
- **/intelligent_kick/enter:** The maker's manual (chapter 8) has users do this by hand: end the robot's programs, start the mode's own launch file with debug:=true, call this service, then call /intelligent_kick/set_running with true. After a normal start the mode's program runs already.
- **/self_balancing/set_running:** Each tilt is commanded in 0.02 s, starting from the standard stance. Without /self_balancing/enter, or before its stance has been reached, the legs jump there.
- **/hand_trajectory/enter:** It moves nothing by itself. If recognition was started and the mode hand_gesture has been entered since the start of the programs, even if it was left again, hand signs then make the robot act.
- **/hand_trajectory/start:** It moves nothing by itself. If the mode hand_gesture has been entered since the start of the programs, even if it was left again, recognized signs make the robot act; hand movements do so only while that mode is entered and set running.
- **/lidar_app/set_param:** It changes a walk under way. A scan angle of 0 is accepted, but then no mode sends anything, so a walk under way goes on.
- **/line_following/set_target_color:** If the mode is running, the robot can start to walk with it. During a walk this call, also with -1, sends no stop: the robot walks on at its last velocity until a line of the new color is found.
- **/line_following/set_color, /object_tracking/set_color, /intelligent_kick/set_target_color, /intelligent_kick/set_color:** If the mode is running, the robot can start to walk with it.
- **/object_tracking/enter:** Gait and step height stay for all later velocity commands, also after /object_tracking/exit. Set them back on /step_controller/cmd_param (gait 2, height 20, period 1.0). If a color was last chosen by name, no command follows until one is chosen again.
- **/object_tracking/set_running:** When the object is lost or reached, the program sends a velocity of zero, with which the robot by the code steps in place.
- **/object_tracking/set_target_color:** If the mode is running, the robot can start to walk with it. Ten pictures are averaged.
- **/intelligent_kick/get_target_color:** Entering or leaving the mode forgets the color but not this answer. After a color was chosen by name the order is blue, green, red: red gives 0,50,255.
- **/intelligent_kick/set_threshold:** A pixel counts if L lies within 100 times and a and b within 50 times the threshold of the chosen color, on OpenCV's scale of 0 to 255. It has no effect on a color chosen by name.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

### Settings of these programs

None of these settings can be changed while the program runs. Most are named `debug` and open the picture window; for `self_balancing` the same name starts the
balancing at once. The remarks below the table name two hazards.

<details>
<summary>Settings of the modes and of the gamepad program (8 parameters)</summary>

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,node,effect,shipped_value,unit,live_change,known_by where=page:api/maker-applications.md -->
| Parameter | Node | Effect | Value as shipped | Unit | Can change while running | Known by |
|---|---|---|---|---|---|---|
| init | /joystick_control | None: the program never reads it. | true | does not apply | no | Hiwonder's code |
| slam | /joystick_control | If true, the legs move to the stance DEFAULT_POSE_M as soon as the program starts, and the gamepad's Start button puts legs and arm in the pose for mapping instead of the normal one. | false | does not apply | no | Hiwonder's code |
| rtabmap | /joystick_control | Chooses between two arm poses for the gamepad's Start button; it has an effect only if slam is true. | true | does not apply | no | Hiwonder's code |
| debug | /hand_trajectory | If true, the program opens a window on the robot's own screen that shows the camera picture with its markings. | false | does not apply | no | Hiwonder's code |
| debug | /intelligent_kick | If true, the program can open a window on the robot's own screen that shows the camera picture with its markings. | false | does not apply | no | Hiwonder's code |
| debug | /line_following | If true, the program opens a window on the robot's own screen that shows the camera picture, in place of publishing it on /line_following/image_result. A click in the window chooses the color to follow; any key pressed in it ends the program. | false | does not apply | no | Hiwonder's code |
| debug | /object_tracking | If true, the program opens a window on the robot's own screen that shows the camera picture, in place of publishing it on /object_tracking/image_result. A click in the window chooses the color to follow; any key pressed in it ends the program. | false | does not apply | no | Hiwonder's code |
| debug | /self_balancing | If true, the balancing starts by itself when the program starts: the legs and the arm move to a stance, and about 2 seconds later the robot moves to keep itself level. | false | does not apply | no | Hiwonder's code |

- **slam:** The program also sets gait 2, a step height of 20 and a step time of 1.0 s for later walking. The launch file for mapping sets the parameter to true.
- **debug:** Setting it with the launch argument debug:=true also starts controller.launch.py, and with it the servo, walking and control board programs, a second time if the robot's own programs still run. Stop those first.
- **debug:** HAZARD: do not end the program with a key while the robot follows a line; by the code it sends no stop, so the last velocity goes on and the robot walks on. Setting it with the launch argument debug:=true also starts controller.launch.py, and with it the servo, walking and control board programs, a second time if the robot's own programs still run. Stop those first.
- **debug:** HAZARD: do not end the program with a key while the robot walks; by the code it sends no stop, so the robot walks on. The launch argument debug:=true also starts the camera, servo, walking and control board programs, a second time if the robot's own programs still run. Stop those first.
- **debug:** Setting debug to true here makes the robot move without any further command. Setting it with the launch argument debug:=true also starts controller.launch.py, and with it the servo, walking and control board programs, a second time if the robot's own programs still run. Stop those first.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

### Details of every program

The first table tells how each program is entered and left and whether it can move the robot; the second, which files belong to it; the last, what it is connected to and
which outside service it uses. Nearly all are the maker's own work, read and not run.

<details>
<summary>Start at power-on, entering, leaving and moving, for all 79 programs</summary>

<!-- BEGIN GENERATED table file=data/api/applications.yaml columns=name,kind,starts_at_boot,enter,leave,moves_robot,known_by notes=no -->
| Name | Kind | Starts at power-on | How to enter | How to leave | Moves the robot | Known by |
|---|---|---|---|---|---|---|
| Lidar (lidar_app) | phone-app-mode | yes | /lidar_app/enter, then /lidar_app/set_running with 1 (avoid), 2 (follow) or 3 (guard) | /lidar_app/exit; or let its heartbeat run out | yes | Hiwonder's code |
| Line Following (line_following) | phone-app-mode | yes | /line_following/enter, then /line_following/set_target_color or set_color, then /line_following/set_running with true | /line_following/exit; or let its heartbeat run out | yes | Hiwonder's code |
| Auto Shooting (intelligent_kick) | phone-app-mode | yes | /intelligent_kick/enter, then /intelligent_kick/set_target_color or set_color, then /intelligent_kick/set_running with true | /intelligent_kick/exit; or let its heartbeat run out | yes | Hiwonder's code |
| Gesture Control (hand_gesture) | phone-app-mode | yes | /hand_gesture/enter, then /hand_gesture/set_running with true | /hand_gesture/exit; or let its heartbeat run out | yes | Hiwonder's code |
| Robot Performance: balancing (self_balancing) | phone-app-mode | yes | /self_balancing/enter, then /self_balancing/set_running with true | /self_balancing/exit; or let its heartbeat run out | yes | Hiwonder's code |
| Robot Performance: dances (dance_1, dance_2, dance_3) | phone-app-mode | yes | Publish the name of the dance on /controller/run_actionset | Publish stop on /controller/run_actionset; a dance also ends by itself | yes | Hiwonder's code |
| WonderNex (phone app) | remote-control | no | Install it, join the robot's network, choose the robot in the app | Leave the screen; the robot then takes its standard pose, legs and arm | yes | Hiwonder's code |
| Robot Control (screen of the phone app) | remote-control | no | Open the screen in the app | Leave the screen | yes | Hiwonder's code |
| RoSpider Terminal (PC program) | remote-control | no | Install it, join the robot's network, type the robot's address, connect | Close it | yes | Hiwonder's code |
| Gamepad control (joystick_control) | remote-control | yes | Always on after a normal start. START takes the standard pose; SELECT held and START pressed changes between walking and arm mode | It runs as long as the robot's programs run | yes | Hiwonder's code |
| Keyboard control (teleop_key_control) | remote-control | no | In the container: `ros2 launch peripherals teleop_key_control.launch.py` | Ctrl+C in its window stops the driving; a second Ctrl+C ends the program | yes | Hiwonder's code |
| Mapping in two dimensions | mapping-or-navigation | no | In the container: `ros2 launch slam slam.launch.py` | Save the map first, then Ctrl+C in its terminal | yes | Hiwonder's code |
| Mapping in three dimensions | mapping-or-navigation | no | In the container: `ros2 launch slam rtabmap_slam.launch.py` | Ctrl+C in its terminal; that also saves the map | yes | Hiwonder's code |
| Navigation on a floor map | mapping-or-navigation | no | In the container: `ros2 launch navigation navigation.launch.py map:=map_01` | Ctrl+C in its terminal | yes | Hiwonder's code |
| Navigation on a 3-D map | mapping-or-navigation | no | In the container: `ros2 launch navigation rtabmap_navigation.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| SLAM (desktop icon) | mapping-or-navigation | no | Click the icon on the robot's desktop | Close the window | yes | Hiwonder's code |
| Navigation (desktop icon) | mapping-or-navigation | no | Click the icon on the robot's desktop | Close the window | yes | Hiwonder's code |
| forward_and_rorate | example | no | In the container: `ros2 launch example forward_and_rorate.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes | Hiwonder's code |
| left_and_right | example | no | In the container: `ros2 launch example left_and_right.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes | Hiwonder's code |
| diagonally | example | no | In the container: `ros2 launch example diagonally.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes | Hiwonder's code |
| speed_control | example | no | In the container: `ros2 launch example speed_control.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes | Hiwonder's code |
| broken_line_walk | example | no | In the container: `ros2 launch example broken_line_walk.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| square_walk | example | no | In the container: `ros2 launch example square_walk.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes | Hiwonder's code |
| tripod_gait | example | no | In the container: `ros2 launch example tripod_gait.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes | Hiwonder's code |
| ripple_gait | example | no | In the container: `ros2 launch example ripple_gait.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes | Hiwonder's code |
| body_ik | example | no | In the container: `ros2 launch example body_ik.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes | Hiwonder's code |
| height_adjustment | example | no | In the container: `ros2 launch example height_adjustment.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes | Hiwonder's code |
| posture_adjustment | example | no | In the container: `ros2 launch example posture_adjustment.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes | Hiwonder's code |
| body_wave | example | no | In the container: `ros2 launch example body_wave.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes | Hiwonder's code |
| body_circle | example | no | In the container: `ros2 launch example body_circle.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | yes | Hiwonder's code |
| oled | example | no | In the container: `ros2 launch example oled.launch.py` | It ends by itself; Ctrl+C in its terminal ends the programs started with it | no | Hiwonder's code |
| object_tracking (package app) | example | no | In the container: `ros2 launch app object_tracking_node.launch.py debug:=true` | /object_tracking/exit, then Ctrl+C in its terminal | yes | Hiwonder's code |
| color_detect | example | no | In the container: `ros2 launch example color_detect_node.launch.py enable_display:=true` | Ctrl+C in its terminal | no | Hiwonder's code |
| color_recognition | example | no | In the container: `ros2 launch example color_recognition_node.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| color_position | example | no | In the container: `ros2 launch example color_position.launch.py color:=red` | Ctrl+C in its terminal | yes | Hiwonder's code |
| color_track | example | no | In the container: `ros2 launch example color_track_node.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| apriltag_recognition | example | no | In the container: `ros2 launch example apriltag_recognition.launch.py` | Ctrl+C in its terminal | no | Hiwonder's code |
| apriltag_position | example | no | In the container: `ros2 launch example apriltag_position.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| apriltag_track | example | no | In the container: `ros2 launch example apriltag_track.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| ar | example | no | In the container: `ros2 launch example ar.launch.py model:=bicycle` | Ctrl+C in its terminal | no | Hiwonder's code |
| kcf | example | no | In the container: `ros2 launch example kcf.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| face_track | example | no | In the container: `ros2 launch example face_track.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| finger_trajectory | example | no | In the container: `ros2 launch example finger_trajectory.launch.py` | Ctrl+C in its terminal | no | Hiwonder's code |
| hand_detect | example | no | In the container: `ros2 launch example hand_detect.launch.py` | Ctrl+C in its terminal | no | Hiwonder's code |
| hand_gesture (package example) | example | no | In the container: `ros2 launch example hand_gesture.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| pose_control | example | no | In the container: `ros2 launch example pose_control.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| garbage_classification | example | no | In the container: `ros2 launch example garbage_classification.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| yolo_detect | example | no | In the container: `ros2 launch example yolo_detect.launch.py model_name:=yolo26n`, then call /yolo/start | Ctrl+C in its terminal | no | Hiwonder's code |
| yolo_detect_demo | example | no | In the container: `ros2 launch example yolo_detect_demo.launch.py model_name:=best` | Ctrl+C in its terminal | no | Hiwonder's code |
| prevent_falling | example | no | In the container: `ros2 launch example prevent_falling.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| cross_bridge | example | no | In the container: `ros2 launch example cross_bridge.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| track_and_grab | example | no | In the container: `ros2 launch example track_and_grab.launch.py color:=red` | Ctrl+C in its terminal | yes | Hiwonder's code |
| object_classification | example | no | In the container: `ros2 launch example object_classification.launch.py category:=shape` | Ctrl+C in its terminal | yes | Hiwonder's code |
| object_volume_measurement | example | no | In the container: `ros2 launch example object_volume_measurement.launch.py debug:=true` | Ctrl+C in its terminal | yes | Hiwonder's code |
| automatic_pick (package example) | example | no | In the container: `ros2 launch example automatic_pick.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| navigation_transport (package example) | example | no | In the container: `ros2 launch example navigation_transport.launch.py map:=map_01` | Ctrl+C in its terminal | yes | Hiwonder's code |
| intelligent_transport | example | no | In the container: `ros2 launch example intelligent_transport.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| Contest course (competition) | example | no | Not on the examined robot; it would be `ros2 launch competition competition.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| MoveIt 2 for the arm (robot_moveit_config) | example | no | On the other computer: `ros2 launch robot_moveit_config demo.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| Gazebo simulation (robot_gazebo) | example | no | On the other computer: `ros2 launch robot_gazebo worlds.launch.py` | Ctrl+C in its terminal | no | Hiwonder's code |
| Training of a YOLO detector | example | no | In the container: `python3 ~/third_party_ros2/yolo/train.py`, with the arguments that the manual gives | It ends by itself | no | Hiwonder's code |
| llm_control_move | voice-or-ai | no | In the container: `ros2 launch large_models_examples llm_control_move.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| llm_visual_patrol | voice-or-ai | no | In the container: `ros2 launch large_models_examples llm_visual_patrol.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| llm_color_track | voice-or-ai | no | In the container: `ros2 launch large_models_examples llm_color_track.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| vllm_with_camera | voice-or-ai | no | In the container: `ros2 launch large_models_examples vllm_with_camera.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| vllm_track | voice-or-ai | no | In the container: `ros2 launch large_models_examples vllm_track.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| vllm_navigation | voice-or-ai | no | In the container: `ros2 launch large_models_examples vllm_navigation.launch.py map:=map_01` | Ctrl+C in its terminal | yes | Hiwonder's code |
| vllm_navigation_transport | voice-or-ai | no | In the container: `ros2 launch large_models_examples vllm_navigation_transport.launch.py map:=map_01` | Ctrl+C in its terminal | yes | Hiwonder's code |
| automatic_pick (package large_models_examples) | voice-or-ai | no | In the container: `ros2 launch large_models_examples automatic_pick.launch.py debug:=pick`, then the same with debug:=place | Ctrl+C in its terminal | yes | Hiwonder's code |
| vllm_transport_dietitianl | voice-or-ai | no | Do not start it on this robot as delivered. | Ctrl+C in its terminal | yes | Hiwonder's code |
| Function calling (llm_control_progress) | voice-or-ai | no | In the container: `ros2 launch large_models_examples llm_control_progress.launch.py` | Ctrl+C in its terminal | yes | Hiwonder's code |
| voice_control_move (offline voice control) | voice-or-ai | no | In the container: `ros2 launch xf_mic_asr_offline voice_control_move.launch.py`. At power-on startup_check.py starts it by itself if a voice module is connected | Ctrl+C in its terminal | yes | Hiwonder's code |
| Stand-alone model demonstrations | voice-or-ai | no | In the container: `cd ~/large_models && python3 openai_llm_demo.py`, or another file of that folder | Ctrl+C in its terminal, or it ends by itself | no | Hiwonder's code |
| Tool (settings program) | desktop-tool | no | The icon Tool on the desktop, or in the container: `python3 ~/software/tool/main.py` | Close its window | no | Hiwonder's code |
| ROSpider (editor for stored motions, actionset_editor) | desktop-tool | no | The icon ROSpider on the desktop, or in the container: `python3 ~/software/actionset_editor/main.py` | Close its window | yes | Hiwonder's code |
| servo_tool | desktop-tool | no | In the container: `python3 ~/software/servo_tool/main.py` | Close its window | yes | Hiwonder's code |
| LAB_TOOL (color limits) | desktop-tool | no | In the container: `python3 ~/software/lab_tool/main.py` | Close its window | no | Hiwonder's code |
| collect_picture | desktop-tool | no | In the container: `python3 ~/software/collect_picture/main.py` | Close its window | no | Hiwonder's code |
| roLabelImg | desktop-tool | no | In the container: `python3 ~/software/roLabelImg/roLabelImg.py` | Close its window | no | Hiwonder's code |
<!-- END GENERATED -->

</details>

<details>
<summary>Program, launch file, what is left behind, and origin, for all 79 programs</summary>

<!-- BEGIN GENERATED table file=data/api/applications.yaml columns=name,kind,program,launch_file,after_leaving,origin,known_by notes=no -->
| Name | Kind | Program | Launch file | After leaving | Origin | Known by |
|---|---|---|---|---|---|---|
| Lidar (lidar_app) | phone-app-mode | app/lidar_controller | lidar_node.launch.py | Standard stance; the arm stays in the mode's pose. | custom (Hiwonder) | Hiwonder's code |
| Line Following (line_following) | phone-app-mode | app/line_following | line_following_node.launch.py | Standard stance; the arm stays in the mode's pose. | custom (Hiwonder) | Hiwonder's code |
| Auto Shooting (intelligent_kick) | phone-app-mode | app/intelligent_kick | intelligent_kick_node.launch.py | Standard stance; the arm stays in the mode's pose. | custom (Hiwonder) | Hiwonder's code |
| Gesture Control (hand_gesture) | phone-app-mode | app/hand_gesture and app/hand_trajectory | hand_gesture.launch.py | Standard stance; the arm stays in the mode's pose. | custom (Hiwonder) | Hiwonder's code |
| Robot Performance: balancing (self_balancing) | phone-app-mode | app/self_balancing | self_balancing_node.launch.py | Standard stance; the arm stays in its usual pose. | custom (Hiwonder) | Hiwonder's code |
| Robot Performance: dances (dance_1, dance_2, dance_3) | phone-app-mode | app/perform_actions | start_app.launch.py | Standing; after stop the robot jumps to the stored pose init_pose. | custom (Hiwonder) | Hiwonder's code |
| WonderNex (phone app) | remote-control | WonderNex, on an Android device or iPhone, not on the robot | does not apply | Standard stance, arm in its usual pose. | custom (Hiwonder) | Hiwonder's code |
| Robot Control (screen of the phone app) | remote-control | WonderNex, on a phone | does not apply | Standard stance, arm in its usual pose. | custom (Hiwonder) | Hiwonder's code |
| RoSpider Terminal (PC program) | remote-control | RoSpider Terminal 1.0.0, on a Windows computer | does not apply | Stance SLAM_POSE, which it asks for whenever a walking button is released. | custom (Hiwonder) | Hiwonder's code |
| Gamepad control (joystick_control) | remote-control | peripherals/joystick_control | joystick_control.launch.py | Standing. | custom (Hiwonder) | Hiwonder's code |
| Keyboard control (teleop_key_control) | remote-control | peripherals/teleop_key_control | teleop_key_control.launch.py | On leaving it sends a velocity of 0, which by the code does not end stepping; ask for the standard stance afterward. | custom (Hiwonder) | Hiwonder's code |
| Mapping in two dimensions | mapping-or-navigation | slam_toolbox/sync_slam_toolbox_node | slam.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| Mapping in three dimensions | mapping-or-navigation | rtabmap_slam/rtabmap | rtabmap_slam.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| Navigation on a floor map | mapping-or-navigation | Nav2, inside rclcpp_components/component_container_isolated | navigation.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| Navigation on a 3-D map | mapping-or-navigation | Nav2 and rtabmap_slam/rtabmap | rtabmap_navigation.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| SLAM (desktop icon) | mapping-or-navigation | /home/ubuntu/software/slam.sh, on the computer | slam.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| Navigation (desktop icon) | mapping-or-navigation | /home/ubuntu/software/navigation.sh, on the computer | navigation.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| forward_and_rorate | example | example/forward_and_rorate | forward_and_rorate.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| left_and_right | example | example/left_and_right | left_and_right.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| diagonally | example | example/diagonally | diagonally.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| speed_control | example | example/speed_control | speed_control.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| broken_line_walk | example | example/broken_line_walk | broken_line_walk.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| square_walk | example | example/square_walk | square_walk.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| tripod_gait | example | example/tripod_gait | tripod_gait.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| ripple_gait | example | example/ripple_gait | ripple_gait.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| body_ik | example | example/body_ik | body_ik.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| height_adjustment | example | example/height_adjustment | height_adjustment.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| posture_adjustment | example | example/posture_adjustment | posture_adjustment.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| body_wave | example | example/body_wave | body_wave.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| body_circle | example | example/body_circle | body_circle.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| oled | example | example/oled | oled.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| object_tracking (package app) | example | app/object_tracking | object_tracking_node.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| color_detect | example | example/color_detect | color_detect_node.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| color_recognition | example | example/color_recognition | color_recognition_node.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| color_position | example | example/color_position | color_position.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| color_track | example | example/color_track | color_track_node.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| apriltag_recognition | example | example/apriltag_recognition | apriltag_recognition.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| apriltag_position | example | example/apriltag_position | apriltag_position.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| apriltag_track | example | example/apriltag_track | apriltag_track.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| ar | example | example/ar | ar.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| kcf | example | example/kcf | kcf.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| face_track | example | example/face_track | face_track.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| finger_trajectory | example | example/finger_trajectory | finger_trajectory.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| hand_detect | example | example/hand_detect | hand_detect.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| hand_gesture (package example) | example | example/hand_gesture | hand_gesture.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| pose_control | example | example/pose_control | pose_control.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| garbage_classification | example | example/garbage_classification | garbage_classification.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| yolo_detect | example | example/yolo_node | yolo_detect.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| yolo_detect_demo | example | example/yolo_detect_demo | yolo_detect_demo.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| prevent_falling | example | example/prevent_falling | prevent_falling.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| cross_bridge | example | example/cross_bridge | cross_bridge.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| track_and_grab | example | example/track_and_grab | track_and_grab.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| object_classification | example | example/object_classification | object_classification.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| object_volume_measurement | example | example/object_volume_measurement | object_volume_measurement.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| automatic_pick (package example) | example | example/automatic_pick | automatic_pick.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| navigation_transport (package example) | example | example/navigation_transport | navigation_transport.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| intelligent_transport | example | example/intelligent_transport | intelligent_transport.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| Contest course (competition) | example | competition/competition | does not apply | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| MoveIt 2 for the arm (robot_moveit_config) | example | robot_moveit_config, launch file demo.launch.py, on another computer | does not apply | The arm stays where it is. | custom (Hiwonder) | Hiwonder's code |
| Gazebo simulation (robot_gazebo) | example | robot_gazebo, launch file worlds.launch.py, on another computer | does not apply | does not apply | custom (Hiwonder) | Hiwonder's code |
| Training of a YOLO detector | example | /home/ubuntu/third_party_ros2/yolo: xml2yolo_obb.py, train.py and export.py | does not apply | does not apply | custom (Hiwonder) | Hiwonder's code |
| llm_control_move | voice-or-ai | large_models_examples/llm_control_move | llm_control_move.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| llm_visual_patrol | voice-or-ai | large_models_examples/llm_visual_patrol | llm_visual_patrol.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| llm_color_track | voice-or-ai | large_models_examples/llm_color_track | llm_color_track.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| vllm_with_camera | voice-or-ai | large_models_examples/vllm_with_camera | vllm_with_camera.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| vllm_track | voice-or-ai | large_models_examples/vllm_track | vllm_track.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| vllm_navigation | voice-or-ai | large_models_examples/vllm_navigation | vllm_navigation.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| vllm_navigation_transport | voice-or-ai | large_models_examples/vllm_navigation_transport | vllm_navigation_transport.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| automatic_pick (package large_models_examples) | voice-or-ai | large_models_examples/automatic_pick | automatic_pick.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| vllm_transport_dietitianl | voice-or-ai | large_models_examples/vllm_transport_dietitianl | vllm_transport_dietitianl.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| Function calling (llm_control_progress) | voice-or-ai | large_models_examples/llm_control | llm_control_progress.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| voice_control_move (offline voice control) | voice-or-ai | xf_mic_asr_offline/voice_control_move.py | voice_control_move.launch.py | The robot's normal programs, stopped before the start, have to be started again. | custom (Hiwonder) | Hiwonder's code |
| Stand-alone model demonstrations | voice-or-ai | the .py files in /home/ubuntu/large_models | does not apply | does not apply | custom (Hiwonder) | Hiwonder's code |
| Tool (settings program) | desktop-tool | /home/ubuntu/software/tool/main.py, in the container | does not apply | does not apply | custom (Hiwonder) | Hiwonder's code |
| ROSpider (editor for stored motions, actionset_editor) | desktop-tool | /home/ubuntu/software/actionset_editor/main.py, in the container | does not apply | does not apply | custom (Hiwonder) | Hiwonder's code |
| servo_tool | desktop-tool | /home/ubuntu/software/servo_tool/main.py, in the container | does not apply | does not apply | custom (Hiwonder) | Hiwonder's code |
| LAB_TOOL (color limits) | desktop-tool | /home/ubuntu/software/lab_tool/main.py, in the container | does not apply | does not apply | custom (Hiwonder) | Hiwonder's code |
| collect_picture | desktop-tool | /home/ubuntu/software/collect_picture/main.py, in the container | does not apply | does not apply | custom (Hiwonder) | Hiwonder's code |
| roLabelImg | desktop-tool | /home/ubuntu/software/roLabelImg/roLabelImg.py, in the container | does not apply | does not apply | off the shelf, modified | Hiwonder's code |
<!-- END GENERATED -->

</details>

<details>
<summary>What each of the 79 programs listens to, sends to and needs, and its online service</summary>

<!-- BEGIN GENERATED table file=data/api/applications.yaml columns=name,kind,listens_to,sends_to,needs,online_service,known_by notes=no -->
| Name | Kind | Listens to | Sends to | Needs | Online service | Known by |
|---|---|---|---|---|---|---|
| Lidar (lidar_app) | phone-app-mode | /scan | /controller/cmd_vel; /controller/traveling; /servo_controller | the lidar | does not apply | Hiwonder's code |
| Line Following (line_following) | phone-app-mode | /depth_cam/rgb/image_raw; /scan | /controller/cmd_vel; /controller/traveling; /servo_controller; /line_following/image_result | the camera; the lidar; the color limits in /home/ubuntu/software/lab_tool/lab_config.yaml, for colors chosen by name | does not apply | Hiwonder's code |
| Auto Shooting (intelligent_kick) | phone-app-mode | /depth_cam/rgb/image_raw | /controller/cmd_vel; /controller/traveling; /servo_controller; /intelligent_kick/image_result | the camera; a ball; the program /arm_kinematics, whose services it waits for at its start and never calls; the color limits in /home/ubuntu/software/lab_tool/lab_config.yaml, for colors chosen by name | does not apply | Hiwonder's code |
| Gesture Control (hand_gesture) | phone-app-mode | /depth_cam/rgb/image_raw; /hand_trajectory/gesture; /hand_trajectory/points | /controller/cmd_vel; /controller/traveling; /servo_controller; /ros_robot_controller/set_buzzer; /hand_trajectory/image_result | the camera; the model file hand_landmarker.task in the package example | does not apply | Hiwonder's code |
| Robot Performance: balancing (self_balancing) | phone-app-mode | /ros_robot_controller/imu_raw | /servo_controller | the motion sensor | does not apply | Hiwonder's code |
| Robot Performance: dances (dance_1, dance_2, dance_3) | phone-app-mode | /controller/run_actionset, passed on as /perform_actions/actions; /arm_kinematics/set_pose_target | /servo_controller; /action_complete | free floor on all sides | does not apply | Hiwonder's code |
| WonderNex (phone app) | remote-control | pictures from /web_video_server: /depth_cam/rgb/image_raw, /line_following/image_result, /intelligent_kick/image_result and /hand_trajectory/image_result | /controller/traveling; /controller/pose_transform_euler; /controller/run_actionset; /servo_controller; the enter, exit, set_running and heartbeat services of the five modes; /lidar_app/set_param; the services set_target_color, get_target_color and set_threshold of line_following and intelligent_kick | a phone with Android 6.0 or later or an iPhone; the bridge /rosbridge_websocket and /web_video_server, which run after a normal start | does not apply | Hiwonder's code |
| Robot Control (screen of the phone app) | remote-control | pictures of /depth_cam/rgb/image_raw from /web_video_server | /controller/traveling; /controller/pose_transform_euler; /controller/run_actionset; /servo_controller | the phone app | does not apply | Hiwonder's code |
| RoSpider Terminal (PC program) | remote-control | does not apply | /controller/traveling; /controller/set_pose_euler | a Windows computer; the bridge /rosbridge_websocket, which runs after a normal start | does not apply | Hiwonder's code |
| Gamepad control (joystick_control) | remote-control | /ros_robot_controller/joy; /controller_manager/servo_states | /controller/cmd_vel; /controller/traveling; /controller/pose_transform_euler; /servo_controller; /ros_robot_controller/set_buzzer; /step_controller/cmd_param | the gamepad with its receiver on the control board | does not apply | Hiwonder's code |
| Keyboard control (teleop_key_control) | remote-control | the keyboard | /controller/cmd_vel; /step_controller/cmd_param | the walking program, which runs after a normal start; a screen, or a view of the robot's desktop: the launch file opens a terminal window of its own (xterm) | does not apply | Hiwonder's code |
| Mapping in two dimensions | mapping-or-navigation | /scan; /odom_rf2o and the motion sensor, for the movement | /map | the lidar; keyboard or gamepad to walk the robot | does not apply | Hiwonder's code |
| Mapping in three dimensions | mapping-or-navigation | /depth_cam/rgb/image_raw; /depth_cam/depth/image_raw; /scan | /map | the depth camera; the lidar; keyboard or gamepad to walk the robot | does not apply | Hiwonder's code |
| Navigation on a floor map | mapping-or-navigation | /scan; /goal_pose | /controller/cmd_vel | the lidar; a map in /home/ubuntu/ros2_ws/src/slam/maps | does not apply | Hiwonder's code |
| Navigation on a 3-D map | mapping-or-navigation | /depth_cam/rgb/image_raw; /depth_cam/depth/image_raw; /scan; /goal_pose | /controller/cmd_vel | the depth camera; the lidar; a map made with the 3-D mapping | does not apply | Hiwonder's code |
| SLAM (desktop icon) | mapping-or-navigation | does not apply | does not apply | a screen, or a view of the robot's desktop | does not apply | Hiwonder's code |
| Navigation (desktop icon) | mapping-or-navigation | does not apply | does not apply | a screen, or a view of the robot's desktop | does not apply | Hiwonder's code |
| forward_and_rorate | example | does not apply | /controller/traveling | free floor | does not apply | Hiwonder's code |
| left_and_right | example | does not apply | /controller/traveling | free floor | does not apply | Hiwonder's code |
| diagonally | example | does not apply | /controller/traveling | free floor | does not apply | Hiwonder's code |
| speed_control | example | does not apply | /controller/traveling | free floor | does not apply | Hiwonder's code |
| broken_line_walk | example | does not apply | /controller/traveling | free floor | does not apply | Hiwonder's code |
| square_walk | example | does not apply | /controller/traveling | free floor | does not apply | Hiwonder's code |
| tripod_gait | example | does not apply | /controller/traveling | free floor | does not apply | Hiwonder's code |
| ripple_gait | example | does not apply | /controller/traveling | free floor | does not apply | Hiwonder's code |
| body_ik | example | does not apply | /servo_controller | does not apply | does not apply | Hiwonder's code |
| height_adjustment | example | does not apply | /servo_controller | free floor | does not apply | Hiwonder's code |
| posture_adjustment | example | does not apply | /servo_controller | does not apply | does not apply | Hiwonder's code |
| body_wave | example | does not apply | /servo_controller | does not apply | does not apply | Hiwonder's code |
| body_circle | example | does not apply | /servo_controller | does not apply | does not apply | Hiwonder's code |
| oled | example | does not apply | /ros_robot_controller/set_oled | does not apply | does not apply | Hiwonder's code |
| object_tracking (package app) | example | /depth_cam/rgb/image_raw | /controller/cmd_vel; /controller/traveling; /servo_controller; /step_controller/cmd_param; /object_tracking/image_result | the camera; the color limits in /home/ubuntu/software/lab_tool/lab_config.yaml, for colors chosen by name | does not apply | Hiwonder's code |
| color_detect | example | /depth_cam/rgb/image_raw; /color_detect/set_param | /color_detect/color_info; /color_detect/image_result | the camera; the color limits in /home/ubuntu/software/lab_tool/lab_config.yaml; the file example/config/roi.yaml | does not apply | Hiwonder's code |
| color_recognition | example | /color_detect/color_info; /color_detect/image_result | /servo_controller; /ros_robot_controller/set_buzzer | the camera; a screen for the picture window; a colored block; the color limits in /home/ubuntu/software/lab_tool/lab_config.yaml | does not apply | Hiwonder's code |
| color_position | example | /color_detect/color_info; /color_detect/image_result | /servo_controller | the camera; a screen for the picture window; a colored block; the color limits in /home/ubuntu/software/lab_tool/lab_config.yaml | does not apply | Hiwonder's code |
| color_track | example | /color_detect/color_info; /arm_kinematics/set_pose_target | /servo_controller | the camera; a colored block; the color limits in /home/ubuntu/software/lab_tool/lab_config.yaml | does not apply | Hiwonder's code |
| apriltag_recognition | example | /depth_cam/rgb/image_raw; /depth_cam/rgb/camera_info | /apriltag_detect/apriltag_info; /apriltag_detect/image_result | the camera; a printed AprilTag | does not apply | Hiwonder's code |
| apriltag_position | example | /apriltag_detect/apriltag_info; /apriltag_detect/image_result | /servo_controller | the camera; a screen for the picture window; a printed AprilTag | does not apply | Hiwonder's code |
| apriltag_track | example | /apriltag_detect/apriltag_info; /apriltag_detect/image_result | /servo_controller; /controller/cmd_vel | the camera; a screen for the picture window; a printed AprilTag; free floor | does not apply | Hiwonder's code |
| ar | example | /depth_cam/rgb/image_raw; /depth_cam/rgb/camera_info | /ar/image_result | the camera; a screen for the picture window; a printed AprilTag | does not apply | Hiwonder's code |
| kcf | example | /depth_cam/rgb/image_raw | /servo_controller; /controller/cmd_vel; /controller/traveling | the camera; a screen and a mouse; two model files of the package large_models_examples, nanotrack_backbone_sim.onnx and nanotrack_head_sim.onnx | does not apply | Hiwonder's code |
| face_track | example | /depth_cam/rgb/image_raw; /arm_kinematics/set_pose_target | /servo_controller; /face_tracking/image_result | the camera | does not apply | Hiwonder's code |
| finger_trajectory | example | /depth_cam/rgb/image_raw | does not apply | the camera; a screen | does not apply | Hiwonder's code |
| hand_detect | example | /depth_cam/rgb/image_raw | does not apply | the camera; a screen; the model file hand_landmarker.task beside the program | does not apply | Hiwonder's code |
| hand_gesture (package example) | example | /depth_cam/rgb/image_raw | /servo_controller; /ros_robot_controller/set_buzzer | the camera; the stored motions | does not apply | Hiwonder's code |
| pose_control | example | /depth_cam/rgb/image_raw | /servo_controller; /ros_robot_controller/set_buzzer | the camera; a person standing in view | does not apply | Hiwonder's code |
| garbage_classification | example | /yolo/object_detect; /yolo/object_image | /servo_controller; /ros_robot_controller/set_buzzer; /yolo/start; /yolo/stop | the camera; the maker's waste cards on blocks; the model best_garbage_26, or best_garbage_11 with yolo:=yolo11; the stored motions garbage_pick and place_* | does not apply | Hiwonder's code |
| yolo_detect | example | /depth_cam/rgb/image_raw | /yolo/object_detect; /yolo/object_image | the camera; a model in example/example/yolo_detect/models, in the format of OpenVINO | does not apply | Hiwonder's code |
| yolo_detect_demo | example | /depth_cam/rgb/image_raw | /yolo_detect_demo/object_detect; /yolo_detect_demo/object_image | the camera; a .pt model file in /home/ubuntu/third_party_ros2/yolo | does not apply | Hiwonder's code |
| prevent_falling | example | /depth_cam/depth/image_raw | /servo_controller; /controller/cmd_vel | the depth camera; the distance of the floor, in example/config/plane_distance.yaml | does not apply | Hiwonder's code |
| cross_bridge | example | /depth_cam/depth/image_raw | /servo_controller; /controller/cmd_vel | the depth camera; a bridge; the distance of its surface, in example/config/bridge_plane_distance.yaml | does not apply | Hiwonder's code |
| track_and_grab | example | /depth_cam/rgb/image_raw; /depth_cam/depth/image_raw; /depth_cam/depth/camera_info; /arm_kinematics/get_current_pose; /arm_kinematics/set_pose_target | /servo_controller; /ros_robot_controller/set_buzzer | the depth camera; a colored block; the color limits in /home/ubuntu/software/lab_tool/lab_config.yaml | does not apply | Hiwonder's code |
| object_classification | example | /depth_cam/rgb/image_raw; /depth_cam/depth/image_raw; /depth_cam/depth/camera_info; /arm_kinematics/set_joint_value_target; /arm_kinematics/set_pose_target | /servo_controller; /ros_robot_controller/set_buzzer | the depth camera; the objects; the stored motions init, target_1, target_2 and target_3; the file /home/ubuntu/software/lab_tool/lab_config.yaml, which it opens at the start and does not use | does not apply | Hiwonder's code |
| object_volume_measurement | example | /depth_cam/rgb/image_raw; /depth_cam/depth/image_raw; /depth_cam/depth/camera_info; /arm_kinematics/set_joint_value_target | /servo_controller; /controller/traveling; /ros_robot_controller/set_buzzer | the depth camera; the objects | does not apply | Hiwonder's code |
| automatic_pick (package example) | example | /depth_cam/rgb/image_raw; /depth_cam/depth/image_raw; /arm_kinematics/set_pose_target | /servo_controller; /controller/cmd_vel; /controller/traveling; /step_controller/cmd_param | the depth camera; a red block; the color limits in /home/ubuntu/software/lab_tool/lab_config.yaml; the grip setting in example/config/automatic_pick_roi.yaml | does not apply | Hiwonder's code |
| navigation_transport (package example) | example | /depth_cam/rgb/image_raw; /depth_cam/depth/image_raw; /arm_kinematics/set_pose_target; /scan; /nav_goal | /servo_controller; /controller/cmd_vel; /controller/traveling; /step_controller/cmd_param; /nav_goal; /path_point; /navigate_to_pose (action) | the depth camera; the lidar; a stored map; a red block | does not apply | Hiwonder's code |
| intelligent_transport | example | /depth_cam/rgb/image_raw; /depth_cam/depth/image_raw; /arm_kinematics/set_pose_target; /scan; /nav_goal; /apriltag_detect/apriltag_info | /servo_controller; /controller/cmd_vel; /controller/traveling; /step_controller/cmd_param; /nav_goal; /path_point; /navigate_to_pose (action) | the depth camera; the lidar; the stored map map_03; a red block; a blue patch at each put-down place; a printed AprilTag of the family tag36h11, number 1 | does not apply | Hiwonder's code |
| Contest course (competition) | example | does not apply | does not apply | the package competition of the public code; TensorRT for its object detection, which the container lacks | does not apply | Hiwonder's code |
| MoveIt 2 for the arm (robot_moveit_config) | example | does not apply | the action /arm_controller/follow_joint_trajectory of the robot | a computer or virtual machine with ROS 2 and MoveIt; the maker's simulation package or the public code | does not apply | Hiwonder's code |
| Gazebo simulation (robot_gazebo) | example | does not apply | does not apply | a computer or virtual machine with ROS 2 and Gazebo; the maker's simulation package | does not apply | Hiwonder's code |
| Training of a YOLO detector | example | does not apply | does not apply | marked pictures in /home/ubuntu/my_data | does not apply | Hiwonder's code |
| llm_control_move | voice-or-ai | /vocal_detect/wakeup; /agent_process/result; /tts_node/play_finish | /tts_node/tts_text; /vocal_detect/enable_wakeup; /agent_process/set_model; /agent_process/set_prompt; /controller/traveling | a voice unit: six-microphone array or WonderEcho Pro; a loudspeaker; the internet; accounts of your own with the services; free floor | with ASR_LANGUAGE set to English: OpenAI; set to Chinese: Alibaba Cloud | Hiwonder's code |
| llm_visual_patrol | voice-or-ai | /vocal_detect/wakeup; /agent_process/result; /tts_node/play_finish | /tts_node/tts_text; /vocal_detect/enable_wakeup; /agent_process/set_model; /agent_process/set_prompt; /line_following/enter; /line_following/set_color; /line_following/set_running | a voice unit: six-microphone array or WonderEcho Pro; a loudspeaker; the internet; accounts of your own with the services; the camera; the lidar | with ASR_LANGUAGE set to English: OpenAI; set to Chinese: Alibaba Cloud | Hiwonder's code |
| llm_color_track | voice-or-ai | /vocal_detect/wakeup; /agent_process/result; /tts_node/play_finish | /tts_node/tts_text; /vocal_detect/enable_wakeup; /agent_process/set_model; /agent_process/set_prompt; /object_tracking/enter; /object_tracking/set_color; /object_tracking/set_running | a voice unit: six-microphone array or WonderEcho Pro; a loudspeaker; the internet; accounts of your own with the services; the camera | with ASR_LANGUAGE set to English: OpenAI; set to Chinese: Alibaba Cloud | Hiwonder's code |
| vllm_with_camera | voice-or-ai | /agent_process/result; /tts_node/play_finish; /depth_cam/rgb/image_raw | /tts_node/tts_text; /vocal_detect/enable_wakeup; /agent_process/set_model; /agent_process/set_prompt; /servo_controller | a voice unit: six-microphone array or WonderEcho Pro; a loudspeaker; the internet; accounts of your own with the services; the camera | with ASR_LANGUAGE set to English: OpenAI, and OpenRouter for pictures; set to Chinese: Alibaba Cloud, and StepFun for pictures | Hiwonder's code |
| vllm_track | voice-or-ai | /vocal_detect/wakeup; /agent_process/result; /tts_node/play_finish; /depth_cam/rgb/image_raw | /tts_node/tts_text; /vocal_detect/enable_wakeup; /agent_process/set_model; /agent_process/set_prompt; /servo_controller; /controller/cmd_vel | a voice unit: six-microphone array or WonderEcho Pro; a loudspeaker; the internet; accounts of your own with the services; the camera; two model files, nanotrack_backbone_sim.onnx and nanotrack_head_sim.onnx | with ASR_LANGUAGE set to English: OpenAI, and OpenRouter for pictures; set to Chinese: Alibaba Cloud, and StepFun for pictures | Hiwonder's code |
| vllm_navigation | voice-or-ai | /vocal_detect/wakeup; /agent_process/result; /tts_node/play_finish; /navigation_controller/reach_goal | /tts_node/tts_text; /vocal_detect/enable_wakeup; /agent_process/set_model; /agent_process/set_prompt; /navigation_controller/set_pose; /agent_process/set_vllm_content | a voice unit: six-microphone array or WonderEcho Pro; a loudspeaker; the internet; accounts of your own with the services; the camera; the lidar; a stored map; the names and positions of the places, written in the program | with ASR_LANGUAGE set to English: OpenAI, and OpenRouter for pictures; set to Chinese: Alibaba Cloud, and StepFun for pictures | Hiwonder's code |
| vllm_navigation_transport | voice-or-ai | /vocal_detect/wakeup; /agent_process/result; /tts_node/play_finish; /navigation_controller/reach_goal; /automatic_pick/action_finish; /automatic_pick/image_result | /tts_node/tts_text; /vocal_detect/enable_wakeup; /agent_process/set_model; /agent_process/set_prompt; /navigation_controller/set_pose; /automatic_pick/set_box; /automatic_pick/pick; /automatic_pick/place; /agent_process/set_vllm_content | a voice unit: six-microphone array or WonderEcho Pro; a loudspeaker; the internet; accounts of your own with the services; the camera; the lidar; a stored map; the names and positions of the places, written in the program | with ASR_LANGUAGE set to English: OpenAI, and OpenRouter for pictures; set to Chinese: Alibaba Cloud, and StepFun for pictures | Hiwonder's code |
| automatic_pick (package large_models_examples) | voice-or-ai | /depth_cam/rgb/image_raw; /depth_cam/depth/image_raw; /arm_kinematics/set_pose_target | /servo_controller; /controller/cmd_vel; /controller/traveling; /step_controller/cmd_param; /automatic_pick/image_result; /automatic_pick/action_finish | the depth camera; the object, boxed with the mouse | does not apply | Hiwonder's code |
| vllm_transport_dietitianl | voice-or-ai | /vocal_detect/wakeup; /agent_process/result; /tts_node/play_finish; /navigation_controller/reach_goal; /automatic_transport/action_finish; /automatic_transport/image_result | /tts_node/tts_text; /vocal_detect/enable_wakeup; /agent_process/set_model; /agent_process/set_prompt; /navigation_controller/set_pose; /automatic_transport/pick; /automatic_transport/place | a voice unit: six-microphone array or WonderEcho Pro; a loudspeaker; the internet; accounts of your own with the services; the camera; the lidar; a stored map | with ASR_LANGUAGE set to English: OpenAI; set to Chinese: Alibaba Cloud | Hiwonder's code |
| Function calling (llm_control_progress) | voice-or-ai | /vocal_detect/wakeup; /agent_process/result; /tts_node/play_finish | /tts_node/tts_text; /vocal_detect/enable_wakeup; /agent_process/set_model; /agent_process/set_prompt; /controller/traveling; /controller/cmd_vel; /servo_controller; /line_following/enter; /line_following/set_color; /line_following/set_running; /navigation_controller/set_pose | a voice unit: six-microphone array or WonderEcho Pro; a loudspeaker; the internet; accounts of your own with the services | with ASR_LANGUAGE set to English: OpenAI for speech, OpenRouter for text and pictures; set to Chinese: Alibaba Cloud | Hiwonder's code |
| voice_control_move (offline voice control) | voice-or-ai | /asr_node/voice_words; /awake_node/angle | /controller/cmd_vel; /controller/traveling; /servo_controller; /ros_robot_controller/set_buzzer | a voice unit: six-microphone array or WonderEcho Pro; for the array an application number and a speech model file of your own from iFLYTEK | unknown (read it from the robot while it is switched on) | Hiwonder's code |
| Stand-alone model demonstrations | voice-or-ai | does not apply | does not apply | the internet; accounts of your own with the services; for speech a voice unit and a loudspeaker | OpenAI, OpenRouter or Alibaba Cloud, by the file | Hiwonder's code |
| Tool (settings program) | desktop-tool | does not apply | does not apply | a screen, or a view of the robot's desktop | does not apply | Hiwonder's code |
| ROSpider (editor for stored motions, actionset_editor) | desktop-tool | does not apply | the control board, directly over /dev/rrc | a screen, or a view of the robot's desktop; no other program that reads the control board's port: the program itself silences the robot's driver, and button_scan.service on the computer only writes; the robot supported | does not apply | Hiwonder's code |
| servo_tool | desktop-tool | does not apply | the control board, directly over its serial port | a screen, or a view of the robot's desktop; no other program that reads the control board's port: the program itself silences the robot's driver, and button_scan.service on the computer only writes; only one servo connected when an ID is written | does not apply | Hiwonder's code |
| LAB_TOOL (color limits) | desktop-tool | /depth_cam/rgb/image_raw | does not apply | a screen, or a view of the robot's desktop; the camera | does not apply | Hiwonder's code |
| collect_picture | desktop-tool | /depth_cam/rgb/image_raw | does not apply | a screen, or a view of the robot's desktop; the camera | does not apply | Hiwonder's code |
| roLabelImg | desktop-tool | does not apply | does not apply | a screen, or a view of the robot's desktop | does not apply | Hiwonder's code |
<!-- END GENERATED -->

</details>

**Next:** [Python libraries](python-libraries.md) for the maker's code from which these programs are built, or [stored motions](stored-motions.md) for the names that the phone app, the hand signs and the examples play.

## Open questions

Because almost nothing here was run, you are the first to try what you start, so begin on a stand. The gap that matters most is whether a walk really goes on when
the phone or the program that started it disappears; until it is tested, expect that it does.

<!-- BEGIN GENERATED unknowns files=data/api/applications.yaml -->
**Read it from the robot while it is switched on** (1)

- `data/api/applications.yaml` voice-control-move, online service: the speech library of iFLYTEK recognizes the words on the robot; whether it also contacts that company was not established
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Start and leave a mode:** test on a stand whether a mode goes on moving the robot when the program that entered it ends or loses its connection.
- TODO(robot-on): **Start and leave a mode:** a tested script that enters a mode that does not walk, waits, and leaves it also on error, kept under `examples/`.
- TODO(robot-on): **Mapping and navigation:** whether mapping and navigation work on the examined robot; `/odom` does not follow the walking, see [known problems](../overview/known-problems.md).
- TODO(robot-on): run each program once on the examined robot, one at a time, on a stand with the feet clear, a hand at the power switch, and the hazards of its launch file read; change its `known_by` to measured. On the floor try only those that did on the stand what their page says, after the stop has been tested. Keep the edge examples `prevent_falling` and `cross_bridge` away from every edge, and hands away from the arm in the picking examples. Leave out `automatic_transport`, `transport_dietitianl` and `vllm_transport_dietitianl`, which must not be started as delivered.
- TODO(ask-maker): which programs differ in the kits with another computer.
- TODO(robot-on): **Phone app modes:** on a stand, open each of the six screens while a shell shows `/controller/traveling`, `/servo_controller` and `/controller/run_actionset`; then leave Robot Control and watch legs and arm. It settles whether the app works fully with this robot and what leaving the screen does.
- TODO(robot-on): **Phone app modes:** add the motion `clap` once as `clap` and once as `clap.d6a`, and play both on a stand. It settles which name works.
- TODO(robot-on): **Phone app modes:** walk with the app on a stand and switch the phone's Wi-Fi off. It settles whether the robot walks on.
- TODO(robot-on): **The PC program:** on a stand with the power switch in reach, move the height slider and then a tilt slider; start the program again and move the tilt slider first. It settles whether the body drops.
- TODO(robot-on): **Mapping and navigation:** with navigation running on a saved map and the robot standing, put a box 0.5 m in front of the lidar and look at `/local_costmap/costmap`. It settles whether the robot sees obstacles that are not on the map.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>21 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>65 places cited</summary>

  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/app/app/common.py, class Heart
  - src/driver/controller/controller/step_controller.py function cmd_vel
  - src/app/app/self_balancing.py
  - src/app/app/perform_actions.py
  - src/driver/controller/controller/move_controller.py function run_actionset_callback
  - src/driver/controller/controller/move_controller.py, function set_pose_euler_callback
  - src/driver/controller/controller/pose_transformer.py, function PoseTransformer (absolutely)
  - src/driver/controller/controller/step_controller.py, org_transform
  - src/driver/controller/controller/build_in_pose.py, DEFAULT_POSE_TRANSFORM
  - src/peripherals/peripherals/joystick_control.py
  - src/peripherals/launch/teleop_key_control.launch.py
  - src/slam/launch/slam.launch.py
  - src/slam/launch/rtabmap_slam.launch.py
  - src/navigation/launch/navigation.launch.py
  - src/navigation/launch/include/bringup.launch.py
  - src/navigation/launch/rtabmap_navigation.launch.py
  - src/driver/servo_controller/config/servo_controller.yaml, servo IDs of the leg joints
  - src/example/example/body_control/include/forward_and_rorate.py
  - src/example/example/body_control/include/left_and_right.py
  - src/example/example/body_control/include/diagonally.py
  - src/example/example/body_control/include/speed_control.py
  - src/example/example/body_control/include/broken_line_walk.py
  - src/example/example/body_control/include/square_walk.py
  - src/example/example/body_control/include/tripod_gait.py
  - src/example/example/body_control/include/ripple_gait.py
  - src/example/example/body_control/include/height_adjustment.py
  - src/example/example/body_control/include/posture_adjustment.py
  - src/example/example/body_control/include/body_wave.py
  - src/example/example/body_control/include/body_circle.py
  - src/example/example/body_control/include/oled.py
  - src/example/example/opencv_example/include/color_recognition_node.py
  - src/example/example/color_track/color_track_node.py
  - src/example/example/opencv_example/include/apriltag_recognition.py
  - src/example/example/opencv_example/include/apriltag_position.py
  - src/example/example/opencv_example/include/apriltag_track.py
  - src/example/example/opencv_example/include/ar.py
  - src/example/example/mediapipe_example/include/face_track.py
  - src/example/example/mediapipe_example/include/finger_trajectory.py
  - src/example/example/mediapipe_example/include/hand_detect.py
  - src/example/example/mediapipe_example/include/pose_control.py
  - src/example/example/rgbd_example/include/object_volume_measurement.py
  - src/example/example/navigation_transport/navigation_transport.py
  - src/example/example/intelligent_transport/intelligent_transport.py
  - src/competition/launch/competition.launch.py
  - src/simulations/robot_moveit_config/launch/demo.launch.py
  - src/large_models_examples/large_models_examples/vllm_with_camera.py
  - src/large_models_examples/large_models_examples/transport_dietitianl/vllm_transport_dietitianl.py
  - src/large_models_examples/large_models_examples/function_calling/llm_control.py the import lines
  - src/xf_mic_asr_offline/scripts/voice_control_move.py
  - src/example/example/rgbd_example/include/object_classification.py
  - src/app/app/common.py, class ColorPicker
  - src/peripherals/launch/joystick_control.launch.py
  - src/slam/launch/include/robot.launch.py joystick_control_launch
  - src/app/launch/hand_gesture.launch.py
  - src/app/launch/intelligent_kick_node.launch.py
  - src/app/launch/line_following_node.launch.py
  - src/app/launch/object_tracking_node.launch.py
  - src/app/launch/self_balancing_node.launch.py

  </details>

- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - page 55
  - page 57
- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2))

  <details>
  <summary>18 places cited</summary>

  - section 2.14
  - page 94
  - page 56
  - page 60
  - page 15
  - page 18
  - page 22
  - page 25
  - page 29
  - page 33
  - page 7
  - page 75
  - page 79
  - page 83
  - page 86
  - page 90
  - page 37
  - page 40

  </details>

- [Hiwonder's manual, chapter 3](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/3_LiDAR_Course.html) ([details](../overview/references.md#maker-manual-chapter-3)): pages 5, 7 and 9
- [Hiwonder's manual, chapter 5](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/5_Mapping_and_Navigation_Course.html) ([details](../overview/references.md#maker-manual-chapter-5))
  - page 10
  - page 14
  - page 36
  - page 42
- [Hiwonder's manual, chapter 6](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/6_ROS+OpenCV_Course.html) ([details](../overview/references.md#maker-manual-chapter-6))

  <details>
  <summary>10 places cited</summary>

  - page 43
  - page 29
  - page 9
  - page 24
  - page 15
  - page 34
  - page 38
  - page 19
  - page 49
  - page 3

  </details>

- [Hiwonder's manual, chapter 7](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/7_ROS+Machine_Learning_Course.html) ([details](../overview/references.md#maker-manual-chapter-7))

  <details>
  <summary>10 places cited</summary>

  - page 49
  - page 31
  - page 38
  - page 41
  - page 54
  - page 28
  - page 27
  - page 26
  - page 22
  - page 24

  </details>

- [Hiwonder's manual, chapter 8](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/8_Robotic_Arm_Vision_Applications.html) ([details](../overview/references.md#maker-manual-chapter-8))

  <details>
  <summary>10 places cited</summary>

  - page 14
  - page 10
  - page 25
  - page 29
  - page 34
  - page 41
  - page 47
  - page 18
  - page 19
  - page 5

  </details>

- [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-9)): page 11
- [Hiwonder's manual, chapter 10](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/10_Movelt_&_Gazebo_Simulation.html) ([details](../overview/references.md#maker-manual-chapter-10))
  - page 38
  - page 68
  - page 71
- [Hiwonder's manual, chapter 11](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/11_Large_AI_Model_Course.html) ([details](../overview/references.md#maker-manual-chapter-11))

  <details>
  <summary>13 places cited</summary>

  - section 11.2 and section 11.3
  - section 11.2.1
  - page 52
  - page 59
  - page 66
  - page 80
  - page 87
  - page 96
  - page 107
  - page 106
  - page 18
  - page 22
  - page 50

  </details>

- [Hiwonder's phone program (Android)](https://drive.google.com/drive/folders/1SzHDghipgb-eiQit991knCaPnlXYtHrh#WonderNex-V1.1.3.apk) ([details](../overview/references.md#maker-android-app))

  <details>
  <summary>7 places cited</summary>

  - section "SpiderLidarActivity"
  - section "SpiderLineFollowActivity"
  - section "SpiderObjTracking"
  - section "SpiderGestureActivity"
  - section "SpiderShowModeActivity"
  - section "SpiderControlActivity"
  - section "assets/ROSpider.db"

  </details>

- [Hiwonder's phone program (iPhone)](https://apps.apple.com/us/app/wondernex/id6474991135) ([details](../overview/references.md#maker-iphone-app)): section "version"
- [Hiwonder's PC program](https://drive.google.com/drive/folders/1bSe7b36dKtH4FgoWORtREqIzb5oGVoOl#RoSpider%20Terminal%20Setup%201.0.0.exe) ([details](../overview/references.md#maker-pc-program))
  - resources/app.asar, rospider.ts
  - section "rospider.ts"
- [Hiwonder's simulation package](https://drive.google.com/drive/folders/14vpqxGBRmrJOEMnqXS1iwp8ipDndMqwE#simulations.zip) ([details](../overview/references.md#maker-simulation-package))
  - section "robot_moveit_config"
  - section "robot_gazebo"
- [WonderEcho Pro command words](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#Command%20Word%20Broadcast%20Protocol%20English%20Template.xlsx) ([details](../overview/references.md#maker-wonderecho-pro-command-words))
- [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox/tree/2.6.8) ([details](../overview/references.md#slam-toolbox-source))
- [Nav2](https://github.com/ros-navigation/navigation2/tree/1.1.14) ([details](../overview/references.md#nav2-source)): nav2_costmap_2d/plugins/obstacle_layer.cpp, max_obstacle_height
- [Nav2 manual](https://docs.nav2.org/rolling/index.html) ([details](../overview/references.md#nav2-documentation))
- [rtabmap_ros](https://github.com/introlab/rtabmap_ros/tree/humble-devel) ([details](../overview/references.md#introlab-rtabmap-ros-source))
- [roLabelImg](https://github.com/cgvict/roLabelImg) ([details](../overview/references.md#cgvict-rolabelimg-source))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
