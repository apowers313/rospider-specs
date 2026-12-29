<!--
title: Stored motions and stances
description: "Which ready-made motions, poses and stances the robot can play by name -- what each does, how long it lasts, what plays it, its servo positions, and which ones not to play."
part: api
status: draft
order: 6
group: Use the robot
-->
# Stored motions and stances

A stored motion makes the robot wave, kick or take its start pose as soon as a program names it. It is a list of servo positions with times, kept under that name.
A stance is its counterpart for standing: seven are ready by name, and the walking program works out the leg positions. The phone app, the hand signs and many of the
[maker's applications](maker-applications.md) use both, and so can your program, with one message. Remember one consequence: every stored motion holds positions for
the legs as well as the arm, so even one that is made for the gripper first puts the legs into its own stance.

This page rests on the 60 files on the examined robot and on the maker's code, both read. None was played for it; only the start pose was seen, at power-on. Where the effect was read from the
name and the positions alone, the tables say "(inferred)". Read first: [walking](walking.md), because the walking program plays the motions and takes the stances.

<!-- BEGIN GENERATED hazards id=stored-motion-of-another-robot form=short -->
- HAZARD: The stored motion `wave_and_grip` sends legs and arm to positions meant for another robot. ([full text](walking.md#play-a-stored-motion))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=stored-motion-stop-jumps form=short -->
- HAZARD: The name `stop` on `/controller/run_actionset` makes all legs and the arm jump to the start pose within 0.2 seconds. ([full text](walking.md#play-a-stored-motion))
<!-- END GENERATED -->

- **Never play `stand_flip` on a standing robot,** because it folds the legs far away from the usual stances. By its name it is meant for a robot that lies upside down.

## How a name becomes a movement

The drawing shows the two messages you can send, with rounded ends, and the four things that a name can stand for.

```mermaid
flowchart TB
  play(["/controller/run_actionset<br/>name of a motion"]) --> walk["Walking program<br/>/controller"]
  stance(["/controller/set_pose_1<br/>name of a stance"]) --> walk
  walk -- "wave, init, ..." --> file[("File in ActionGroups<br/>24 positions a step")]
  walk -- "dance_1, dance_2, dance_3" --> dance["Dance program<br/>/perform_actions"]
  walk -- "DEFAULT_POSE, ..." --> legs["Built-in stance<br/>legs worked out"]
  walk -- "stop" --> jump["Ends the motion, then<br/>plays init_pose in 0.2 s"]
  file --> servo["Servo program<br/>/controller_manager"]
  dance --> servo
  legs --> servo
  jump --> servo
```

Follow the name `wave`. Your program publishes it on `/controller/run_actionset`, a [topic](ros2-basics.md) of the walking program (`/controller`). That program opens the
file `wave.d6a` in the folder `/home/ubuntu/software/actionset_editor/ActionGroups`. The file holds 13 steps, each a time and 24 positions, one for every servo. The positions are in counts, the unit in
which a servo is told where to go. Step after step goes to the servo program (`/controller_manager`), and after 4.4 seconds the wave is over.

Two kinds of name have no file. A dance is worked out while it runs, by the program `/perform_actions`, so its length is not known beforehand. A stance is worked out by the walking program from the
place of each foot and the height of the body.

This has three consequences:

- **Nothing looks at the robot first.** The first step moves all servos from wherever they are, so start from a normal stance.
- **A motion lasts as long as its times say.** Look up the length before you play it, because the only stop is a jump.
- **A name without a file does nothing.** The file `black_flutter` is there but empty, so it does nothing either.

How this is known: [Hiwonder's code](../overview/references.md#maker-code) and the robot's own files; not tried. The player, step by step, is on
[stored motion files](../rebuild/stored-motion-files.md#playing-by-topic).

## Play a motion

So one message with a name plays a motion. Choose the name and look up its length below. Then put the robot on the floor with free space on all sides, and keep hands clear of the joints.
The command to type is on [walking](walking.md#play-a-stored-motion), with how to tell that a motion has ended and what to do if the robot then ignores new names. Its example plays `wave`: you should see
the left front leg wave for about four seconds (not tried on the robot). Let every motion play to its end, because of the jump after a `stop`.

A stance is asked for with the service [`/controller/set_pose_1`](walking.md#controllerset_pose_1-service), which also takes the time for the move.

How this is known: Hiwonder's code (`move_controller.py`, function `run_actionset_callback`); not tried.

## Which motion to use

The names fall into a few families, and more than half of them are played by no program of the maker. Pick the family here; the exact rows are under [reference](#reference). The poses for standing and looking have a [table of their own](#poses).

| Family | Names | Length |
|---|---|---|
| Show something | `wave`, `clap`, `kick`, `attack`, `stepping`, `yes`, `twist`, its first part `twist_f`, `twist_l` | 1.55 to 13.2 s |
| Dance through the room | `dance_1`, `dance_2`; `dance_3` stays on its feet | worked out while it runs |
| Lunge | `forward_flutter`, `back_flutter` | 2.35 s |
| One cycle of walking or turning | `go_forward_`, `back_`, `turn_left_` and `turn_right_`, each with `high`, `middle` or `low`; `left_move`, `right_move` | 0.4 to 0.8 s |
| Climb a stair | `climb_stairs`, `climb_stairs_1`, `_2`, `_4`, `_5` and `_6` | 7 to 25 s |
| Grip and put down with the arm | `garbage_pick`, the four `place_*_waste`, `target_1` to `target_3`, `navigation_pick`; two for setting up, `garbage_pick_debug` and `navigation_pick_debug` | 2 to 6.5 s |
| Check servos, on a stand only | the pose `500`, the motion `xianwei` | 1 s and 3 s |
| Purpose not known | the pose `kill_pose`, the motion `open_LM` | 1 s and 9 s |
| Never play | the motion `wave_and_grip`, the pose `stand_flip` | 18.3 s and 0.3 s |

The dances `dance_1` and `dance_2` need the most care: they walk sideways, ahead and back, so give them free floor on all sides. To walk, use the [walking program](walking.md#walk-a-few-steps) and not the
cycles of the fourth row; no program of the maker plays them. The gripping motions reach for fixed places, because they hold nothing but servo positions, so the object must lie where
their program expects it.

How this is known: Hiwonder's files; what a motion shows is inferred for most of them, from the name and the positions that change.

## Poses

A pose is a stored motion with a single step, so the robot moves there and stays. The one to know is `init`, the start pose: standard stance, arm in its usual
place. The robot plays it at power-on. `init_pose` holds the same positions but takes only 0.2 s, and that is the jump after a `stop`.

<!-- BEGIN GENERATED table file=data/api/stored-motions.yaml columns=name,effect,duration_ms,used_by where=kind:pose,moves:legs-and-arm -->
| Name | Effect | Duration (ms) | Used by |
|---|---|---|---|
| 0 | Takes a middle stance with the arm straight up, all arm servos at 500. | 1000 | none found in the maker's code; any stored file can be played by its name |
| 01 | Takes a lower stance with the legs not quite alike and the arm in its usual pose. | 1000 | init_pose.launch.py, if it is started without a name |
| 500 | Puts all 24 servos at 500, the middle of their range. | 1000 | none found in the maker's code; any stored file can be played by its name |
| body_1 | Takes a middle stance with the arm in its usual pose, as the start of the example that copies a person's arms. | 1000 | pose_control of the package example |
| garbage_pick_init | Takes a low stance with the arm ready to look at objects on the floor and the gripper servo at 700. | 1000 | garbage_classification |
| init | Takes the start pose: the standard stance with the arm in its usual pose. | 1000 | bringup.launch.py, at power-on; voice_control_move.launch.py; color_recognition and object_classification of the package example |
| init_horizontal | Takes a higher stance with the arm raised further, for the depth camera to look level. | 1000 | rtabmap_slam.launch.py; rtabmap_navigation.launch.py |
| init_pose | The same positions as init, but in 0.2 s: a fast jump. | 200 | /controller, 0.5 s after it was told to stop a stored motion |
| kill_pose | Takes the standard stance with the arm a little lower than usual and the gripper servo at 695. | 1000 | none found in the maker's code; any stored file can be played by its name |
| slam | Takes a stance a little higher than the start pose, with the arm in its usual pose, for making maps. | 1000 | robot.launch.py of the package slam: mapping, navigation and the programs that carry objects |
| stand_flip | Folds the upper and lower legs far away from the usual stances; the arm is in its usual pose. (inferred) | 300 | none found in the maker's code; any stored file can be played by its name |
| stand_high | Takes a high stance. | 500 | none found in the maker's code; any stored file can be played by its name |
| stand_low | Takes a low stance. | 500 | none found in the maker's code; any stored file can be played by its name |
| stand_middle | Takes a stance of middle height. | 500 | none found in the maker's code; any stored file can be played by its name |

- **500:** The maker's calibration pose: the servo housings of the upper legs level, those of the lower legs upright, the arm straight up, the gripper 2 to 3 cm open. The knee axes lie about 29 mm lower than the upper leg axes, by the robot model. A pose for checking servos, not for standing about.
- **body_1:** The example puts the gripper servo and the arm where it wants them instead of the stored positions.
- **init:** The leg positions are within 5 counts of what the walking program works out for DEFAULT_POSE..
- **kill_pose:** What it is for is not established.
- **stand_flip:** Meant for a robot that lies upside down (by its name). Not to be tried on a standing robot.
<!-- END GENERATED -->

If you want the arm alone to move, do not play a pose; send the [arm's servos](manipulator.md#moving-the-arm-joint-by-joint) their positions, because a pose also moves the legs.

How this is known: Hiwonder's files and code; that the robot takes its start pose at power-on is measured.

## Built-in stances

A stance differs from a pose in that it moves the legs only and leaves the arm where it is. `DEFAULT_POSE` is the standard stance, which the
phone app modes and most examples use.

<!-- BEGIN GENERATED table file=data/api/stored-motions.yaml columns=name,effect,used_by where=kind:built-in-stance -->
| Name | Effect | Used by |
|---|---|---|
| DEFAULT_POSE | The standard stance. | the phone app modes and most examples; gait -2 on /controller/traveling |
| DEFAULT_POSE_M | The standard stance with the body 25 mm higher. | keyboard control and, while mapping, the gamepad program; body_circle, body_wave, intelligent_pick and dance_3 |
| NARROW_POSE | A narrow, low stance with the feet close to the body. | none of the maker's programs on the robot |
| SLAM_POSE | The standard stance with the body 30 mm higher. | object_volume_measurement and automatic_pick of the package example; gait -1 on /controller/traveling, which the PC program sends when a button is released |
| HOLE_POSE | A wide stance with a high body. | none of the maker's programs on the robot |
| SHRINK_POSE | The highest of the built-in stances, with the feet drawn in to the sides. | none of the maker's programs on the robot |
| SIDE_SHIFT_POSE | A stance with all feet far out to the sides and front and rear feet closer together. | none of the maker's programs on the robot |
| RELAX_POSE | Feet at the height of the hips. | none of the maker's programs on the robot |

- **DEFAULT_POSE:** On the scale of /controller/set_pose_euler its height is 130. The legs of the start pose, stored as the file init, are the same within 5 counts.
- **DEFAULT_POSE_M:** On the scale of /controller/set_pose_euler its height is 155.
- **NARROW_POSE:** On the scale of /controller/set_pose_euler its height is 130. That number is the one of DEFAULT_POSE although the body is 20 mm lower. The public code uses the stance on the narrow bridge.
- **SLAM_POSE, HOLE_POSE:** On the scale of /controller/set_pose_euler its height is 160.
- **SHRINK_POSE:** On the scale of /controller/set_pose_euler its height is 180.
- **SIDE_SHIFT_POSE:** On the scale of /controller/set_pose_euler its height is 130.
- **RELAX_POSE:** It cannot be asked for: the code has no height entry for it, so a request for it fails.
<!-- END GENERATED -->

The height numbers matter if you move the body afterward, because a [posture message](walking.md#controllerset_pose_euler-topic) counts from the same scale. Where each foot stands is on
[walking](walking.md#other-interfaces-of-the-walking-node).

How this is known: Hiwonder's code (`build_in_pose.py`); not tried.

## Reference

The complete tables of the stored motions and stances, for looking up a name. The poses that exist for the arm alone belong to a set-up that is not on the robot; they are on
[manipulator](manipulator.md#poses-for-planned-motion-not-on-the-robot).

### Every motion of legs and arm

This list tells what each file does, which pose it begins and ends in, and which program plays it. Look at "Used by" before you change a file, because that program changes with it.

<details>
<summary>Effect, first and last pose, and user of 61 motions and poses</summary>

<!-- BEGIN GENERATED table file=data/api/stored-motions.yaml columns=name,kind,effect,starts_from,ends_in,used_by,known_by where=moves:legs-and-arm -->
| Name | Kind | Effect | Starts from | Ends in | Used by | Known by |
|---|---|---|---|---|---|---|
| 0 | pose | Takes a middle stance with the arm straight up, all arm servos at 500. | not recorded | this pose | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| 01 | pose | Takes a lower stance with the legs not quite alike and the arm in its usual pose. | not recorded | this pose | init_pose.launch.py, if it is started without a name | Hiwonder's code |
| 500 | pose | Puts all 24 servos at 500, the middle of their range. | not recorded | this pose | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| attack | motion | Moves the two middle legs forward to stand on, then strikes with both front legs, on standing middle and rear legs. (inferred) | not recorded | the pose of its first step | hand_gesture of the package app (sign rock); hand_gesture of the package example (sign gun); phone app, Robot Control screen | Hiwonder's code |
| back_flutter | motion | Two quick lunges backward in which all legs move (by its name). (inferred) | not recorded | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| back_high | motion | One cycle of walking back in the high stance (by its name). (inferred) | not recorded | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| back_low | motion | One cycle of walking back in the low stance (by its name). (inferred) | not recorded | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| back_middle | motion | One cycle of walking back in the middle stance (by its name). (inferred) | not recorded | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| black_flutter | motion | Nothing: the file holds no positions. | not recorded | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| body_1 | pose | Takes a middle stance with the arm in its usual pose, as the start of the example that copies a person's arms. | not recorded | this pose | pose_control of the package example | Hiwonder's code |
| clap | motion | Moves the middle legs forward to stand on, then claps with the two front legs, on standing middle and rear legs. | not recorded | the pose of its first step | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| climb_stairs | motion | Climbs a stair (by its name); all legs move, in 31 steps. (inferred) | init (its first step takes that pose) | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| climb_stairs_1 | motion | A version of climb_stairs with 17 steps. (inferred) | init (its first step takes that pose) | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| climb_stairs_2 | motion | A version of climb_stairs with 32 steps. (inferred) | init (its first step takes that pose) | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| climb_stairs_4 | motion | A version of climb_stairs with 27 steps. (inferred) | init (its first step takes that pose) | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| climb_stairs_5 | motion | A version of climb_stairs with 49 steps. (inferred) | init (its first step takes that pose) | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| climb_stairs_6 | motion | A version of climb_stairs with 14 steps, in which the lower legs hardly move. (inferred) | stand_middle (its first step takes that pose) | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| forward_flutter | motion | Lunges forward. | not recorded | not recorded | hand_gesture of the package example (sign fist) | Hiwonder's code |
| garbage_pick | motion | Legs hold one stance; the arm reaches down, closes the gripper on an object and lifts it. (inferred) | garbage_pick_init (its first step takes that pose) | not recorded | garbage_classification | Hiwonder's code |
| garbage_pick_debug | motion | Legs hold one stance; the arm reaches down to the place where the object must lie, for setting up garbage_pick. (inferred) | not recorded | not recorded | garbage_classification, with debug:=true | Hiwonder's code |
| garbage_pick_init | pose | Takes a low stance with the arm ready to look at objects on the floor and the gripper servo at 700. | not recorded | this pose | garbage_classification | Hiwonder's code |
| go_forward_high | motion | One cycle of walking ahead in the high stance (by its name). (inferred) | not recorded | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| go_forward_low | motion | One cycle of walking ahead in the low stance (by its name). (inferred) | not recorded | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| go_forward_middle | motion | One cycle of walking ahead in the middle stance (by its name). (inferred) | not recorded | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| init | pose | Takes the start pose: the standard stance with the arm in its usual pose. | not recorded | this pose | bringup.launch.py, at power-on; voice_control_move.launch.py; color_recognition and object_classification of the package example | Hiwonder's code |
| init_horizontal | pose | Takes a higher stance with the arm raised further, for the depth camera to look level. | not recorded | this pose | rtabmap_slam.launch.py; rtabmap_navigation.launch.py | Hiwonder's code |
| init_pose | pose | The same positions as init, but in 0.2 s: a fast jump. | not recorded | this pose | /controller, 0.5 s after it was told to stop a stored motion | Hiwonder's code |
| kick | motion | Kicks with the right front leg. (inferred) | not recorded | the pose of its first step | phone app, Robot Control screen | Hiwonder's code |
| kill_pose | pose | Takes the standard stance with the arm a little lower than usual and the gripper servo at 695. | not recorded | this pose | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| left_move | motion | One cycle of walking to the left (by its name). (inferred) | not recorded | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| navigation_pick | motion | Legs hold one stance; the arm reaches down, closes the gripper on an object and lifts it high. (inferred) | not recorded | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| navigation_pick_debug | motion | Legs hold one stance; the arm stays at one place for 2.5 s, for setting up navigation_pick. (inferred) | not recorded | the pose of its first step | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| open_LM | motion | Moves all legs in 18 steps; what it is for is not established. (inferred) | stand_middle (its first step takes that pose) | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| place_food_waste | motion | Legs hold one stance; the arm turns to one side, puts the object down and lets go. (inferred) | not recorded | not recorded | garbage_classification, for food waste | Hiwonder's code |
| place_hazardous_waste | motion | Legs hold one stance; the arm turns to one side, puts the object down and lets go. (inferred) | not recorded | not recorded | garbage_classification, for hazardous waste | Hiwonder's code |
| place_recyclable_waste | motion | Legs hold one stance; the arm turns to one side, puts the object down and lets go. (inferred) | not recorded | not recorded | garbage_classification, for recyclable waste | Hiwonder's code |
| place_residual_waste | motion | Legs hold one stance; the arm turns to one side, puts the object down and lets go. (inferred) | not recorded | not recorded | garbage_classification, for residual waste | Hiwonder's code |
| right_move | motion | One cycle of walking to the right (by its name). (inferred) | not recorded | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| slam | pose | Takes a stance a little higher than the start pose, with the arm in its usual pose, for making maps. | not recorded | this pose | robot.launch.py of the package slam: mapping, navigation and the programs that carry objects | Hiwonder's code |
| stand_flip | pose | Folds the upper and lower legs far away from the usual stances; the arm is in its usual pose. (inferred) | not recorded | this pose | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| stand_high | pose | Takes a high stance. | not recorded | this pose | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| stand_low | pose | Takes a low stance. | not recorded | this pose | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| stand_middle | pose | Takes a stance of middle height. | not recorded | this pose | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| stepping | motion | Lifts three legs and then the other three, on the spot. (inferred) | not recorded | the pose of its first step | phone app, Robot Control screen | Hiwonder's code |
| target_1 | motion | Legs hold one stance; the arm carries the object to the first place, puts it down and lets go. (inferred) | not recorded | not recorded | object_classification, for balls or red objects | Hiwonder's code |
| target_2 | motion | Legs hold one stance; the arm carries the object to the second place, puts it down and lets go. (inferred) | not recorded | not recorded | object_classification, for cylinders | Hiwonder's code |
| target_3 | motion | Legs hold one stance; the arm carries the object to the third place, puts it down and lets go. (inferred) | not recorded | not recorded | object_classification, for boxes or blue objects | Hiwonder's code |
| turn_left_high | motion | One cycle of turning left in the high stance (by its name). (inferred) | not recorded | stand_high | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| turn_left_low | motion | One cycle of turning left in the low stance (by its name). (inferred) | not recorded | stand_low | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| turn_left_middle | motion | One cycle of turning left in the middle stance (by its name). (inferred) | not recorded | stand_middle | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| turn_right_high | motion | One cycle of turning right in the high stance (by its name). (inferred) | not recorded | stand_high | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| turn_right_low | motion | One cycle of turning right in the low stance (by its name). (inferred) | not recorded | stand_low | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| turn_right_middle | motion | One cycle of turning right in the middle stance (by its name). (inferred) | not recorded | stand_middle | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| twist | motion | Dances on the spot for 13 s: the body tilts and sinks while the feet stay in place. (inferred) | not recorded | the pose of its first step | voice_control_move, on the word dance | Hiwonder's code |
| twist_f | motion | The first part of twist, ending in the low stance. (inferred) | not recorded | stand_low | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| twist_l | motion | Twists the body left and right over standing feet. | stand_low (its first step takes that pose) | stand_low | hand_gesture of the package app (sign thumbs_up); hand_gesture of the package example (sign hand_heart) | Hiwonder's code |
| wave | motion | Waves with the left front leg. | not recorded | the pose of its first step | hand_gesture of the package app (sign OK); hand_gesture of the package example (sign OK); phone app, Robot Control screen | Hiwonder's code |
| wave_and_grip | motion | Nothing safe: it was made for another robot of the maker, whose servos have other numbers. | not recorded | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| xianwei | motion | Turns all six hips about 57 degrees to one side, then to the other, then back to the middle, in three steps of 1 s. (inferred) | not recorded | not recorded | none found in the maker's code; any stored file can be played by its name | Hiwonder's code |
| yes | motion | Turns the body on the spot by little steps, back and forth (by its name), like a nod or shake. (inferred) | not recorded | stand_middle | hand_gesture of the package app (sign two) | Hiwonder's code |
| dance_1 | motion | The long dance: steps, side walks, body circles and tilts, with the arm moving along. | not recorded | DEFAULT_POSE | phone app, Robot Performance screen | Hiwonder's code |

- **500:** The maker's calibration pose: the servo housings of the upper legs level, those of the lower legs upright, the arm straight up, the gripper 2 to 3 cm open. The knee axes lie about 29 mm lower than the upper leg axes, by the robot model. A pose for checking servos, not for standing about.
- **black_flutter:** Its name looks like a misspelling of back_flutter.
- **body_1:** The example puts the gripper servo and the arm where it wants them instead of the stored positions.
- **clap:** The manual uses it to teach how a motion is made.
- **init:** The leg positions are within 5 counts of what the walking program works out for DEFAULT_POSE..
- **kick:** The phone app's ball kicking mode does not use it.
- **kill_pose:** What it is for is not established.
- **navigation_pick:** Made for fetching during navigation (by its name); the maker's present programs work out the arm positions themselves.
- **stand_flip:** Meant for a robot that lies upside down (by its name). Not to be tried on a standing robot.
- **wave_and_grip:** Do not play it. The file is byte for byte that of the SpiderPi Pro, whose legs and arm are numbered in another way and which has 23 servos. On the ROSpider its positions would go to the wrong joints of the legs and the arm, in 41 steps over 18 s. It was not tried.
- **xianwei:** The name is Chinese for limit; for checking the range of the hips, with the robot off the floor (inferred from the positions).
- **dance_1:** It walks sideways for 8 steps to the left, 8 to the right and 4 back, and 4 steps ahead and back, so it needs free floor on all sides. The time it takes is worked out while it runs. The name stop on /controller/run_actionset ends it; 0.5 s later all servos jump to the stored pose init_pose.
<!-- END GENERATED -->

</details>

<details>
<summary>Length and file of 61 motions and poses</summary>

<!-- BEGIN GENERATED table file=data/api/stored-motions.yaml columns=name,steps,duration_ms,stored_in,known_by where=moves:legs-and-arm notes=no -->
| Name | Steps | Duration (ms) | Stored in | Known by |
|---|---|---|---|---|
| 0 | 1 | 1000 | /home/ubuntu/software/actionset_editor/ActionGroups/0.d6a | Hiwonder's code |
| 01 | 1 | 1000 | /home/ubuntu/software/actionset_editor/ActionGroups/01.d6a | Hiwonder's code |
| 500 | 1 | 1000 | /home/ubuntu/software/actionset_editor/ActionGroups/500.d6a | Hiwonder's code |
| attack | 19 | 5800 | /home/ubuntu/software/actionset_editor/ActionGroups/attack.d6a | Hiwonder's code |
| back_flutter | 7 | 2350 | /home/ubuntu/software/actionset_editor/ActionGroups/back_flutter.d6a | Hiwonder's code |
| back_high | 4 | 500 | /home/ubuntu/software/actionset_editor/ActionGroups/back_high.d6a | Hiwonder's code |
| back_low | 4 | 400 | /home/ubuntu/software/actionset_editor/ActionGroups/back_low.d6a | Hiwonder's code |
| back_middle | 4 | 500 | /home/ubuntu/software/actionset_editor/ActionGroups/back_middle.d6a | Hiwonder's code |
| black_flutter | 0 | 0 | /home/ubuntu/software/actionset_editor/ActionGroups/black_flutter.d6a | Hiwonder's code |
| body_1 | 1 | 1000 | /home/ubuntu/software/actionset_editor/ActionGroups/body_1.d6a | Hiwonder's code |
| clap | 15 | 7000 | /home/ubuntu/software/actionset_editor/ActionGroups/clap.d6a | Hiwonder's code |
| climb_stairs | 31 | 16000 | /home/ubuntu/software/actionset_editor/ActionGroups/climb_stairs.d6a | Hiwonder's code |
| climb_stairs_1 | 17 | 9500 | /home/ubuntu/software/actionset_editor/ActionGroups/climb_stairs_1.d6a | Hiwonder's code |
| climb_stairs_2 | 32 | 16500 | /home/ubuntu/software/actionset_editor/ActionGroups/climb_stairs_2.d6a | Hiwonder's code |
| climb_stairs_4 | 27 | 14000 | /home/ubuntu/software/actionset_editor/ActionGroups/climb_stairs_4.d6a | Hiwonder's code |
| climb_stairs_5 | 49 | 25000 | /home/ubuntu/software/actionset_editor/ActionGroups/climb_stairs_5.d6a | Hiwonder's code |
| climb_stairs_6 | 14 | 7000 | /home/ubuntu/software/actionset_editor/ActionGroups/climb_stairs_6.d6a | Hiwonder's code |
| forward_flutter | 7 | 2350 | /home/ubuntu/software/actionset_editor/ActionGroups/forward_flutter.d6a | Hiwonder's code |
| garbage_pick | 5 | 3700 | /home/ubuntu/software/actionset_editor/ActionGroups/garbage_pick.d6a | Hiwonder's code |
| garbage_pick_debug | 2 | 2000 | /home/ubuntu/software/actionset_editor/ActionGroups/garbage_pick_debug.d6a | Hiwonder's code |
| garbage_pick_init | 1 | 1000 | /home/ubuntu/software/actionset_editor/ActionGroups/garbage_pick_init.d6a | Hiwonder's code |
| go_forward_high | 4 | 500 | /home/ubuntu/software/actionset_editor/ActionGroups/go_forward_high.d6a | Hiwonder's code |
| go_forward_low | 4 | 400 | /home/ubuntu/software/actionset_editor/ActionGroups/go_forward_low.d6a | Hiwonder's code |
| go_forward_middle | 4 | 500 | /home/ubuntu/software/actionset_editor/ActionGroups/go_forward_middle.d6a | Hiwonder's code |
| init | 1 | 1000 | /home/ubuntu/software/actionset_editor/ActionGroups/init.d6a | Hiwonder's code |
| init_horizontal | 1 | 1000 | /home/ubuntu/software/actionset_editor/ActionGroups/init_horizontal.d6a | Hiwonder's code |
| init_pose | 1 | 200 | /home/ubuntu/software/actionset_editor/ActionGroups/init_pose.d6a | Hiwonder's code |
| kick | 4 | 1600 | /home/ubuntu/software/actionset_editor/ActionGroups/kick.d6a | Hiwonder's code |
| kill_pose | 1 | 1000 | /home/ubuntu/software/actionset_editor/ActionGroups/kill_pose.d6a | Hiwonder's code |
| left_move | 4 | 800 | /home/ubuntu/software/actionset_editor/ActionGroups/left_move.d6a | Hiwonder's code |
| navigation_pick | 6 | 4300 | /home/ubuntu/software/actionset_editor/ActionGroups/navigation_pick.d6a | Hiwonder's code |
| navigation_pick_debug | 4 | 2500 | /home/ubuntu/software/actionset_editor/ActionGroups/navigation_pick_debug.d6a | Hiwonder's code |
| open_LM | 18 | 9000 | /home/ubuntu/software/actionset_editor/ActionGroups/open_LM.d6a | Hiwonder's code |
| place_food_waste | 7 | 5200 | /home/ubuntu/software/actionset_editor/ActionGroups/place_food_waste.d6a | Hiwonder's code |
| place_hazardous_waste | 7 | 6500 | /home/ubuntu/software/actionset_editor/ActionGroups/place_hazardous_waste.d6a | Hiwonder's code |
| place_recyclable_waste | 7 | 6500 | /home/ubuntu/software/actionset_editor/ActionGroups/place_recyclable_waste.d6a | Hiwonder's code |
| place_residual_waste | 7 | 5200 | /home/ubuntu/software/actionset_editor/ActionGroups/place_residual_waste.d6a | Hiwonder's code |
| right_move | 4 | 800 | /home/ubuntu/software/actionset_editor/ActionGroups/right_move.d6a | Hiwonder's code |
| slam | 1 | 1000 | /home/ubuntu/software/actionset_editor/ActionGroups/slam.d6a | Hiwonder's code |
| stand_flip | 1 | 300 | /home/ubuntu/software/actionset_editor/ActionGroups/stand_flip.d6a | Hiwonder's code |
| stand_high | 1 | 500 | /home/ubuntu/software/actionset_editor/ActionGroups/stand_high.d6a | Hiwonder's code |
| stand_low | 1 | 500 | /home/ubuntu/software/actionset_editor/ActionGroups/stand_low.d6a | Hiwonder's code |
| stand_middle | 1 | 500 | /home/ubuntu/software/actionset_editor/ActionGroups/stand_middle.d6a | Hiwonder's code |
| stepping | 8 | 1550 | /home/ubuntu/software/actionset_editor/ActionGroups/stepping.d6a | Hiwonder's code |
| target_1 | 7 | 5200 | /home/ubuntu/software/actionset_editor/ActionGroups/target_1.d6a | Hiwonder's code |
| target_2 | 7 | 6500 | /home/ubuntu/software/actionset_editor/ActionGroups/target_2.d6a | Hiwonder's code |
| target_3 | 7 | 6500 | /home/ubuntu/software/actionset_editor/ActionGroups/target_3.d6a | Hiwonder's code |
| turn_left_high | 4 | 400 | /home/ubuntu/software/actionset_editor/ActionGroups/turn_left_high.d6a | Hiwonder's code |
| turn_left_low | 4 | 400 | /home/ubuntu/software/actionset_editor/ActionGroups/turn_left_low.d6a | Hiwonder's code |
| turn_left_middle | 4 | 600 | /home/ubuntu/software/actionset_editor/ActionGroups/turn_left_middle.d6a | Hiwonder's code |
| turn_right_high | 4 | 400 | /home/ubuntu/software/actionset_editor/ActionGroups/turn_right_high.d6a | Hiwonder's code |
| turn_right_low | 4 | 400 | /home/ubuntu/software/actionset_editor/ActionGroups/turn_right_low.d6a | Hiwonder's code |
| turn_right_middle | 4 | 600 | /home/ubuntu/software/actionset_editor/ActionGroups/turn_right_middle.d6a | Hiwonder's code |
| twist | 25 | 13200 | /home/ubuntu/software/actionset_editor/ActionGroups/twist.d6a | Hiwonder's code |
| twist_f | 10 | 4700 | /home/ubuntu/software/actionset_editor/ActionGroups/twist_f.d6a | Hiwonder's code |
| twist_l | 6 | 2000 | /home/ubuntu/software/actionset_editor/ActionGroups/twist_l.d6a | Hiwonder's code |
| wave | 13 | 4400 | /home/ubuntu/software/actionset_editor/ActionGroups/wave.d6a | Hiwonder's code |
| wave_and_grip | 41 | 18300 | /home/ubuntu/software/actionset_editor/ActionGroups/wave_and_grip.d6a | Hiwonder's code |
| xianwei | 3 | 3000 | /home/ubuntu/software/actionset_editor/ActionGroups/xianwei.d6a | Hiwonder's code |
| yes | 16 | 2400 | /home/ubuntu/software/actionset_editor/ActionGroups/yes.d6a | Hiwonder's code |
| dance_1 | does not apply | does not apply | the program app/app/perform_actions.py, function dance; not a file | Hiwonder's code |
<!-- END GENERATED -->

</details>

<details>
<summary>Servo positions of the stored poses</summary>

<!-- BEGIN GENERATED table file=data/api/stored-motions.yaml columns=name,moves,servo_positions,known_by where=kind:pose notes=no -->
| Name | Moves | Servo positions (ID=counts) | Known by |
|---|---|---|---|
| 0 | legs-and-arm | 1=212; 2=788; 3=410; 4=590; 5=500; 6=500; 7=212; 8=788; 9=410; 10=590; 11=500; 12=500; 13=212; 14=788; 15=410; 16=590; 17=500; 18=500; 19=500; 20=500; 21=500; 22=500; 23=500; 24=500 | Hiwonder's code |
| 01 | legs-and-arm | 1=632; 2=384; 3=305; 4=693; 5=441; 6=561; 7=662; 8=338; 9=284; 10=715; 11=500; 12=496; 13=613; 14=386; 15=304; 16=705; 17=560; 18=437; 19=500; 20=720; 21=130; 22=150; 23=500; 24=500 | Hiwonder's code |
| 500 | legs-and-arm | 1=500; 2=500; 3=500; 4=500; 5=500; 6=500; 7=500; 8=500; 9=500; 10=500; 11=500; 12=500; 13=500; 14=500; 15=500; 16=500; 17=500; 18=500; 19=500; 20=500; 21=500; 22=500; 23=500; 24=500 | Hiwonder's code |
| body_1 | legs-and-arm | 1=555; 2=454; 3=400; 4=591; 5=435; 6=552; 7=544; 8=488; 9=402; 10=565; 11=580; 12=420; 13=547; 14=346; 15=282; 16=742; 17=564; 18=434; 19=500; 20=720; 21=130; 22=150; 23=500; 24=500 | Hiwonder's code |
| garbage_pick_init | legs-and-arm | 1=700; 2=300; 3=300; 4=700; 5=500; 6=500; 7=700; 8=300; 9=300; 10=700; 11=500; 12=500; 13=700; 14=300; 15=300; 16=700; 17=500; 18=500; 19=500; 20=500; 21=125; 22=165; 23=500; 24=700 | Hiwonder's code |
| init | legs-and-arm | 1=660; 2=340; 3=320; 4=680; 5=470; 6=530; 7=660; 8=340; 9=320; 10=680; 11=500; 12=500; 13=660; 14=340; 15=320; 16=680; 17=530; 18=470; 19=500; 20=720; 21=130; 22=150; 23=500; 24=500 | Hiwonder's code |
| init_horizontal | legs-and-arm | 1=597; 2=403; 3=397; 4=598; 5=471; 6=530; 7=603; 8=393; 9=395; 10=600; 11=500; 12=498; 13=593; 14=403; 15=397; 16=598; 17=528; 18=471; 19=499; 20=810; 21=180; 22=150; 23=499; 24=499 | Hiwonder's code |
| init_pose | legs-and-arm | 1=660; 2=340; 3=320; 4=680; 5=470; 6=530; 7=660; 8=340; 9=320; 10=680; 11=500; 12=500; 13=660; 14=340; 15=320; 16=680; 17=530; 18=470; 19=500; 20=720; 21=130; 22=150; 23=500; 24=500 | Hiwonder's code |
| kill_pose | legs-and-arm | 1=656; 2=345; 3=313; 4=688; 5=476; 6=524; 7=659; 8=339; 9=306; 10=688; 11=499; 12=501; 13=653; 14=346; 15=310; 16=688; 17=526; 18=472; 19=498; 20=650; 21=100; 22=151; 23=498; 24=695 | Hiwonder's code |
| slam | legs-and-arm | 1=596; 2=401; 3=408; 4=591; 5=471; 6=529; 7=606; 8=394; 9=406; 10=590; 11=498; 12=500; 13=596; 14=401; 15=407; 16=589; 17=528; 18=472; 19=499; 20=719; 21=118; 22=143; 23=498; 24=499 | Hiwonder's code |
| stand_flip | legs-and-arm | 1=138; 2=862; 3=110; 4=890; 5=500; 6=500; 7=138; 8=862; 9=110; 10=890; 11=500; 12=500; 13=138; 14=862; 15=110; 16=890; 17=500; 18=500; 19=500; 20=720; 21=130; 22=150; 23=500; 24=500 | Hiwonder's code |
| stand_high | legs-and-arm | 1=325; 2=675; 3=598; 4=402; 5=500; 6=500; 7=325; 8=675; 9=598; 10=402; 11=500; 12=500; 13=325; 14=675; 15=598; 16=402; 17=500; 18=500; 19=500; 20=720; 21=130; 22=150; 23=500; 24=500 | Hiwonder's code |
| stand_low | legs-and-arm | 1=700; 2=300; 3=222; 4=778; 5=500; 6=500; 7=700; 8=300; 9=222; 10=778; 11=500; 12=500; 13=700; 14=300; 15=222; 16=778; 17=500; 18=500; 19=500; 20=720; 21=130; 22=150; 23=500; 24=500 | Hiwonder's code |
| stand_middle | legs-and-arm | 1=588; 2=412; 3=410; 4=590; 5=500; 6=500; 7=588; 8=412; 9=410; 10=590; 11=500; 12=500; 13=588; 14=412; 15=410; 16=590; 17=500; 18=500; 19=500; 20=720; 21=130; 22=150; 23=500; 24=500 | Hiwonder's code |
| reset | arm | not written up yet | Hiwonder's code |
| init | arm | not written up yet | Hiwonder's code |
| open | arm | not written up yet | Hiwonder's code |
| close | arm | not written up yet | Hiwonder's code |
<!-- END GENERATED -->

</details>

### Dances and stances that move the legs only

These ten have no file: they are worked out by a program, so they have no steps and no fixed length.

<details>
<summary>Effect, last stance and user of two dances and eight stances</summary>

<!-- BEGIN GENERATED table file=data/api/stored-motions.yaml columns=name,kind,effect,starts_from,ends_in,used_by,known_by where=moves:legs -->
| Name | Kind | Effect | Starts from | Ends in | Used by | Known by |
|---|---|---|---|---|---|---|
| dance_2 | motion | A walking dance: body tilts, a turn of the body, short walks in many directions and two circles. | not recorded | DEFAULT_POSE | phone app, Robot Performance screen | Hiwonder's code |
| dance_3 | motion | Tilts the body round in growing and shrinking circles over standing feet. | not recorded | DEFAULT_POSE_M | phone app, Robot Performance screen | Hiwonder's code |
| DEFAULT_POSE | built-in-stance | The standard stance. | not recorded | this stance | the phone app modes and most examples; gait -2 on /controller/traveling | Hiwonder's code |
| DEFAULT_POSE_M | built-in-stance | The standard stance with the body 25 mm higher. | not recorded | this stance | keyboard control and, while mapping, the gamepad program; body_circle, body_wave, intelligent_pick and dance_3 | Hiwonder's code |
| NARROW_POSE | built-in-stance | A narrow, low stance with the feet close to the body. | not recorded | this stance | none of the maker's programs on the robot | Hiwonder's code |
| SLAM_POSE | built-in-stance | The standard stance with the body 30 mm higher. | not recorded | this stance | object_volume_measurement and automatic_pick of the package example; gait -1 on /controller/traveling, which the PC program sends when a button is released | Hiwonder's code |
| HOLE_POSE | built-in-stance | A wide stance with a high body. | not recorded | this stance | none of the maker's programs on the robot | Hiwonder's code |
| SHRINK_POSE | built-in-stance | The highest of the built-in stances, with the feet drawn in to the sides. | not recorded | this stance | none of the maker's programs on the robot | Hiwonder's code |
| SIDE_SHIFT_POSE | built-in-stance | A stance with all feet far out to the sides and front and rear feet closer together. | not recorded | this stance | none of the maker's programs on the robot | Hiwonder's code |
| RELAX_POSE | built-in-stance | Feet at the height of the hips. | not recorded | not recorded | none of the maker's programs on the robot | Hiwonder's code |

- **dance_2:** It walks short distances in many directions, so it needs free floor on all sides. A stop sent about 5 to 9 seconds after the start is forgotten by the code, and the dance goes on; send it again. The time it takes is worked out while it runs. The name stop on /controller/run_actionset ends it; 0.5 s later all servos jump to the stored pose init_pose.
- **dance_3:** The time it takes is worked out while it runs. The name stop on /controller/run_actionset ends it; 0.5 s later all servos jump to the stored pose init_pose.
- **DEFAULT_POSE:** On the scale of /controller/set_pose_euler its height is 130. The legs of the start pose, stored as the file init, are the same within 5 counts.
- **DEFAULT_POSE_M:** On the scale of /controller/set_pose_euler its height is 155.
- **NARROW_POSE:** On the scale of /controller/set_pose_euler its height is 130. That number is the one of DEFAULT_POSE although the body is 20 mm lower. The public code uses the stance on the narrow bridge.
- **SLAM_POSE, HOLE_POSE:** On the scale of /controller/set_pose_euler its height is 160.
- **SHRINK_POSE:** On the scale of /controller/set_pose_euler its height is 180.
- **SIDE_SHIFT_POSE:** On the scale of /controller/set_pose_euler its height is 130.
- **RELAX_POSE:** It cannot be asked for: the code has no height entry for it, so a request for it fails.
<!-- END GENERATED -->

</details>

<details>
<summary>Place in the code of two dances and eight stances</summary>

<!-- BEGIN GENERATED table file=data/api/stored-motions.yaml columns=name,steps,duration_ms,stored_in,known_by where=moves:legs notes=no -->
| Name | Steps | Duration (ms) | Stored in | Known by |
|---|---|---|---|---|
| dance_2 | does not apply | does not apply | the program app/app/perform_actions.py, function dance_routine; not a file | Hiwonder's code |
| dance_3 | does not apply | does not apply | the program app/app/perform_actions.py, function twist; not a file | Hiwonder's code |
| DEFAULT_POSE | does not apply | does not apply | src/driver/controller/controller/build_in_pose.py | Hiwonder's code |
| DEFAULT_POSE_M | does not apply | does not apply | src/driver/controller/controller/build_in_pose.py | Hiwonder's code |
| NARROW_POSE | does not apply | does not apply | src/driver/controller/controller/build_in_pose.py | Hiwonder's code |
| SLAM_POSE | does not apply | does not apply | src/driver/controller/controller/build_in_pose.py | Hiwonder's code |
| HOLE_POSE | does not apply | does not apply | src/driver/controller/controller/build_in_pose.py | Hiwonder's code |
| SHRINK_POSE | does not apply | does not apply | src/driver/controller/controller/build_in_pose.py | Hiwonder's code |
| SIDE_SHIFT_POSE | does not apply | does not apply | src/driver/controller/controller/build_in_pose.py | Hiwonder's code |
| RELAX_POSE | does not apply | does not apply | src/driver/controller/controller/build_in_pose.py | Hiwonder's code |
<!-- END GENERATED -->

</details>

**Next:** [sensor interfaces](sensor-interfaces.md) to read what the robot senses, or [stored motion files](../rebuild/stored-motion-files.md) to make a motion of your own or check one.

## Open questions

Nobody has watched these motions for this page, so what they do on the floor, how much room they need and whether one can tip the robot over is open. Try one on a stand first, with hands clear, and never `wave_and_grip` or `stand_flip`.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Every motion of legs and arm:** never play `wave_and_grip` or `stand_flip`. Play `500`, `xianwei`, `kill_pose` and `open_LM` only on a stand with the feet clear, the last two because nobody knows what they are for. Play each other motion once on a stand, hands clear of the joints and one near the power switch. Only if its legs kept clear of each other and of the body, play it once on the floor with free space on all sides and somebody ready to catch the body; enter how much free space it needs and whether it can tip the robot over.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>23 places cited</summary>

  - src/driver/controller/controller/move_controller.py, function run_actionset_callback
  - src/driver/controller/config/init_pose.yaml
  - src/simulations/rospider_description/urdf/base.urdf.xacro
  - src/example/example/mediapipe_example/include/pose_control.py the call of run_action
  - src/bringup/launch/bringup.launch.py action_name
  - src/example/example/opencv_example/include/color_recognition_node.py the call of run_action
  - src/slam/launch/rtabmap_slam.launch.py action_name
  - src/driver/controller/controller/move_controller.py function run_actionset_callback
  - src/slam/launch/include/robot.launch.py action_name
  - src/driver/controller/controller/build_in_pose.py DEFAULT_POSE
  - src/driver/controller/controller/move_controller.py function set_traveling_callback
  - src/driver/controller/controller/build_in_pose.py DEFAULT_POSE_M
  - src/peripherals/peripherals/joystick_control.py the class CmdParam
  - src/driver/controller/controller/build_in_pose.py NARROW_POSE
  - src/driver/controller/controller/build_in_pose.py SLAM_POSE
  - src/driver/controller/controller/build_in_pose.py HOLE_POSE
  - src/driver/controller/controller/build_in_pose.py SHRINK_POSE
  - src/driver/controller/controller/build_in_pose.py SIDE_SHIFT_POSE
  - src/driver/controller/controller/build_in_pose.py RELAX_POSE
  - src/simulations/robot_moveit_config/config/rospider.srdf group_state reset
  - src/simulations/robot_moveit_config/config/rospider.srdf group_state init
  - src/simulations/robot_moveit_config/config/rospider.srdf group_state open
  - src/simulations/robot_moveit_config/config/rospider.srdf group_state close

  </details>

- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2)): page 43
- [Hiwonder's manual, chapter 7](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/7_ROS+Machine_Learning_Course.html) ([details](../overview/references.md#maker-manual-chapter-7)): page 42
- [Hiwonder's manual, chapter 8](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/8_Robotic_Arm_Vision_Applications.html) ([details](../overview/references.md#maker-manual-chapter-8)): section 8.1.1
- [Hiwonder's phone program (Android)](https://drive.google.com/drive/folders/1SzHDghipgb-eiQit991knCaPnlXYtHrh#WonderNex-V1.1.3.apk) ([details](../overview/references.md#maker-android-app))
  - section "ROSpider.db"
  - section "SpiderShowModeActivity"
- [Hiwonder's simulation package](https://drive.google.com/drive/folders/14vpqxGBRmrJOEMnqXS1iwp8ipDndMqwE#simulations.zip) ([details](../overview/references.md#maker-simulation-package)): section "robot_moveit_config"
- [SpiderPi Pro code](https://github.com/Hiwonder/SpiderPi-Pro) ([details](../overview/references.md#maker-spiderpi-pro-source)): section "action_groups/wave_and_grip.d6a"

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
