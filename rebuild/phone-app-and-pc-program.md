<!--
title: Phone app and PC program
description: "How to replace the two programs that drive the robot from outside -- every message that the app WonderNex and the program RoSpider Terminal send, with ranges, first values, dangers and a test."
part: rebuild
status: draft
order: 70
group: The robot programs
-->
# Phone app and PC program

The phone app WonderNex and the Windows program RoSpider Terminal drive the robot from outside. Both are finished programs without public source. The robot walks without them, so nothing on it depends on your copy. But your copy depends on the robot's programs: it must send
the same messages in the same units. The app walks the robot, moves its body and arm, plays motions and switches the app modes. The PC program only walks the robot and sets the posture of its body. Remember one thing: both walk the robot without end, until they send a stop.

This page rests on the app and the PC program themselves, read and never run, and on the names of topics and services on the running robot. How the app finds the robot and hands it a network is outside what this spec describes, so let your replacement ask its user for the robot's address.
Read first: [network services](../api/network-services.md), for connecting a program of your own.

<!-- BEGIN GENERATED hazards id=zero-steps-means-forever form=short -->
- HAZARD: A walking command with 0 steps also walks without end. ([full text](../api/walking.md#choose-the-values-of-a-counted-walk))
<!-- END GENERATED -->

The drawing shows what the two programs reach. Everything they send passes the bridge.

```mermaid
flowchart LR
  A["phone app"] -->|"JSON messages"| B["bridge for<br/>web clients"]
  P["PC program"] -->|"JSON messages"| B
  B -->|"walks, postures,<br/>motions"| W["walking program"]
  B -->|"arm positions"| S["servo program"]
  B -->|"enter, run, exit"| M["app modes"]
  C["camera page"] -->|"pictures"| A
```

## How one push of the joystick moves the robot

Push the app's joystick ahead. The app makes one text in JSON, a common way to write data as text, and sends it to the [bridge for web clients](../api/network-services.md#bridge-for-web-clients). The bridge is a program on the robot. It
publishes the message on the topic `/controller/traveling`; a topic is a named stream of messages that programs listen to ([ROS 2 basics](../api/ros2-basics.md)).

The walking program (`/controller`) listens there and begins to walk. The app sends nothing more while the joystick stays where it is, only a new message when its direction has changed by more than 10 degrees. When you let go, the app sends `gait` 0, and the walk ends.

This has two consequences. The robot goes on walking between two messages, so a message that is lost can be the stop. And a replacement for walking needs no more than one topic and two messages.

How this is known: inferred, from the app's program, read and not run. What the walking program does with the messages is Hiwonder's code.

## What you need

- A tool to write a phone, web or PC program, of your own choice. Any one will do that can open a WebSocket, a two-way line over the web, and write JSON.
- The robot's address, which the user types in.
- The robot's programs running, because the bridge is one of them.
- For a picture in your program, the [camera page](../api/network-services.md#camera-page).

## The two messages for walking

A replacement begins with these. Have the [stop on the command line](../api/walking.md#stop-the-robot) ready before you try, and try first with the robot on a stand that keeps its feet off the floor.

Each line is one text on the WebSocket. The first walks ahead without end and is the app's own, with the step slider at 40. The second stops the walk (not tried on the robot):

```json
{"op": "publish", "topic": "/controller/traveling", "msg": {"gait": 2, "stride": 40.0, "height": 30.0, "direction": 0.0, "rotation": 0.0, "time": 0.68, "steps": 0, "interrupt": true, "relative_height": true}}
{"op": "publish", "topic": "/controller/traveling", "msg": {"gait": 0, "time": 1.0}}
```

**Keep the `time` in the stop.** The app's own stop is `{"gait": 0, "interrupt": true}` without a `time`, so the robot takes it as 0 and commands the way back to the stance in [the shortest move time there is](../api/walking.md#stop-the-robot). The field `interrupt` makes no difference to a stop.

**Send the stop on every release, on closing the window and on every error,** because the robot walks until the stop arrives, also when the connection breaks (inferred). Where a set number of steps will do, put that number in `steps`; such a walk ends by itself.

What each field means is on [walking](../api/walking.md#choose-the-values-of-a-counted-walk).

How this is known: the fields and values are those of the app's program; the two lines were not sent.

## What the app's screen Robot Control sends

This screen sends the walking message from its joystick, and has more controls for the body and the arm. Each row gives what one control sends:

| Control | Message |
|---|---|
| joystick | `/controller/traveling`: `gait` 1 (ripple) or 2 (tripod, at first), `stride` from the slider in mm, `height` 30, `direction` 0 to 6.27 rad, counted to the left, `time` from the speed slider, `steps` 0, `interrupt` and `relative_height` true; sent again after a turn of more than 10 degrees |
| joystick let go | `gait` 0 and `interrupt` true, no `time` |
| turn left, right | as the joystick, with `stride` 0, `direction` 0 and `rotation` +0.1 or -0.1 rad; `gait` 0 when let go |
| step slider | 10 to 60 mm, used from the next message on. It shows the value of last time, 30 at first, but 45 is used until it is moved |
| speed slider p, 10 to 100, 80 at first, then the value of last time | `time` = ((100 - p) x 1700 / 90 + 300) / 1000 s, rounded to two places: 2.0 s at 10, 0.68 s at 80, 0.3 s at 100 |
| speed slider let go | during a walk or a turn, the message again with the new `time`; a turn then has 0.314 x step / 50 rad in place of 0.1. In every case the app also changes its choice of `gait` from 2 to 1 for what follows |
| screen opened | `gait` -5 with `interrupt` false, which the walking program ignores |
| stand | `gait` -2, `time` 1 |
| body higher, lower | `/controller/pose_transform_euler`: `translation.z` +2 or -2 mm, without a `duration`, every 50 ms while the control is held |
| tilt; twist | the same topic: `rotation.x` or `.y` +/-0.02 rad; `rotation.z` +/-0.04 rad; `duration` 0.1 s; every 100 ms while held |
| arm sliders | `/servo_controller`: servos 19 to 24, unit `deg`, 2 degrees in 0.02 s; -120 to 120, servo 24 -36 to 60 |
| arm back | the six servos to 0, 52, -89, -84, 0, 0 degrees in 1.5 s; **also sent, with the stand, when the screen is left** |
| list of motions | `/controller/run_actionset`, `action_path` `wave`, `kick`, `stepping` or `attack`, and `interrupt` true |

Ripple and tripod are two orders in which the feet take turns; the [picture on walking](../api/walking.md#how-the-feet-take-turns) shows both. The stand and the stop also carry `interrupt` true.

Give the bridge the type `interfaces/msg/RunActionSet` for the topic of the motions. Another package has a type of the same name with other fields.

How this is known: the [Android app](../overview/references.md#maker-android-app) 1.1.3, read and not run; the names of topics from the running robot.

## What the app's dances and modes send

The other screens start programs on the robot, which then move it by themselves.

**The dances** use [`/controller/run_actionset`](../api/walking.md#controllerrun_actionset-topic), the topic of the motions above. The screen sends `dance_1`, `dance_2`, `dance_3` and `stop`. Keep hands and things away from the legs and the arm before you send `stop`:

<!-- BEGIN GENERATED hazards id=stored-motion-stop-jumps form=short -->
- HAZARD: The name `stop` on `/controller/run_actionset` makes all legs and the arm jump to the start pose within 0.2 seconds. ([full text](../api/walking.md#play-a-stored-motion))
<!-- END GENERATED -->

**The five modes** follow a line or a ball, react to the lidar or to hand signs, or balance the body. The app only switches them, with the same services for each mode; a service is a call that a program answers:

1. `/<mode>/enter` begins the mode.
2. `/<mode>/heartbeat` with true goes out about every 2 seconds while the screen is open.
3. `/<mode>/set_running` starts and pauses the work.
4. `/<mode>/exit` leaves the mode.

A replacement must send the heartbeat from the start and leave a mode with `exit`, because a mode can walk too:

<!-- BEGIN GENERATED hazards id=app-mode-keeps-walking form=short -->
- HAZARD: A running app mode (line following and others) keeps the robot walking if the program or phone that started it disappears. ([full text](../api/maker-applications.md#start-and-leave-a-mode))
<!-- END GENERATED -->

The names of all modes are on [maker applications](../api/maker-applications.md#phone-app-modes). Three of them also take settings. The table gives the values that the app offers, where `<mode>` is `line_following` for the line and `intelligent_kick` for the ball:

| Mode | Service | Values that the app offers |
|---|---|---|
| lidar | `/lidar_app/set_running` | 0 off, 1 avoid, 2 follow, 3 guard |
| lidar | `/lidar_app/set_param` | a list of distance 0.5 to 1.5 m (0.5 at first), angle always 90 degrees, speed 0.02 to 0.10 m/s (0.08 at first) |
| line, ball | `/<mode>/set_target_color` | x and y as fractions 0 to 1 of the picture; -1, -1 takes the choice back |
| line, ball | `/<mode>/get_target_color` | asked up to 10 times, 0.1 s apart; the answer's text is red,green,blue |
| line, ball | `/<mode>/set_threshold` | 0.05 to 1.00, at first 0.35 |

Leave two messages of the app out, because no program on the robot has these topics (inferred: they have no effect). When the screen Gesture Control opens, the app publishes `/controller/set_head_absolute`. When the screen Lidar opens, it publishes `gait` -2, the stand, on `/rospider_controller/traveling` instead of `/controller/traveling`.

How this is known: the same app, read and not run; the names of services and topics from the running robot.

## What the PC program sends

The PC program has no modes and does not move the arm. It uses two topics: `/controller/traveling` for walking and `/controller/set_pose_euler` for the posture of the body. The second has a danger of its own:

<!-- BEGIN GENERATED hazards id=body-height-is-absolute form=short -->
- HAZARD: A message on `/controller/set_pose_euler` whose height is left at 0 lowers the body onto the floor. ([full text](../api/walking.md#put-the-body-in-a-posture))
<!-- END GENERATED -->

The PC program can do exactly this. It sends all six values of the posture together and begins with a height of 0, so the body goes down if another slider is moved first. Begin a replacement with the height at which the robot stands:
120 after its start, 130 after the default stance was asked for.

Each walking button sends one message when it is pressed, with `gait` 1 (ripple) or 2 (tripod, at first), `steps` 0 and `interrupt` true. It never sends `relative_height`, so that is false. "At first" in the table is the value before anybody moves the slider:

| Control | Range, at first | Message |
|---|---|---|
| step height | 0 to 50 mm, 20 | `height` of `/controller/traveling` |
| stride | 0 to 65 mm, 30 shown and 20 used | `stride` |
| time of a cycle | 200 to 3000 ms, 800 shown and 600 used | `time` in s |
| buttons W, S, Z, C | -- | `direction` 0, 180, 90, 270 degrees, in rad |
| buttons A, D | -- | `rotation` +10 or -10 degrees, in rad, `stride` 0 |
| button X, step on the spot | -- | `stride`, `direction` and `rotation` 0 |
| any button let go | -- | `gait` -1, `time` 2: the stance `SLAM_POSE` |
| pitch, roll; yaw | -20 to 20; -25 to 25 degrees, 0 | `/controller/set_pose_euler`, `orientation` in rad |
| body height | 90 to 210 mm, 120 | the same, `position.z` |
| shift | -50 to 50 mm, 0 | the same, `position.x`, `position.y` |
| reset | -- | one posture message for each slider put back; the first still has the height 0 |

**The stop goes out only if the mouse is let go on the same button.** If you push a button, move the mouse off it and let go there, the original sends nothing and the robot walks on. It then also ignores the other walking buttons, until the first one is pushed and let go again. In your program send the stop wherever the mouse is let go, and when the window loses the focus.

Letting a button go does more than stop the walk: `SLAM_POSE` holds the body [30 mm higher](../api/walking.md#take-a-built-in-stance) than the standard stance.

How this is known: the [PC program](../overview/references.md#maker-pc-program) 1.0.0, read and not run. What a height of 0 does is read from the maker's code and calculated.

## Check your copy

Before your program walks the robot on the floor, look at what it sends. **Do this with the robot on a stand that keeps its feet off the floor,** because the walking program carries out every message that you record.

| Replacement | Test | Expected |
|---|---|---|
| for the app | record `/controller/traveling` while you push and let go the joystick | first messages with `gait` 2, `steps` 0 and, with the speed slider at 80, `time` 0.68; last message `gait` 0 with a `time` above 0 |
| for the PC program | push a walking button, move the mouse off it, let go | a stop, at once; the original sends none |
| for the app | record as in the first row, but cut the program's connection while it walks | your own watch over the connection stops the robot, or the walk had a set number of steps; the original leaves it walking |

How this is known: expected values from the sections above; no replacement was run.

## What a rebuild should not copy

Four habits of the originals can surprise or harm, and nothing on the robot needs them:

- The PC program's stop, which is lost when the mouse leaves the button.
- The PC program's height of 0 and the settings that differ from what its sliders show.
- The app's movement of legs and arm when a screen is left, without a warning, its stop without a `time`, and its change of gait when the speed slider is let go.
- A stream of walking commands that has no end when the connection is lost.

## What it must copy to stay compatible

- The names and types of the topics and services, and the units: those of the tables above. Walks and postures take angles in rad, while the arm and the lidar mode take degrees.
- The heartbeat of the modes, about every 2 seconds.

**Next:** [app programs: package and launch files](app-programs-launch-files.md), with which the programs behind the app's modes begin, or [maker applications](../api/maker-applications.md#phone-app-modes), for how to use each mode.

## Open questions

Neither program was seen at work with this robot. What the robot does when their messages arrive is therefore read, not observed; the tests that would settle it are on [maker applications](../api/maker-applications.md#open-questions).

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>7 places cited</summary>

  - src/driver/controller/controller/step_controller.py, function set_step_mode_base
  - src/driver/controller/controller/move_controller.py, function run_actionset_callback
  - src/app/app/common.py, class Heart
  - src/driver/controller/controller/move_controller.py, function set_pose_euler_callback
  - src/driver/controller/controller/pose_transformer.py, function PoseTransformer (absolutely)
  - src/driver/controller/controller/step_controller.py, org_transform
  - src/driver/controller/controller/build_in_pose.py, DEFAULT_POSE_TRANSFORM

  </details>

- [Hiwonder's phone program (Android)](https://drive.google.com/drive/folders/1SzHDghipgb-eiQit991knCaPnlXYtHrh#WonderNex-V1.1.3.apk) ([details](../overview/references.md#maker-android-app))
- [Hiwonder's PC program](https://drive.google.com/drive/folders/1bSe7b36dKtH4FgoWORtREqIzb5oGVoOl#RoSpider%20Terminal%20Setup%201.0.0.exe) ([details](../overview/references.md#maker-pc-program)): resources/app.asar, rospider.ts

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
