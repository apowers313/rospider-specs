<!--
title: Gamepad and keyboard programs
description: "How to write the two programs that drive the robot by hand -- every stick, button and key with the messages it sends, speeds, repeat, stop, arm mode, start-up, faults, and tests with expected messages."
part: rebuild
status: draft
order: 63
group: The robot programs
-->
# Gamepad and keyboard programs

Two small programs let a person drive the robot by hand. The gamepad program (`/joystick_control`) runs from power-on and turns sticks and buttons into commands for the legs, the body and the arm.
The keyboard program (`teleop_key_control`) walks and turns the robot with four keys, and somebody has to start it. The gamepad is bought; both programs you write yourself.
Neither moves a servo itself. They send messages to the walking program (`/controller`) and the servo program (`/controller_manager`), so your copies must send the same ones.
Remember: neither program stops the legs when you let go. The robot steps on the spot until somebody presses START or sends a stop.

This page rests on the two programs, read in full on the examined robot, and on runs of their code against stand-ins for ROS, which gave the expected messages under [Check your copy](#check-your-copy). No stick, button or key was tried on the robot. So you can write both programs from here, but how the robot answers them is not measured.

Read first: [ROS 2 basics](../api/ros2-basics.md) for nodes, topics and services, [walking](../api/walking.md) for what the messages do, and [small devices](small-devices-integration.md#gamepad) for how the gamepad reaches the computer.

<!-- BEGIN GENERATED hazards id=gamepad-moves-robot form=short -->
- HAZARD: The gamepad is live whenever the robot's programs run; a touched stick makes the robot walk. ([full text](../api/using-display-and-controls.md#gamepad))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

## The programs among their neighbors

The gamepad plugs into the control board, not into the computer, so its state comes through the board driver (`/ros_robot_controller`). In the drawing, look at the one arrow that brings the gamepad's state in, and at the three that carry commands out on five topics, which are named channels for messages.

```mermaid
flowchart TB
  P["gamepad"] --> B["board driver"]
  K["keyboard"] --> T["keyboard program"]
  B -->|"joy, 21 a second"| J["gamepad program"]
  J -->|"set_buzzer"| B
  J -->|"traveling, cmd_vel,<br/>pose_transform_euler"| W["walking program"]
  J -->|"servo_controller"| S["servo program"]
  S -->|"servo_states"| J
  T -->|"cmd_vel, cmd_param"| W
```

While a map is made, the gamepad program also sends one `cmd_param` message, at its start. The drawing leaves it out.

## How it works: one push of the stick

You push the left stick ahead. About 21 times a second the board driver sends a message with the state of all sticks and buttons, and in this one axis 1 stands at 0.6. The gamepad program sees that the axis is outside its dead zone of 0.1, the range that counts as "not touched".
It notes "ahead, large step, tripod gait". A gait is the order in which the feet take turns: in the tripod gait three feet step together, in the ripple gait one after the other.

At the end of the same message the program sends two commands. The first is a `Traveling` message with gait 12, which moves nothing and only stores the gait, the step height and the step time. The second is a `Twist`, a message with speeds, here 0.075 m/s ahead.
While you hold the stick, the same pair goes out again with every message. When you let go, one last pair goes out with speed 0, and then nothing more.

The other controls work in the same way. The right stick turns the robot and moves the body up and down. The buttons have two modes: in body mode they walk, turn and tilt, and in arm mode they move the arm's servos. START stops the legs, and SELECT with START changes the mode.

This has three consequences:

- How far you push makes no difference, only the direction does.
- A held button acts again with every message. In arm mode, 10 counts for each message are about 210 counts a second. A count is the servo's unit of position, and [1000 counts are 240 degrees](../api/manipulator.md).
- The last command after you let go is a velocity of zero, which is not a stop. The legs go on [stepping on the spot](../api/walking.md#controllercmd_vel-topic).

How this is known: Hiwonder's code, not tried on the robot. The rate of the messages was measured on 2026-12-28.

## What you need

Both programs belong to the ROS package `peripherals`, whose [files and program names](launch-tree.md#package-files) are on another page. Python and `rclpy` are those of the [walking program](walking-program.md#what-you-need). Beyond ROS 2 the programs need only parts of the robot's own packages and one terminal window:

| What | Used for | Where it comes from |
|---|---|---|
| a gamepad with its receiver | the sticks and buttons | bought; see [which receiver fits](small-devices-integration.md#which-receiver-fits) |
| message types `CmdParam` (`interfaces`), `Traveling`, `TransformEuler` (`kinematics_msgs`), `BuzzerState` (`ros_robot_controller_msgs`), `ServosPosition`, `ServoStateList` (`servo_controller_msgs`) | the commands and the servo positions | [interface definitions](interface-definitions.md) |
| service types `Trigger` (`std_srvs`), `SetRobotPose`, `GetRobotPose` (`arm_kinematics_msgs`), `SetPose1` (`kinematics_msgs`) | waiting for other programs [at the start](#at-the-start) | the same page |
| the helper class `controller.controller_client` | sending the walking commands | [its description](walking-program-commands.md#the-class-controllerclient) |
| `xterm` 372 | the window of the keyboard program | a package of the container's Ubuntu system |

How this is known: Hiwonder's code; the version of `xterm` from the [list of packages](../evidence/2026-12-29-computer-and-container/container-packages.txt) in the container of the examined robot.

## The gamepad program

This is the larger of the two. The program is `joystick_control` of `peripherals`, and [`joystick_control.launch.py`](launch-tree.md#motion-launch-files), the file that starts it, hands over its parameters.
Its process holds two nodes, the units that show up in ROS under names of their own. `/joystick_control` does the work. `/controller_client` belongs to the helper class and only sends the walking commands.

### Interfaces

A copy fits the other programs if it uses these names and types. A name without a slash in front is relative: it moves along when the program is started in a [name space](../api/ros2-basics.md#names-and-name-spaces). Every queue holds one message, except where the table says 10.

| Name | Type | Node, direction |
|---|---|---|
| `ros_robot_controller/joy` | `sensor_msgs/msg/Joy` | `/joystick_control` listens |
| `/controller_manager/servo_states` | `servo_controller_msgs/msg/ServoStateList` | `/joystick_control` listens, queue 10 |
| `controller/traveling` | `kinematics_msgs/msg/Traveling` | `/controller_client` sends |
| `controller/cmd_vel` | `geometry_msgs/msg/Twist` | `/controller_client` sends; the launch file may rename it |
| `controller/pose_transform_euler` | `kinematics_msgs/msg/TransformEuler` | `/controller_client` sends |
| `/servo_controller` | `servo_controller_msgs/msg/ServosPosition` | `/joystick_control` sends |
| `ros_robot_controller/set_buzzer` | `ros_robot_controller_msgs/msg/BuzzerState` | `/joystick_control` sends |
| `/step_controller/cmd_param` | `interfaces/msg/CmdParam` | `/joystick_control` sends, only with `slam` |
| `/joystick_control/init_finish` | `std_srvs/srv/Trigger` | `/joystick_control` offers this service; answers `success` true |

`/controller_client` also opens four publishers that this program never uses: `controller/set_leg_absolute`, `controller/set_leg_relatively`, `controller/run_actionset` and `controller/set_pose_euler`. They show in the list of ROS connections. Leave them out unless you want an equal list.

Three parameters come from the launch file. Only `slam`, which map making sets to true, changes much:

| Parameter | Default in the launch file | Effect |
|---|---|---|
| `slam` | false | true: takes the mapping stance at the start and other poses on START |
| `rtabmap` | true | chooses between two arm poses on START, only with `slam` |
| `init` | true | none |

### At the start

The program begins to listen early but acts only when the servo, arm and walking programs are ready. It does these steps:

1. Set the [state](#the-state-it-keeps) to its start values.
2. Read `slam` and `rtabmap`. The program declares no parameter itself. Its node is made with the two options `allow_undeclared_parameters` and `automatically_declare_parameters_from_overrides`, so the three from the launch file appear in the parameter list. Without the launch file they do not exist and count as false.
3. Open publishers and subscriptions.
4. Wait without a time limit, one after the other, until these services exist: `/controller_manager/init_finish` and `/arm_kinematics/init_finish` (`Trigger`), `/arm_kinematics/set_pose_target` (`SetRobotPose`), `/arm_kinematics/get_current_pose` (`GetRobotPose`). None of them is ever called.
5. Make the second node. It waits in the same way for `controller/set_pose_1` (`SetPose1`). Nobody runs the event loop of this node, so it can send, but its own parameter services do not answer (inferred).
6. Offer `/joystick_control/init_finish` and write `joystick start` to the log, at the level INFO and in bold green like the [servo program's `start`](servo-program.md#start).
7. Only if `slam` is true, send one `CmdParam`: `pose` `DEFAULT_POSE_M`, `gait` 2, `height` 20, `period` 1.0. **The legs move at once** into this stance, [the standard one with the body 25 mm higher](../api/stored-motions.md). Velocity walking uses the other three values until the gamepad sends its own.
8. Work through messages with several threads. The messages of the gamepad still come one at a time.

The two arm services in step 4 suggest that the gamepad once moved the arm along straight lines. The function for that is still in the original, but nothing calls it.

### The state it keeps

A gamepad message says only what is pressed now. Everything else the program must remember from one message to the next:

| Remembered | Start | Changed by |
|---|---|---|
| mode: body or arm | body | SELECT and START |
| gait for walking: 1 ripple, 2 tripod | 1 | sticks set 2; arrow keys, X and B set 1 |
| step height | 10 mm | R1, R2 |
| step time | 1.0 s | L1, L2 |
| direction (rad, 0 ahead, left positive), step length (m), turn (rad) | 0 | sticks, arrow keys, X, B |
| "stopped by START" | no | START sets it; the controls of [this list](#stopping-with-start) clear it |
| "a walking command waits" | no | walking and setting controls set it; sending clears it |
| servo counts | unknown | `servo_states`: the list of `position` in the order of the message |
| last axes and buttons | all 0 | every message, at its end |

The two marks in quotes decide whether the legs move. A control sets "a walking command waits", and at the end of the message the program sends that command, unless the robot is "stopped by START".

The counts of the arm servos, numbers 19 to 24, are taken from places 19 to 24 of the list. So the program relies on these six standing last and in order, as [the servo program](servo-program.md#reported-states) sends them. The leg servos before them are not in the order of their numbers.

### On each gamepad message

Each message runs once through the same six steps. It has 8 axes and 16 buttons, both counted from 0, and [small devices](small-devices-integration.md#what-must-arrive-at-the-computer) says which control stands at which place. The original relies on these numbers. A message with fewer than 8 axes ends the program with an error, and with fewer than 16 buttons the arrow keys act as other buttons. The board driver never sends such a message, but a test program might. In yours ignore it.

1. Turn axes 6 and 7 into four more buttons. Axis 6 above 0.5 is "arrow left", below -0.5 "arrow right". Axis 7 above 0.5 is "arrow up", below -0.5 "arrow down".
2. If any axis differs from the last message, or any axis is above 0.1 in size, do the [axes step](#axes).
3. Compare each button with the last message: pressed (was 0, is 1), held (was 1, is 1), released (was 1, is 0) or at rest. Unless it is at rest, do its action for the present mode, [body](#buttons-in-body-mode) or [arm](#arm-mode). Keep this order: A, B, X, Y, L1, R1, START, arrow left, right, up, down.
4. If a walking command waits and the robot is not "stopped by START", send [the walking command](#the-walking-command) and clear the mark.
5. If a body move was asked for, send [the body move](#the-body-move) and clear it.
6. Remember axes and buttons.

Places 8 and 9 of the buttons count as L2 and R2, pressed or held, and come between R1 and START in step 3. You will not see this on the robot, because the board driver never fills them. It reports L2 and R2 as axes.

An error does not end the program. It is written to the log at the level ERROR, with only the text of the error and not the name of the action, and only the present action is lost: in step 3 the action of one button, in step 2 the whole axes step. This shows in arm mode before the first `servo_states` message, when the counts are still unknown. An arm button then does nothing,
and L2 or R2 also silences the sticks for as long as it is held.

### Axes

This is step 2 of the list above, and it works the same in both modes, except for what L2 and R2 do. A stick value below 0.1 in size counts as 0, while 0.1 itself counts as pushed. In this order:

1. If L2 (axis 5) equals 1, do the action of L2. If R2 (axis 4) equals 1, do the action of R2. So both act with every message while they are held.
2. If the left stick or the sideways right stick (axis 2) is not 0, clear "stopped by START", set gait 2, and let a walking command wait.
   - Left stick not 0: step length 0.15 m, direction = `atan2(left stick sideways, left stick ahead)`. Otherwise step length 0.
   - Right stick sideways above 0 (left): turn +25 degrees; below 0: turn -25 degrees; otherwise 0.
3. If all three are 0, the robot is not "stopped by START", and step length or turn is not 0: set direction, step length and turn to 0, and let a walking command wait. This is the last pair that goes out when you let go.
4. Right stick up (axis 3 above 0): body move z +5 mm; down: z -5 mm. Both clear "stopped by START" and act with every message.

### Buttons in body mode

After the start the program is in body mode, where the buttons walk with small steps, tilt the body and change how it walks. "P" means pressed, "H" held.

| Button | On | Action | A walking command waits |
|---|---|---|---|
| Arrow up, down, left, right | P, H | gait 1, step length 0.08 m, direction 0, 180, 90, 270 degrees | yes |
| the same | released | step length 0 | yes |
| X | P, H | gait 1, turn +15 degrees | yes |
| B | P, H | gait 1, turn -15 degrees | yes |
| X, B | released | turn 0 | yes |
| Y | P, H | body move: pitch (tilt forward or back) +2 degrees | no |
| A | P, H | body move: pitch -2 degrees | no |
| L1 | P, H | step time 0.1 s shorter, not below 0.8 | yes |
| L2 | each message | step time 0.1 s longer, not above 3.0 | yes |
| R1 | P, H | step height 2 mm more, not above 80 | yes |
| R2 | each message | step height 2 mm less, not below 14 | yes |

The arrow keys and X, B, Y, A clear "stopped by START" when they are pressed or held. L1, L2, R1 and R2 do not. Three results of the table are easy to miss:

- **The first press of R2 raises the step.** Each limit holds in one direction only. The start value of 10 mm lies below the lower limit, so R2 gives 14, while the first press of R1 gives 12.
- **L1, L2, R1 and R2 can start the legs.** They let a walking command wait even if the robot stands. Its velocity is zero, and a standing robot then begins to step on the spot.
- **X or B turns beside an arrow key only because the order is kept.** The arrow keys are axes too, so step 3 of the axes sets the turn to 0 with every message. The button sets it again afterward.

### The walking command

When a walking command waits, the program sends a pair, always in this order. The walking program takes gait, height and time only from the first message, and the speed only from the second.

1. `Traveling` with `gait` = 10 + gait (11 or 12), `height` = step height, `time` = step time, and the fixed values `stride` 30, `direction` 0, `rotation` 0, `steps` 1, `interrupt` true, `relative_height` false. With these gait numbers it moves nothing.
2. `Twist`, with d the direction, L the step length in m, w the turn in rad and T the step time in s:

   `linear.x = cos(d) L / (2 T)`, `linear.y = sin(d) L / (2 T)`, `angular.z = w / (2 T)`

All that is held at the same time goes into one command, so curves can be driven. Because T divides, a shorter step time makes every movement faster:

| Control | At step time 0.8 s | 1.0 s (start) | 3.0 s |
|---|---|---|---|
| Left stick, any direction | 0.09375 m/s | 0.075 m/s | 0.025 m/s |
| Arrow keys | 0.05 m/s | 0.04 m/s | 0.01333 m/s |
| Right stick sideways | 0.27271 rad/s | 0.21817 rad/s | 0.07272 rad/s |
| X, B | 0.16362 rad/s | 0.1309 rad/s | 0.04363 rad/s |

All of these lie within [the limits of the walking program](walking-program-commands.md#walk-at-a-velocity-controllercmd_vel), so it cuts none of them. How fast the robot really moves is on [walking](../api/walking.md). Why the maker halves the speed is not known.

### The body move

Height and tilt go out as a message of their own, so they work beside a walk. It is one `TransformEuler` with `translation` (0, 0, z) in mm, `rotation` (0, pitch, 0) in rad and `duration` 0.1 s. Two degrees are 0.0349066 rad. By the code a pitch above 0 [raises the front](walking-program-leg-geometry.md#shifting-and-tilting-the-body), so Y lifts the front of the body and A lowers it (not tried on the robot). The [helper class](walking-program-commands.md#the-class-controllerclient) takes the two as sequences of three floating-point numbers, (x, y, z) and (roll, pitch, yaw).

Moves of the stick and of Y or A in the same message go out together. If Y and A are both held, Y wins because it is looked at last. The gamepad program limits nothing. The walking program adds the moves up and
[refuses more than its limits](../api/walking.md#controllerpose_transform_euler-topic).

### Stopping with START

START is the gamepad's only stop. It takes a stance, puts the arm in its rest pose and blocks further walking commands. The arm gets there within a second, so keep your hands clear of it.

START acts when it is pressed, not while it is held. If SELECT was *not* down in the message before, the program does this, in both modes:

1. Send `Traveling` with `gait` -2, the standard stance, or with `slam` -1, [the stance `SLAM_POSE`](walking-program-commands.md#walk-a-number-of-steps-controllertraveling). `time` is 1.0, `steps` 0, `stride` 30, `height` 15, the rest as in the walking command.
2. Send `ServosPosition` to `/servo_controller`: `duration` 1.0, `position_unit` `pulse`, servos 19 to 24. Only mapping with `rtabmap` has another arm pose:

   | `slam` | `rtabmap` | 19 | 20 | 21 | 22 | 23 | 24 |
   |---|---|---|---|---|---|---|---|
   | false | any | 500 | 720 | 130 | 150 | 500 | 500 |
   | true | false | 500 | 720 | 130 | 150 | 500 | 500 |
   | true | true | 500 | 810 | 180 | 150 | 500 | 500 |

3. Beep once. A beep is a `BuzzerState` with `freq` 2100, `on_time` 0.15, `off_time` 0.01 and `repeat` 1, or `repeat` 2 for two beeps.
4. Set "stopped by START". START does not change the mode.

From now on no walking command goes out until a control clears the block. In both modes either stick does. In body mode an arrow key, X, B, Y or A does too. In arm mode the arrow keys and letters move only the arm and leave the block in place.

Let go of the stick before you press START. If it is still held, the next message, 50 ms later, clears the block and the robot walks again. If it is let go in just that next message, the block stays, but direction, step length and the waiting command stay too.
Then the next control that clears the block sends the robot off [at the old speed](#after-start-a-later-button-on-the-gamepad-can-start-the-legs).

### Arm mode

If SELECT was down in the message before, START changes the mode instead: from body to arm with two beeps, from arm to body with one. SELECT and START pressed within one and the same message count as START alone. Changing the mode moves nothing.

In arm mode the buttons move [the six arm servos](../api/manipulator.md). Every press, and every message while held, sends one servo to its last commanded count plus or minus 10, with `position_unit` `pulse`:

| Button | Servo | Step | `duration` |
|---|---|---|---|
| Arrow up, down | 20 | -10, +10 | 0.05 s |
| Arrow left, right | 19 | +10, -10 | 0.05 s |
| L1, L2 | 21 | -10, +10 | 0.05 s |
| R1, R2 | 22 | +10, -10 | 0.05 s |
| X | 23 | -10 | 0.05 s |
| B | 23 | +10 | 0.01 s, which the servo program raises to 0.02 |
| Y, A | 24 | +10, -10 | 0.05 s |

Nothing here limits the counts. The servo program cuts them to 0 and 1000.

### At the stop and on failure

The program acts only when a message comes, and it has no time limit. So whatever ends the messages leaves the last velocity in force:

- **The program ends.** Nothing is sent, and a robot that was walking walks on.
- **The messages stop.** No command is sent any more, and the robot walks on in the same way.
- **The gamepad loses its receiver.** What arrives then depends on the control board and is not known.

Faults that show while the program runs are under [limits and known problems](#limits-and-known-problems).

How this is known, for the whole gamepad program: Hiwonder's code (`joystick_control.py`, `controller_client.py`), read on the robot; the public copy is the same. The poses, speeds and order of the messages were checked by running the code against stand-ins for ROS, with 60 000 random gamepad messages in both modes.

## The keyboard program

The keyboard program sends the same kind of velocity command without a gamepad. You start it by hand, and [the maker's mapping script `slam.sh`](../software/scripts.md#mapping-and-navigation) starts it along with map making.
`teleop_key_control.launch.py` has no arguments. It runs the program `teleop_key_control` of `peripherals` in a window of its own (`xterm -e` in front of the command), under the node name `teleop_key_control`, with output to the screen. Without the launch file the node is named `teleop_control`.

The program sends `geometry_msgs/msg/Twist` on `controller/cmd_vel` and `interfaces/msg/CmdParam` on `/step_controller/cmd_param`, both with queue 1. It has no parameters and offers no service. It does these steps:

1. Remember the settings of the terminal. Without a terminal the program ends here with an error.
2. Wait without a time limit for the service `/controller_manager/init_finish`.
3. Send one `CmdParam`: `pose` `DEFAULT_POSE_M`, `gait` 2, `height` 20, `period` 1.0. **The robot takes the higher stance at once.**
4. Print a short help: a title, the note to hold a key down, what each of the four keys does, and that Ctrl-C ends the program. Nothing reads it, so the wording is yours.
5. Repeat until Ctrl-C:
   1. [Read a key](#how-a-key-is-read): wait up to 0.1 s for one character.
   2. `w`: forward speed 0.04 m/s. `s`: -0.04 m/s. `a`: turning rate 0.2 rad/s (left). `d`: -0.2 rad/s. No character within 0.1 s: both 0. Any other key: no change. Ctrl-C (character 3): leave the loop.
   3. Send a `Twist` with both values if one of them has changed since the last round, or if the turning rate is not 0.
6. After the loop send a `Twist` of zeros, and give the terminal its settings back. Any error in the loop is printed and ends it in the same way.

The public copy walks at 0.06 m/s instead of 0.04 and waits 0.5 s after each command that it sends.

### What the driver notices

Step 5 has three effects on the person at the keys. Forward and turn are kept apart until a pause of 0.1 s, so `w` followed by `a` within that time walks a curve to the left.

A held key does not give a steady walk at first. The program sees single characters, and after the first one most keyboards wait longer than 0.1 s before they repeat. So the robot gets the speed, then zero, then the speed again.

A forward speed is sent once and not repeated, while a turn is sent with every character. This matters if you give your walking program a time limit for velocities, as [advised there](walking-program.md#what-a-rebuild-should-not-copy-and-what-it-must). A walk ahead would then stop too early, so let your keyboard program repeat the speed.

**Ctrl-C does not end the program.** It ends the loop, but the node goes on running and the window stays open. Only a second Ctrl-C ends it. In both cases the last command is a velocity of zero, so a walking robot steps on the spot. To make it stand, send a [stop](../api/walking.md#stop-the-robot).

### How a key is read

Reading a key without Enter needs the terminal's raw mode, in which each character is handed over at once and Ctrl-C arrives as a plain character. The original uses the usual Python recipe: `tty.setraw` with its default, `select` on the terminal for 0.1 s, then `sys.stdin.read(1)`, then the old settings with `TCSADRAIN`.

Single keys work at the pace of a hand or of a keyboard's repeat, because nearly all time is spent waiting in `select`. Two features of the recipe show when several characters arrive at once:

- `tty.setraw` throws away what is waiting in the terminal at that moment.
- `read(1)` takes all characters that have arrived into Python's own store and hands out the first. `select` does not see the store. So the round after gives "no character", and the second character is handed out only when a later key is pressed. That later key itself is then thrown away.

An arrow key shows the fault, because it arrives as three characters. After one press of an arrow key the next two keys are swallowed, and a Ctrl-C among them as well. **Do not copy this.** Read one byte with `os.read`, call `tty.setraw` with `TCSADRAIN`, and nothing is lost or late.

Between two rounds the terminal is in its normal mode for a moment. A Ctrl-C that falls there arrives not as character 3 but as the interrupt signal. The loop ends then too, but the same signal shuts ROS down, and a publisher that sends after that raises an error.
So the last zero most likely does not go out, the program ends with that error, and **the robot walks on at its last speed** (inferred).

A copy that leaves the terminal in raw mode for the whole loop has no such moment. The interrupt signal can still come from outside, for example by Ctrl-C in the shell that started the launch file. To be safe there too, switch off ROS's own signal handling (`signal_handler_options` of `rclpy.init`), send the stop, and only then shut ROS down (not tried).

How this is known, for the whole keyboard program: Hiwonder's code (`teleop_key_control.py`), read on the robot; what the signal does from the [rclpy source](../overview/references.md#ros2-rclpy-source), its files for the publisher and the signal handler; its loop was run on a terminal made by a program, with stand-ins for ROS. Not tried on the robot.

## Constants

These are the numbers that set how both programs feel to drive, gathered from the sections above. The poses and the beep stand under [stopping with START](#stopping-with-start).

| Constant | Value |
|---|---|
| Dead zone of the sticks; threshold of the arrow keys | 0.1; 0.5 |
| Large step and turn (sticks) | 0.15 m, 25 degrees |
| Small step and turn (arrow keys, X, B) | 0.08 m, 15 degrees |
| Step time: start, step, limits | 1.0, 0.1, 0.8 to 3.0 s |
| Step height: start, step, limits | 10, 2 mm; never raised above 80 nor lowered below 14 mm |
| Body height step, tilt step, time | 5 mm, 2 degrees, 0.1 s |
| Arm step, time | 10 counts, 0.05 s (B: 0.01 s) |
| Keyboard: forward, turn, pause | 0.04 m/s, 0.2 rad/s, 0.1 s |

How this is known: Hiwonder's code.

## Check your copy

Now compare your programs with the originals, message by message. Test without the robot, because the same messages would make it walk. The tables describe the original.
If your copy stops the legs on release or clears the waiting command on START, as [advised](#what-a-rebuild-should-not-copy), the rows marked "advice" differ in the way told there. All others must still agree.

### Test the gamepad program

Start stand-ins for the five services. Send one `servo_states` message, once and not again, with the counts of the start pose at the end of the list (19: 500, 20: 720, 21: 130, 22: 150, 23: 500, 24: 500). Then publish `Joy` messages and record what comes out.

Each row starts from a new program. The messages of a row are separated by semicolons, and "rest" is a message of all zeros. `T(g, h, t)` stands for a `Traveling` with this gait, height and time, and `V(x, y, z)` for a `Twist` with `linear.x`, `linear.y`, `angular.z`. The first table drives the legs and the body:

| Messages in | Messages out |
|---|---|
| axis 1 = 0.09 | nothing |
| axis 1 = 0.11; the same; rest; rest (advice) | T(12, 10, 1.0) V(0.075, 0, 0); the same; T(12, 10, 1.0) V(0, 0, 0); nothing |
| axes 0, 1, 2 = 1 | T(12, 10, 1.0) V(0.05303, 0.05303, 0.21817) |
| axis 1 = 1; axis 1 = 1 and button 6 | T(12, 10, 1.0) V(0.075, 0, 0); T(12, 10, 0.9) V(0.08333, 0, 0) |
| axis 4 = 1 (R2); the same; rest | T(11, 14, 1.0) V(0, 0, 0); the same; nothing |
| button 7 (R1); the same | T(11, 12, 1.0) V(0, 0, 0); T(11, 14, 1.0) V(0, 0, 0) |
| axis 7 = 1; rest (advice) | T(11, 10, 1.0) V(0.04, 0, 0); T(11, 10, 1.0) V(0, 0, 0) |
| axis 6 = 1 and button 3 (X); rest (advice) | T(11, 10, 1.0) V(0, 0.04, 0.1309); T(11, 10, 1.0) V(0, 0, 0) |
| axis 7 = -1 and button 0 (A) | T(11, 10, 1.0) V(-0.04, 0, 0) and a body move: pitch -0.0349 |
| axis 6 = -1 and button 1 (B) | T(11, 10, 1.0) V(0, -0.04, -0.1309) |
| axes 0, 1, 2 = -1 | T(12, 10, 1.0) V(-0.05303, -0.05303, -0.21817) |
| button 6 (L1), three messages | step time 0.9; 0.8; 0.8, each with gait 11, height 10 and V(0, 0, 0) |
| axis 5 = 1 (L2), 25 messages | the last: T(11, 10, 3.0) V(0, 0, 0) |
| button 7 (R1), 40 messages | the last: T(11, 80, 1.0) V(0, 0, 0) |
| axis 3 = 0.5; the same; rest; axis 3 = -1 | body move z +5; z +5 again; nothing; z -5 |
| button 4 (Y) and axis 3 = 1 | one body move: z +5, pitch 0.0349 |

The second table covers START, arm mode and the start with `slam`. "In arm mode" means that the mode was changed first:

| Messages in | Messages out |
|---|---|
| button 11 (START); the same; rest; button 6 (L1) | T(-2, 15, 1.0) with `steps` 0, the arm pose, one beep; nothing; nothing; nothing |
| axis 1 = 1; axis 1 = 1 and button 11; rest; button 4 (Y) (advice) | T(12, 10, 1.0) V(0.075, 0, 0); T(-2, 15, 1.0) with `steps` 0, the arm pose, one beep; nothing; T(12, 10, 1.0) V(0.075, 0, 0) and pitch 0.0349 |
| button 10; buttons 10 and 11; rest; axis 7 = 1 | nothing; two beeps; nothing; servo 20 to 710 in 0.05 s |
| in arm mode: axis 1 = 1; button 11 alone; rest; axis 7 = 1; axis 3 = 1 (advice) | T(12, 10, 1.0) V(0.075, 0, 0); START as above; nothing; servo 20 to 710 and nothing for the legs; T(12, 10, 1.0) V(0, 0, 0) and body move z +5 |
| in arm mode, without any `servo_states`: axes 5 and 1 = 1; axis 1 = 1 | nothing; T(12, 10, 1.0) V(0.075, 0, 0) |
| buttons 10 and 11 in the first message | as START alone |
| in arm mode: button 6; axis 5 = 1; button 7; axis 4 = 1 | servo 21 to 120; 21 to 140; 22 to 160; 22 to 140 |
| in arm mode: button 3; button 1; button 4; button 0 | servo 23 to 490; 23 to 510 in 0.01 s; 24 to 510; 24 to 490 |
| in arm mode: axis 1 = 1 | T(12, 10, 1.0) V(0.075, 0, 0) |
| `slam` true, at the start; then button 11 | `CmdParam` `DEFAULT_POSE_M`, 2, 20, 1.0; T(-1, 15, 1.0), servo 20 to 810, 21 to 180, 22 to 150, one beep |

### Test the keyboard program

Let a program write the characters to the terminal, for example through Python's `pty`, and listen on both topics. The pause between the characters counts: "40 ms apart" is the pace of a held key.

| Characters in | `Twist` out |
|---|---|
| none for 1 s | nothing |
| `w`, then nothing | (0.04, 0, 0); after 0.1 s (0, 0, 0) |
| `w`, `w`, `w`, 40 ms apart, then nothing | (0.04, 0, 0) once; zero |
| `a`, `a`, 40 ms apart, then nothing | turn 0.2; turn 0.2; zero |
| `w`, `a`, 40 ms apart, then nothing | (0.04, 0, 0); (0.04, 0, turn 0.2); zero |
| `s`, `d`, 40 ms apart, then nothing | (-0.04, 0, 0); (-0.04, 0, turn -0.2); zero |
| `w` and `a` in one write, then nothing for 0.5 s | a copy that loses nothing: the same as the row above. The original: (0.04, 0, 0); zero; and its `a` acts only when another key is pressed |
| character 3 | zero once; the process still runs |

How this is known, for all tests: the rows were produced by the original code with stand-ins for ROS.

## Limits and known problems

Three faults of the original are recorded. The worst can start the legs long after the control that asked for it.

<!-- BEGIN GENERATED problems page=rebuild/gamepad-and-keyboard-programs.md -->
### After START a later button on the gamepad can start the legs

- **Affects:** `/joystick_control`
- **What you see:** By the code, if L1, L2, R1 or R2 is pressed after START, nothing happens at first. The next press of Y or A, or push of the right stick up or down, which should only move the body, also makes the robot step on the spot. If a stick was still pushed when START was pressed and was let go within the next 50 ms, the robot walks at the old speed instead and goes on until another stick or arrow key is used.
- **Why:** START blocks walking commands but does not delete one that is waiting, nor the last direction and speed. The next control that lifts the block lets it out.
- **What to do:** Press START again. In a program of your own, delete the waiting command and the speed when START is pressed.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/peripherals/peripherals/joystick_control.py, functions start_callback, l1_callback, triangle_callback and joy_callback (inside the container)

### The keyboard program goes on running after Ctrl-C, and the robot goes on stepping

- **Affects:** `teleop_key_control`
- **What you see:** By the code the first Ctrl-C ends only the reading of keys: the keys no longer work, the window stays open, and the robot steps on the spot if it was walking.
- **Why:** The keys are read before the node starts its normal waiting, and leaving the first leads into the second. The last command sent is a velocity of zero, which does not end a walk.
- **What to do:** Press Ctrl-C a second time or close the window, then send the stop message (api/walking.md).
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/peripherals/peripherals/teleop_key_control.py, class TeleopControl and function main (inside the container)

### After an arrow key the keyboard program swallows the next two keys, Ctrl-C included

- **Affects:** `teleop_key_control`
- **What you see:** After a press of an arrow key, or of another key that sends several characters, the next keys do nothing. Pasted or very fast text makes the robot do an older key's motion when a new key is pressed.
- **Why:** The program takes all waiting characters into a store but looks only at the terminal for new ones. Each later key hands out one stored character and is itself thrown away.
- **What to do:** Use only w, s, a and d. If a key does not work, press it again, up to three times.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/peripherals/peripherals/teleop_key_control.py, function getKey (inside the container)
<!-- END GENERATED -->

## What a rebuild should not copy

The changes below are meant to remove the three faults above and the endless stepping. First write the original behavior and pass the tests. Then make the changes one at a time. None was tried on the robot, and they change how the robot feels to drive.

- **Clear the state on START.** When START is pressed, delete the waiting walking command and set direction, step length and turn to 0. In the test rows with START, later messages then hold the body or arm move alone.
- **Stop when the driver lets go.** When the last stick or key that walks is let go, send one `Traveling` with `gait` 0, `time` 1.0 and `steps` 0 in place of the pair with a velocity of zero. In the test rows the message for "rest" becomes T(0, 15, 1.0) without V.
- **Stop when the gamepad falls silent.** Send the same stop once when no gamepad message has come for half a second while a walk is on.
- **Repair the keyboard program.** Read the keyboard without the store, and let the program end at the first Ctrl-C, after a stop of the same kind.
- **Drop what is not used:** the parameter `init`, the services that are never called, and the four publishers.

## What it must copy to stay compatible

Your copies stand among original programs, so keep the following even where you change the rest:

- the node name and the service `init_finish`, whose presence tells that the node has finished starting;
- the names of the topics;
- the pair of `Traveling` and `Twist` in this order, because the walking program takes gait, height and time only from the first;
- `DEFAULT_POSE_M` with the four values, because mapping expects this stance;
- the launch argument `remap_cmd_vel`, through which map making [sets the name of `controller/cmd_vel`](mapping-and-navigation-setup.md#the-robots-parts-robotlaunchpy).

**Next:** [robot description](robot-description.md), the model by which programs know where the parts of the moving robot are, or [using the gamepad](../api/using-display-and-controls.md#gamepad) for the short table of what each control does.

## Open questions

Both programs can be written from this page. What is open is how the robot answers, and what arrives when the gamepad is switched off.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Limits and known problems:** with the robot on a stand, press START, press L1 once, wait, press Y once, and note whether the legs begin to step.
- TODO(robot-on): **Buttons in body mode:** with the robot on a stand press Y once and note whether the front of the body goes up, as the code says.
- TODO(robot-on): **At the stop and on failure:** switch the gamepad off while its stick is held and record `/ros_robot_controller/joy`, to see whether the last values are repeated or zeros come.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/bringup/launch/bringup.launch.py, joystick_control_launch
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
