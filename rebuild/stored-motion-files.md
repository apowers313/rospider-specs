<!--
title: Stored motion files
description: "How to write the stored motions and the program that plays them -- file format, player, start pose, stop, how the motions are built up, and how to check a file made again."
part: rebuild
status: draft
order: 59
group: The robot programs
-->
# Stored motion files

A stored motion makes the robot take its start pose, wave, kick, or pick something up. It is a list of positions for all 24 servos, each with a time, which the robot takes one after the other. Walking is not made this way, because the [walking program](walking-program.md) works out its steps as it goes. Three things are made here, and nothing is bought: the motion files, the player that reads them, and the small program that puts the robot on its feet at power-on. They must work together with the walking program, which plays motions by name, and with the [servo program](servo-program.md), which moves the servos. Remember one consequence: every step holds the legs too, so playing a motion made for the arm also puts the legs into its stance.

This page rests on the 60 files of the examined robot and on the maker's code, both read. No motion was played for it; only the start pose was seen, at power-on.

You can make 39 of the 60 files again exactly. Fourteen of them are poses of a single row, and an empty file is the fifteenth. The others move the legs as files of the maker's older robot JetHexa do, which are [public under the MIT license](../overview/references.md#maker-jethexa-source): 16 are written out on this page, and seven you [download and convert](stored-motion-files-public-and-described.md). The last is a [public file](stored-motion-files-public-and-described.md#motions-taken-from-openly-licensed-files) as it stands.

The other 21 are described only by what they do, with rounded places and times. Their steps exist nowhere but on the robot's storage, which this spec does [not copy](../NOTICE.md#material-that-belongs-to-others). The maker's programs ask for 11 of these by name. They take whatever file has that name, so your own version serves them as well.

<!-- BEGIN GENERATED hazards id=stored-motion-of-another-robot form=short -->
- HAZARD: The stored motion `wave_and_grip` sends legs and arm to positions meant for another robot. ([full text](../api/walking.md#play-a-stored-motion))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=stored-motion-stop-jumps form=short -->
- HAZARD: The name `stop` on `/controller/run_actionset` makes all legs and the arm jump to the start pose within 0.2 seconds. ([full text](../api/walking.md#play-a-stored-motion))
<!-- END GENERATED -->

The drawing shows that there is no single player: each program that plays motions carries one of its own, and all of them end at the servo program.

```mermaid
flowchart TB
  R["any program,<br/>by the name of a motion"] -->|"/controller/run_actionset"| P1["player in the<br/>walking program<br/>/controller"]
  E["motion editor"] --> F[("motion files<br/>*.d6a")]
  F --> P1
  F --> P2["player in the<br/>start pose program<br/>/init_pose"]
  F --> P3["players in<br/>example programs"]
  P1 -->|"/servo_controller"| C["servo program<br/>/controller_manager"]
  P2 -->|"/servo_controller"| C
  P3 -->|"/servo_controller"| C
  P1 -->|"/action_complete:<br/>false, then true"| A["whoever wants to know<br/>when the motion is over"]
```

## How it works

Follow the motion `wave`. A program publishes this name on the [topic](../api/ros2-basics.md#how-a-reading-reaches-your-program) `/controller/run_actionset`, a named channel for messages. The walking program (`/controller`) hands the name to its player. The player finds the file `wave.d6a`, says false on the topic `/action_complete`, and opens the file.

Each row of the file is one step. The first row holds the time 500 ms and 24 positions in counts, the servo's unit of position: 0 to 1000 over [240 degrees](../hardware/servos.md#position-units). The player publishes the positions on `/servo_controller` with a move time of 0.5 s. The servo program (`/controller_manager`) receives them and moves the servos. Meanwhile the player sleeps 0.5 s, and then it reads the next row. After the 13th row there is nothing left, so it says true on `/action_complete`.

This has three consequences:

- **The player does not know whether the servos arrived.** It only waits as long as they should take, so the times in the file must be long enough.
- **A stop takes effect between two rows,** never within one.
- **Two programs can play at the same time,** because no player knows of the other.

How this is known: Hiwonder's code (`action_group_controller.py`, `move_controller.py`).

## What you need

Little is needed, because Python already reads and writes this kind of file:

- Python 3.10 with its own module `sqlite3`. No other library is needed to read or write a file.
- The [servo program](servo-program.md), whose package holds the player.
- The folder `/home/ubuntu/software/actionset_editor/ActionGroups`, where all of the maker's programs that work look for motions. The computer and the [container](../software/container.md), the Docker container in which the robot's programs run, share this folder. So the [motion editor](desktop-tools.md) and the players see the same files.

The folder and its files belong to the user `ubuntu` and its group. The folder has the mode 775. The files have 664, except `target_1` and `target_2` with 644 and `target_3` with 600, which only its owner can read. Nothing depends on this difference, because the maker's programs run as `ubuntu`; give all of yours 664. The editor, which runs in the container as `ubuntu` like the players, needs the right to write there. The players only read.

How this is known: Hiwonder's code; owner and modes measured on 2026-12-29.

## File format

The files are what the editor and every player have in common, so a file made again must have this form. A file is an SQLite 3 database, UTF-8, with one table named `ActionGroup`. A row is one step. The name of the motion is the file name without `.d6a`; it stands nowhere inside.

| Place | Column | Type | Meaning |
|---|---|---|---|
| 1 | `Index` | `INTEGER`, primary key, counts up by itself, not null | number of the step, from 1 without gaps |
| 2 | `Time` | `INT` | time of the step in milliseconds: the servos move for so long, and the player waits for so long |
| 3 to 26 | `Servo1` to `Servo24` | `INT` | position of servo 1 to 24 in counts; 0 to 1000 in all 60 files |

`Index` is a reserved word of SQLite, so write it in brackets or double quotes: `"Index" INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL`. Because the number counts up by itself, SQLite adds a table `sqlite_sequence` of its own.

To work with the original programs, a file must meet three conditions:

- **The columns stand in this order.** The player takes them by their place and not by their name, so the third column is servo 1, whatever it is called.
- **The numbers of the rows give their order.** The player asks for no order, and SQLite then returns the rows by rising number.
- **All values are whole numbers.** A reader must accept positions below 0 and above 1000 all the same, because the motion editor [stores a position read by hand](desktop-tools.md#the-table-of-steps) as it comes. The servo program cuts it when it is played.

The files use the page size 4096 and no write-ahead log, but the player does not care about either. Two more differences exist among the 60 files, and neither needs copying:

- **The form of the key.** In 33 files it has the form that the motion editor writes: it is also `UNIQUE`, with SQLite's conflict rule `FAIL` for "not null" and `ABORT` for "unique". This adds an index and nothing that a reader can notice. The other 27 have the plain form above; write that one.
- **The number of servos.** The file `wave_and_grip` has 23 servo columns, named `Servo1` to `Servo18` and `Servo21` to `Servo25`. Taken by place, its columns 19 to 23 drive the servos 19 to 23.

How this is known: Hiwonder's files, all 60 opened and compared, and Hiwonder's code.

## The player

The player turns a file into messages for the servo program. It is the class `ActionGroupController` in the module `servo_controller.action_group_controller`. Many programs call it, so the names and the order of the arguments are fixed:

| Call | Arguments |
|---|---|
| `ActionGroupController(pub, action_path, status_pub=None)` | a publisher of `servo_controller_msgs/msg/ServosPosition` on `servo_controller`; the folder; a publisher of `std_msgs/msg/Bool`, or nothing |
| `run_action(actNum, lock_servos='')` | the name without ending; positions that replace the stored ones |
| `start_action_thread(actNum, lock_servos='')` | the same; returns at once |
| `stop_action_group()` | none |

A player remembers two things: whether it is playing (attribute `running_action`), and whether a stop was asked for (`stop_running`). No program of the maker looks at the two from outside, so you may name them as you like.

### The steps of `run_action`

All playing goes through this one call, which returns only when the motion is over:

1. If it is playing, or the name is `None`, return at once.
2. Forget an earlier request to stop.
3. Join the folder and the name with `.d6a` as a path, so that the folder may be given with or without a slash at its end. If there is no such file, print a line and return. Nothing is published. The original's line names only the folder; name the file in yours, in any words, because no program reads the line.
4. Note that it is playing. Publish false with `status_pub`, if there is one. This comes before the file is opened.
5. Open the file and ask for all rows.
6. Take the next row. Then look at the request to stop. If there is one, forget it and go to step 9 without publishing true.
7. If there was no row left, publish true and go to step 9.
8. Publish one message with the unit `pulse`, which means counts, the duration `Time` / 1000 in seconds, and an entry for each servo column in order, with the numbers 1, 2, 3 and so on. Then sleep `Time` / 1000 seconds and go to step 6.
9. Note that it is not playing, and close the file.

The argument `lock_servos` acts in step 8. If it holds the servo number **as text**, as in `{'24': 700}`, its value replaces the stored one, in every row. Other keys do nothing. The call `start_action_thread` returns without doing anything if the player is playing. Otherwise it runs `run_action` in a thread that ends with the program. The original sets the note "playing" only in step 4, inside that thread. So a second start directly after the first can slip through, and both motions then play at once (19 of 300 tries on a fast computer). By the same order a stop asked for directly after a start could be forgotten in step 2; that never happened in 300 tries. In yours, do steps 1, 2 and the note of step 4 under a lock before the thread starts, and take the note back if there is no file.

A caller notices five things that follow from these steps:

- A stop during the last row is seen after that row, so no true is sent then either.
- A stop asked for while nothing plays has no effect on the next motion.
- A file without rows, such as `black_flutter`, gives false and at once true.
- Each motion lasts slightly longer than the sum of its times, by the work between the rows.
- When true goes out in step 7, the note "playing" still stands for a moment, until step 9. A listener that asks for the next motion at once can therefore be ignored. In yours, clear the note first and then publish true.

### A file that cannot be read

Here the original gets stuck. A file that is no motion raises an error after step 4, and so does an empty or non-numeric field in the middle of a motion. The note "playing" stays, so this player never plays again. The last word on the status topic stays false too. So the [walking program](#playing-by-topic) would refuse further motions even if the note were cleared. A negative time has the same effect: its message still goes out, and then the wait raises an error. A number with a fraction does no harm, because the player passes it on and the servo program cuts it; text that spells a number is played too. In yours, read and test all rows before step 4. Accept fractions, and refuse the file for an empty or non-numeric field or a negative time. Then print a line, publish nothing and return without an error, as for a missing file, so that the [start pose program](#the-start-pose) still offers its service. After any later error clear the note **and** publish true.

How this is known: Hiwonder's code (`action_group_controller.py`). The editor on the robot has a second player with the same steps that writes to the control board directly; see [desktop tools](desktop-tools.md#playing-and-deleting-files).

## Playing by topic

A program need not call the player itself. It can send a name to the walking program, which decides whether to play it. The walking program has one player, with a publisher on `/action_complete`. It also listens to that topic and remembers the last word, whoever sent it. At the start this word is true.

A message on `/controller/run_actionset` has the type `interfaces/msg/RunActionSet`. The program looks only at its field `action_path`; the field `interrupt` in the message you send is not read.

| `action_path` | What it does |
|---|---|
| `stop` | the steps below, whatever is going on |
| `dance_1`, `dance_2`, `dance_3` | if the last word is true, passes the name on to `/perform_actions/actions`, with `interrupt` true; otherwise nothing. The dances are not files; they belong to [the program /perform_actions](app-programs-dances.md) |
| anything else | if the last word is true, starts the motion of that name in a thread; otherwise nothing |

The name `stop` does more than end a motion: it also puts the robot into its start pose, and fast.

1. Ask the player to stop.
2. Publish the name `stop`, with `interrupt` true, on `/perform_actions/actions`. This is always done, also when no dance runs.
3. Wait 0.5 s. During steps 1 to 4 the program handles no message of its other topics.
4. Play the motion `init_pose` and wait for it: false, one row of 0.2 s for all 24 servos, true.

The half second is too short for a long row. If the row under way at step 1 has more than 0.5 s left, the player is still playing at step 4. Then `init_pose` is left out, no true comes, and new motions are ignored until `stop` is sent once more.

How this is known: Hiwonder's code (`move_controller.py`, function `run_actionset_callback`); not tried.

## The start pose

The first motion that a robot plays is its start pose, `init`. At power-on a small program, `init_pose`, plays it to put the robot on its feet. The program runs once and then only stays alive. It is described here because it plays a stored motion, but it is part of the package `controller`. So build it together with the [walking program](walking-program.md), not with the servo program.

1. Start the node `init_pose`. Make publishers on `servo_controller` and `joint_controller`, queue 1. The second is never used.
2. Wait without a time limit until the service `/controller_manager/init_finish` exists, which tells that the servo program is ready. The servo program subscribes before it offers that service, but this program does not check that its publisher has found the subscription. So in principle the first message can be lost; wait for one subscriber in yours.
3. Read the setting `type`.
   - `action`: play the motion named in `action.action_name` and wait for its end. No status is published.
   - `servo`: publish one message for servos 19 to 24 with the unit `pulse`, the positions `servo.id19` to `servo.id24` and the time `servo.duration`. At once afterwards make a [walking object](walking-program.md) and let it take the stance `DEFAULT_POSE` in 2 s. Arm and legs move together.
   - anything else: move nothing.
4. Offer the service `/init_pose/init_finish`, of the type `std_srvs/srv/Trigger`, which always answers with success. Write `start` to the log, in bold green like the [servo program](servo-program.md#start). Then wait for the end. If the file of the motion is missing, the player prints its line, step 4 follows all the same, and the robot stays as it is. If the file is broken, the error ends this program before step 4, so the service never appears.

The settings file `config/init_pose.yaml` holds these settings under the name `/**`, which means any node:

| Setting | Value | Meaning |
|---|---|---|
| `type` | "action" | which branch of step 3 is taken |
| `action.action_name` | "01" | the motion to play, unless the launch file replaces it |
| `servo.id19`, `servo.id20`, `servo.id21`, `servo.id22`, `servo.id23`, `servo.id24` | 500, 650, 40, 215, 500, 500 | positions of the arm servos in counts, for the type `servo` |
| `servo.duration` | 1 | time for the arm in seconds, for the type `servo` |

The launch file `init_pose.launch.py`, the script that starts the program, takes the arguments `namespace` (empty), `use_namespace` (`false`) and `action_name` (empty). The first two are declared and never used. If `action_name` is not empty, the launch file replaces the name in a temporary copy of the settings. The normal start gives `init`, so the "01" of the settings file is not what the robot plays.

That copy is made by `RewrittenYaml` of `nav2_common` with conversion of types. So a name made of digits only, such as `500`, would arrive as a number and end the program (inferred). Like the [other launch files](launch-tree.md) this one needs the environment variable `need_compile`, sends output to the screen, and sets no node name.

How this is known: Hiwonder's code (`init_pose.py`, `init_pose.yaml`, `init_pose.launch.py` of the package `controller`). That the start plays `init` was measured (`ros-parameters.txt`).

## The 60 motions and where each is described

The programs are now complete; what remains are the files they play. Make `init` first, because [without it](commissioning-container.md) the robot does not stand up at the start. What each motion is for, and which programs play it, is on [stored motions](../api/stored-motions.md#which-motion-to-use).

| Files | Number | How you get them |
|---|---|---|
| poses, among them `init` | 14 | exactly, from [poses](#poses) |
| walking and turning | 12 | exactly, from [walking cycles](#walking-cycles) |
| `yes`, `twist_l`, `kick`, `clap` | 4 | exactly, from [gestures](#gestures) |
| `wave`, `stepping` | 2 | your own version, [from a description](#wave-and-stepping) or from the JetHexa file of the same name |
| motions of the arm | 11 | your own version, from the description under [picking and placing](#picking-and-placing) |
| `black_flutter` | 1 | make a file with the table and no row |
| `attack`, `forward_flutter`, `back_flutter`, `left_move`, `right_move`, `twist`, `twist_f` | 7 | exactly, by a [short recipe](stored-motion-files-public-and-described.md#motions-taken-from-openly-licensed-files) from the maker's openly licensed [JetHexa code](../overview/references.md#maker-jethexa-source) |
| `wave_and_grip` | 1 | the same file is [public](stored-motion-files-public-and-described.md#motions-taken-from-openly-licensed-files); better leave it out, because it is made for another robot |
| `climb_stairs`, `climb_stairs_1`, `_2`, `_4`, `_5`, `_6`, `open_LM`, `xianwei` | 8 | your own version [from a description](stored-motion-files-public-and-described.md#motions-described-only-by-what-they-do); no program plays them |

How this is known: Hiwonder's files on both sides, opened and compared.

## How a leg position is written here

The motions are built from few leg shapes, so the sections below do not list 18 leg positions for every row. They say a shape once for all six legs, by three offsets from count 500:

- **H** for the hip: positive swings the foot forward.
- **U** for the upper leg: positive lifts it.
- **K** for the lower leg: positive swings the foot outward.

The legs are LF, LM and LR (left front, middle and rear) and RF, RM and RR on the right. An offset that is added on one side is subtracted on the other. For example, U = 200 and K = -200 on the left front leg mean servo 3 at 300 and servo 1 at 700:

| | Hip | Upper leg | Lower leg |
|---|---|---|---|
| left legs: count | 500 + H | 500 - U | 500 - K |
| right legs: count | 500 - H | 500 + U | 500 + K |
| servo of LF, LM, LR | 5, 11, 17 | 3, 9, 15 | 1, 7, 13 |
| servo of RF, RM, RR | 6, 12, 18 | 4, 10, 16 | 2, 8, 14 |

### The five stances

The motions below stand in five stances, in which all legs have the same shape and H = 0. The drawing shows one leg from the side in each, with the body at the left:

![One leg from the side in the five stances straight, low, work, middle and high, with U, K and the place of the foot for each](../images/stored-motion-files/five-stances.svg)

| Stance | U | K | Foot: distance, height (mm) | Same legs as the pose |
|---|---|---|---|---|
| work | 200 | -200 | 97, -66 | `garbage_pick_init` |
| low | 278 | -200 | 115, -46 | `stand_low` |
| middle | 90 | -88 | 118, -95 | `stand_middle` |
| high | -98 | 175 | 155, -148 | `stand_high` |
| straight | 0 | 0 | 122, -123 | `500` |

You can work out the place of the foot for any other offsets. One count is 0.24 degrees, so the hip turns by 0.24 H degrees. With a = 0.24 U degrees and b = 0.24 K degrees, the foot is at the distance 45.05 + 77.03 cos(a) + 123.5 sin(a + b) mm from the hip axis, and at the height 77.03 sin(a) - 123.5 cos(a + b) mm above the axis of the upper leg.

### Leg groups and the usual arm pose

Two more terms save repetition. The legs move in two groups of three, as in the [tripod gait](../api/walking.md#how-the-feet-take-turns): **group A** is LF, LR and RM; **group B** is LM, RF and RR.

The **usual arm pose** is 500, 720, 130, 150, 500, 500 for servos 19 to 24, the same in every row. The maker made the leg motions for its older robot JetHexa, whose files have 18 servo columns. A helper of the [motion editor](desktop-tools.md#two-files-to-leave-out) added the six columns with this pose.

How this is known: the offsets were worked out from Hiwonder's files; the lengths are those of the [walking code](../hardware/mechanical.md). Which way a sign moves the foot was worked out from the walking motions, not seen. The helper is `action_change.py` in the folder of the editor.

## Poses

The simplest motion is a pose, a file with a single row. There are fourteen. Their 24 positions are listed in full under [servo positions of the stored poses](../api/stored-motions.md#every-motion-of-legs-and-arm), and the time is the duration given there. To make one again, write that one row. `init` and `init_pose` hold the same positions and differ only in the time: 1000 ms for the start at power-on and 200 ms for the jump after a `stop`.

How this is known: Hiwonder's files; the listed positions were compared with them.

## Walking cycles

These 12 files hold four rows each, one cycle of walking or turning. Play one again and again to walk. No program of the maker plays them, so the maker's programs run without them. All use the usual arm pose.

### Ahead and back

The two groups take turns. In rows 1 and 3 one group stands and pushes while the other swings through the air; in rows 2 and 4 the group in the air comes down. The hip offset h sets the length of the step:

| Row | Group A | Group B | Time |
|---|---|---|---|
| 1 | on the floor, H = -h | lifted, H = +h | t1 |
| 2 | on the floor, H = -h | on the floor, H = +h | t2 |
| 3 | lifted, H = +h | on the floor, H = -h | t1 |
| 4 | on the floor, H = +h | on the floor, H = -h | t2 |

"On the floor" means the U and K of the stance; "lifted" means these two changed as the next table says. `back_high`, `back_middle` and `back_low` are the same as the three files here with the sign of h turned round:

| File | Stance | h | Lifted means | t1, t2 (ms) |
|---|---|---|---|---|
| `go_forward_high` | high | 50 | U + 76, K - 75 | 150, 100 |
| `go_forward_middle` | middle | 75 | U + 75 | 150, 100 |
| `go_forward_low` | low | 25 | U + 74 | 100, 100 |

### Turning

Only group B turns the body, in row 3. Group A stays at H = 0 and is lifted once, in that same row, so that its feet do not drag. The hip offset q sets how far the robot turns:

| Row | Group A | Group B |
|---|---|---|
| 1 | on the floor, H = 0 | lifted, left legs H = -q, right legs H = +q |
| 2 | on the floor, H = 0 | the same, on the floor |
| 3 | lifted, H = 0 | on the floor, H = 0 |
| 4 | on the floor, H = 0 | on the floor, H = 0 |

All four rows take the same time. `turn_right_high`, `turn_right_middle` and `turn_right_low` are the same as the three files here with the sign of q turned round:

| File | Stance | q | Lifted means | Time of each row (ms) |
|---|---|---|---|---|
| `turn_left_high` | high | 75 | U + 76, K - 75 | 100 |
| `turn_left_middle` | middle | 75 | U + 75 | 150 |
| `turn_left_low` | low | 100 | U + 74 | 100 |

How this is known: worked out from Hiwonder's files; all 12 files were made again from these tables and are equal. The JetHexa code, folder `ActionSets`, holds the same 12 motions of the legs under the same names.

## Gestures

Seven motions show something to a person. Each starts and ends in the stance named, with the usual arm pose. Legs that are not named stay in the stance. Three of the seven are short enough for one line:

| File | Stance | Rows |
|---|---|---|
| `yes` | middle | `turn_left_middle` twice, then `turn_right_middle` twice; 16 rows |
| `twist_l` | low | stance 500 ms; then four rows of 300 ms with left legs H = +100 and right legs H = -100, then the opposite, then both once more; stance 300 ms |
| `kick` | work | stance 500 ms; RF lifted (U + 47) 500 ms; RF at H 221, U 199, K -74 in 100 ms, the kick; stance 500 ms |

### `wave` and `stepping`

These two are described and not written out, because no public file holds the robot's version. Both use the work stance.

- **`wave`** moves only the left front leg and lasts about 4.5 s. The leg goes up in about half a second, until the upper leg stands steep and the foot is well above the body. There the hip swings it to and fro a few times, about 25 degrees to each side. Then the leg stands still at the hip, the upper leg a little lower, and the lower leg stretches out and comes back by about 45 degrees, two times. Each of these movements takes about 0.3 s. At the end the foot goes back to the floor.
- **`stepping`** lifts the feet on the spot in about 1.5 s: first group A, then group B, then group A again, with all six feet on the floor in between. The upper legs rise by about 12 degrees, and each row takes about 0.15 s.

If you would rather convert a file than work out rows, take `wave` or `stepping` of the [JetHexa code](../overview/references.md#maker-jethexa-source), folder `ActionSets`, and add [the arm](stored-motion-files-public-and-described.md#motions-taken-from-openly-licensed-files). They show the same gestures from the stance low, with a few rows and counts of their own. The programs that ask for the two names play either version. The content check of the robot's file will not fit, and need not.

### `clap`

This motion begins and ends in the straight stance, and the rear legs never move. The middle legs step forward so that the front legs are free, then the front legs clap:

| Row | LF and RF: H, U, K | LM and RM: H, U, K | Time (ms) |
|---|---|---|---|
| 1 | 0, 0, 0 | 0, 0, 0 | 500 |
| 2 | 0, 0, 0 | 0, 200, -200 | 500 |
| 3 | 0, 0, 0 | 200, 200, -200 | 500 |
| 4, 5 | 0, 0, 0 | 200, 0, 0 | 500, 200 |
| 6 | 200, 300, -200 | 200, 0, 0 | 700 |
| 7, 9 | 250, 300, -200 | 200, 0, 0 | 400 |
| 8, 10 | 200, 300, -200 | 200, 0, 0 | 400 |
| 11 | 200, 300, -200 | 200, 0, 0 | 200 |
| 12 | 0, 0, 0 | 200, 0, 0 | 500 |
| 13 | 0, 0, 0 | 200, 200, -200 | 800 |
| 14 | 0, 0, 0 | 0, 200, -200 | 500 |
| 15 | 0, 0, 0 | 0, 0, 0 | 500 |

### `attack`

The middle legs step forward to stand on. The front legs then strike together twice, in turns four times, and together once. The leg positions of its 19 rows are those of the file of the same name in the [JetHexa code](../overview/references.md#maker-jethexa-source), folder `ActionSets`, with one change. Servo 3 never goes below 100, and servo 4 never above 900, so raise or lower any value beyond. The arm is [added as for the others](stored-motion-files-public-and-described.md#motions-taken-from-openly-licensed-files). The times are its own: 1000, 300, 400, 500 and 400 ms for rows 1 to 5, 200 ms for rows 6 to 9, 150 ms for rows 10 to 14, and 250, 300, 400, 400 and 300 ms for rows 15 to 19. If you cannot use that file, the [rows with rounded positions](stored-motion-files-public-and-described.md#attack) give nearly the same motion.

How this is known: worked out from Hiwonder's files. Five files were made again from this text, `attack` with the JetHexa file, and are equal; `wave` and `stepping` were only described. The leg positions and times of `twist_l`, `kick` and `clap` also stand in the JetHexa code, and `yes` is made of two of its turns.

## Picking and placing

Eleven motions move only the arm: four pick something up or test the reach for it, and seven put it down. The legs hold the work stance all the time, and servo 23 stays at 500. No public file holds these motions, so here is what they do, for a version of your own. Nobody has tried such a version, so play it first with the robot on a stand and nothing in reach of the arm.

You need seven places of the arm. The names are this page's own. Each place says where the gripper's point is by the lengths of the [arm calculation](manipulator-kinematics-program.md): how far ahead of servo 19, how far above the calculation's origin near the floor, and how far the gripper points down. The numbers are rounded to 10 mm and 5 degrees:

| Place | Ahead, up (mm) | Down (degrees) |
|---|---|---|
| ready | 110, 110 | 80 |
| floor | 160, 0 | 85 |
| far floor | 170, 0 | 85 |
| high | 130, 170 | 50 |
| carry | 180, 180 | 50 |
| reach | 250, 110 | 55 |
| down | 160 to the side, 180 to the front; 10 to 20 up | 80 |

To get the counts, hand place and angle to `/arm_kinematics/set_pose_target` and write its answer for servos 19 to 22 into the row. For `ready` you can take them from the listed pose [`garbage_pick_init`](../api/stored-motions.md#every-motion-of-legs-and-arm). In every row servo 24 opens the gripper at 700. Close it as far as your object needs. The maker's motions close to 520 for the waste cards and less than 50 counts further for a red or blue block.

### Picking

The four picking motions work straight ahead, with servo 19 at 500. A movement takes about 1 s, closing the gripper 0.5 s:

| File | Rows, time | What it does |
|---|---|---|
| `garbage_pick` | 5, 3.7 s | from ready the open gripper goes to the floor, closes there, holds still for a moment, and comes back to ready |
| `garbage_pick_debug` | 2, 2 s | goes from ready to the floor with the gripper half open and stays there, to show where a card must lie |
| `navigation_pick` | 6, 4.3 s | goes to the far floor with the gripper open, closes it, holds still, and lifts slowly to the place high; short rows without a movement let the arm come to rest |
| `navigation_pick_debug` | 4, 2.5 s | goes to the far floor with the gripper open and stays there |

### Placing

The seven placing motions carry the object in one of four directions and let go. All have seven rows. They begin straight ahead with the gripper closed, in the place where the motion or program before them has left the arm.

- **To the side, about 5 s:** the arm turns while it carries, goes down, opens the gripper and waits a moment. Then it rises and turns back to the front with the gripper open.
- **To the front, about 6.5 s:** the arm turns a little while it carries, reaches out, goes down and opens the gripper. Then it draws back over the same places and turns to the front.

This table says which file goes where. Left and right are the robot's, by the arm calculation:

| File | Direction | Begins at |
|---|---|---|
| `place_food_waste` | about 75 degrees to the left | carry |
| `place_residual_waste` | about 75 degrees to the right | carry |
| `place_hazardous_waste` | about 25 degrees to the left | carry |
| `place_recyclable_waste` | about 25 degrees to the right | carry |
| `target_1` | about 75 degrees to the left | high |
| `target_2` | about 25 degrees to the left | high |
| `target_3` | about 25 degrees to the right | high |

Keep the gripper at the same count until the object is down. The maker's `target_3` opens it a little already while it turns, which looks like a slip (inferred).

How this is known: worked out from Hiwonder's files, with rounded numbers. The places in millimeters are worked out, not measured.

## Making a file

With the rows of a motion at hand, from the sections above or of your own, you make the file like this:

1. Write down the rows: time in ms and 24 whole numbers from 0 to 1000. In a motion of your own leave each servo enough time, because the player does not check that it arrived. How fast a servo can turn is on [servos](../hardware/servos.md).
2. Make a new database with the table of [the file format](#file-format), and insert the rows in their order without giving a number.
3. Close it, and give it the ending `.d6a`.
4. Check it with the program [below](#check-your-copy), before any robot plays it, because a broken file blocks the player.
5. Put it into the folder `ActionGroups`. Play it first with the robot on a stand and its feet clear, as [walking](../api/walking.md#controllerrun_actionset-topic) describes (not tried on the robot).

How this is known: worked out from the file format; the making and the check were tried on a computer, not with the robot.

## Check your copy

Two checks tell a rebuild from the original: one for the files and one for the player. Neither needs a robot.

### Check a file

This program prints the number of rows, the sum of the times, and a content check, a number worked out from all values of all rows. It reads the file and changes nothing. It was run on the examined robot's files.

```python
import sqlite3, sys, zlib

db = sqlite3.connect("file:" + sys.argv[1] + "?mode=ro", uri=True)
rows = [r[1:] for r in db.execute("SELECT * FROM ActionGroup")]
text = "".join(",".join(str(v) for v in r) + "\n" for r in rows)
print(len(rows), sum(r[0] for r in rows), "%08x" % zlib.crc32(text.encode()))
```

For `init` it prints `1 1000 33e36155`. The text that is checked is then one line: `1000,660,340,320,680,470,530,660,340,320,680,500,500,660,340,320,680,530,470,500,720,130,150,500,500` and a line feed.

The table holds the three numbers for each of the 60 files. If yours are the same, your rows are the original's, whatever way you made them. A motion that you made from a description gives another check, which is no fault. The table also names the public file with the same motion, if there is one. Its last row, `dance_1`, is no file and has nothing to check.

<details>
<summary>Rows, duration and content check of all 60 stored motions</summary>

<!-- BEGIN GENERATED table file=data/api/stored-motions.yaml columns=name,steps,duration_ms,content_check,public_copy where=moves:legs-and-arm notes=no -->
| Name | Steps | Duration (ms) | Content check | Public copy |
|---|---|---|---|---|
| 0 | 1 | 1000 | 86b9ed1c | JetHexa code, ActionSets/0.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| 01 | 1 | 1000 | fccda26a | JetHexa code, ActionSets/01.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| 500 | 1 | 1000 | 3bee5a26 | none |
| attack | 19 | 5800 | 39ae7a7a | JetHexa code, ActionSets/attack.d6a: the same 19 steps with longer times and servos 3 and 4 going further (Hiwonder's code) |
| back_flutter | 7 | 2350 | 69c8e2f3 | JetHexa code, ActionSets/back_flutter.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| back_high | 4 | 500 | 1b3d2840 | JetHexa code, ActionSets/back_high.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| back_low | 4 | 400 | 29438a16 | JetHexa code, ActionSets/back_low.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| back_middle | 4 | 500 | b7bfbf75 | JetHexa code, ActionSets/back_middle.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| black_flutter | 0 | 0 | 00000000 | JetHexa code, ActionSets/black_flutter.d6a: empty too (Hiwonder's code) |
| body_1 | 1 | 1000 | 8422c0b4 | JetHexa code, ActionSets/body_1.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| clap | 15 | 7000 | 187bb644 | JetHexa code, ActionSets/clap.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| climb_stairs | 31 | 16000 | 40e2c285 | none |
| climb_stairs_1 | 17 | 9500 | ef661caa | none |
| climb_stairs_2 | 32 | 16500 | c8bfece7 | none |
| climb_stairs_4 | 27 | 14000 | b0110e96 | none |
| climb_stairs_5 | 49 | 25000 | d15da629 | none |
| climb_stairs_6 | 14 | 7000 | 26c61ca3 | none |
| forward_flutter | 7 | 2350 | e8057265 | JetHexa code, ActionSets/forward_flutter.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| garbage_pick | 5 | 3700 | 70d2399d | none |
| garbage_pick_debug | 2 | 2000 | ec0aa84e | none |
| garbage_pick_init | 1 | 1000 | 05cb908c | none |
| go_forward_high | 4 | 500 | 8657e493 | JetHexa code, ActionSets/go_forward_high.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| go_forward_low | 4 | 400 | 83ecc297 | JetHexa code, ActionSets/go_forward_low.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| go_forward_middle | 4 | 500 | 1d10f7f4 | JetHexa code, ActionSets/go_forward_middle.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| init | 1 | 1000 | 33e36155 | none |
| init_horizontal | 1 | 1000 | 7c112e0f | none |
| init_pose | 1 | 200 | 3f5a63f9 | none |
| kick | 4 | 1600 | bad7a0ea | JetHexa code, ActionSets/kick.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| kill_pose | 1 | 1000 | 53b904e8 | none |
| left_move | 4 | 800 | 5ff9d82a | JetHexa code, ActionSets/left_move.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| navigation_pick | 6 | 4300 | 9024582b | none |
| navigation_pick_debug | 4 | 2500 | 86ab90e6 | none |
| open_LM | 18 | 9000 | 27fa539f | none |
| place_food_waste | 7 | 5200 | 5b5c8ae3 | none |
| place_hazardous_waste | 7 | 6500 | a3a4cdb3 | none |
| place_recyclable_waste | 7 | 6500 | 90fe42bd | none |
| place_residual_waste | 7 | 5200 | e7d2f269 | none |
| right_move | 4 | 800 | 3327cb81 | JetHexa code, ActionSets/right_move.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| slam | 1 | 1000 | dd213889 | none |
| stand_flip | 1 | 300 | 14ead879 | JetHexa code, ActionSets/stand_flip.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| stand_high | 1 | 500 | 7817d924 | JetHexa code, ActionSets/stand_high.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| stand_low | 1 | 500 | 7299c7ad | JetHexa code, ActionSets/stand_low.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| stand_middle | 1 | 500 | e84ddd9e | JetHexa code, ActionSets/stand_middle.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| stepping | 8 | 1550 | 35007864 | none |
| target_1 | 7 | 5200 | 3ff77e39 | none |
| target_2 | 7 | 6500 | bc30f9d9 | none |
| target_3 | 7 | 6500 | 06a7af16 | none |
| turn_left_high | 4 | 400 | 8d1fd09d | JetHexa code, ActionSets/turn_left_high.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| turn_left_low | 4 | 400 | d00ebd8c | JetHexa code, ActionSets/turn_left_low.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| turn_left_middle | 4 | 600 | b67ca8e9 | JetHexa code, ActionSets/turn_left_middle.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| turn_right_high | 4 | 400 | 24696c75 | JetHexa code, ActionSets/turn_right_high.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| turn_right_low | 4 | 400 | c695ec3c | JetHexa code, ActionSets/turn_right_low.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| turn_right_middle | 4 | 600 | 1f0a1401 | JetHexa code, ActionSets/turn_right_middle.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| twist | 25 | 13200 | ab79f282 | JetHexa code, ActionSets/twist.d6a: a longer motion; its steps 2 to 24 have the same times and leg positions, no arm (Hiwonder's code) |
| twist_f | 10 | 4700 | 7870d5fd | JetHexa code, ActionSets/twist_f.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| twist_l | 6 | 2000 | 5abe4f3c | JetHexa code, ActionSets/twist_l.d6a: the same times and leg positions, no arm (Hiwonder's code) |
| wave | 13 | 4400 | 0a1dbda9 | none |
| wave_and_grip | 41 | 18300 | e9b0e9cb | SpiderPi Pro code, action_groups/wave_and_grip.d6a: the same file (Hiwonder's code) |
| xianwei | 3 | 3000 | eb6b5ba3 | none |
| yes | 16 | 2400 | 72b01bf1 | none |
| dance_1 | does not apply | does not apply | does not apply | does not apply |
<!-- END GENERATED -->

</details>

### Check the player

Give your player a publisher and a status publisher that only write down what they get, so that nothing moves. In the table, false and true are the words on the status topic, and a message is one for the servos:

| Test | Expected |
|---|---|
| play `init` | false; one message: 1.0 s, unit `pulse`, 24 entries, servo 1 at 660; after 1 s true |
| play `init` with `lock_servos` `{'24': 700}` | the same with servo 24 at 700 |
| play `init` with `lock_servos` `{24: 700}` | servo 24 stays at 500, because the key is not text |
| play `black_flutter` | false, true, no message |
| play a name without a file | nothing is published; one printed line |
| play `init` with the folder given once with and once without a slash at its end | plays both times |
| play `wave`, stop after 0.7 s | the messages of rows 1 and 2; no true; the player is free after 1.1 s |
| start `wave`, start `kick` at once afterwards on the same player; stop, wait for the end, and repeat this 300 times | corrected: `kick` is always ignored. Original: nearly always |
| ask for a stop while nothing plays, then play `init` | plays as without the stop |
| play a text file with the ending `.d6a`, then `init` | original: false, an error, and `init` is ignored. Corrected: nothing is published, one printed line, no error; then `init` plays |

The tests show the original. If you send true after a stop, as [advised below](#what-a-rebuild-should-not-copy), the test with the stop gives false, two messages and true.

How this is known: the numbers were worked out from the files of the examined robot. The tests of the player were run with Hiwonder's player on a computer, with stand-ins for the two publishers; none was run on the robot.

## Limits and known problems

The worst fault is that a broken file blocks the player until the programs are started again.

<!-- BEGIN GENERATED problems page=rebuild/stored-motion-files.md -->
### A broken motion file blocks all later stored motions

- **Affects:** `/controller/run_actionset` and every program that plays stored motions
- **What you see:** By the code, after an attempt to play a file with the ending `.d6a` that is no database or lacks the table `ActionGroup`, the same program plays no stored motion any more, and the name `stop` does not help.
- **Why:** The player marks itself as busy before it opens the file, and an error on opening leaves the mark in place. It has also said false on `/action_complete` by then and never says true, and the walking program starts no motion while the last word is false.
- **What to do:** Check a new file with the reader on the page about stored motion files before you play it. To recover, start the robot's programs again.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/servo_controller/action_group_controller.py, function run_action
<!-- END GENERATED -->

## What a rebuild should not copy

You can leave five faults of the original behind:

| Fault of the original | Do this instead |
|---|---|
| true goes out before the note "playing" is cleared | clear the note first, at every end of a motion |
| the note "playing" is set only inside the thread | set it before the thread starts, as described under [the steps](#the-steps-of-run_action) |
| the note "playing" stays after an error | read all rows first, as described under [a file that cannot be read](#a-file-that-cannot-be-read) |
| no true comes after a stop | send true when a stopped motion ends, after the note "playing" is cleared. Then the walking program accepts new motions again also when `init_pose` was left out, and nothing of the maker's depends on the true being absent |
| the jump to `init_pose` in 0.2 s after a stop, which can hurt a hand | take the same positions more slowly; `init` holds them with 1 s |

## What it must copy to stay compatible

Other programs count on the rest, so keep these to the letter:

- the folder, the ending `.d6a`, the name of the table and the order of the columns;
- the names of the [motions that programs ask for](../api/stored-motions.md#every-motion-of-legs-and-arm);
- the class with its four calls, and false and true on `/action_complete`.

How this is known: Hiwonder's code, for this section and the one before.

**Next:** [public copies and stairs](stored-motion-files-public-and-described.md) for the sixteen motions that are not told here, or the [manipulator kinematics program](manipulator-kinematics-program.md), which works out arm positions instead of reading them from a file.

## Open questions

Open is how the stop behaves on a robot; no rebuild depends on it. What is open about single motions is on [public copies and stairs](stored-motion-files-public-and-described.md#open-questions).

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Playing by topic:** on a stand with all feet free and hands clear, because the stop makes all joints jump, play `wave`, send `stop` during a row, and record `/servo_controller` and `/action_complete`, to confirm the steps of `stop`.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>10 places cited</summary>

  - src/driver/controller/controller/move_controller.py, function run_actionset_callback
  - src/driver/controller/config/init_pose.yaml
  - src/simulations/rospider_description/urdf/base.urdf.xacro
  - src/example/example/mediapipe_example/include/pose_control.py the call of run_action
  - src/bringup/launch/bringup.launch.py action_name
  - src/example/example/opencv_example/include/color_recognition_node.py the call of run_action
  - src/slam/launch/rtabmap_slam.launch.py action_name
  - src/driver/controller/controller/move_controller.py function run_actionset_callback
  - src/slam/launch/include/robot.launch.py action_name
  - src/driver/servo_controller/servo_controller/action_group_controller.py, function run_action

  </details>

- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2)): page 43
- [Hiwonder's manual, chapter 7](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/7_ROS+Machine_Learning_Course.html) ([details](../overview/references.md#maker-manual-chapter-7)): page 42
- [Hiwonder's manual, chapter 8](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/8_Robotic_Arm_Vision_Applications.html) ([details](../overview/references.md#maker-manual-chapter-8)): section 8.1.1
- [Hiwonder's phone program (Android)](https://drive.google.com/drive/folders/1SzHDghipgb-eiQit991knCaPnlXYtHrh#WonderNex-V1.1.3.apk) ([details](../overview/references.md#maker-android-app))
  - section "ROSpider.db"
  - section "SpiderShowModeActivity"
- [JetHexa code](https://github.com/Hiwonder/JetHexa) ([details](../overview/references.md#maker-jethexa-source))

  <details>
  <summary>30 places cited</summary>

  - section "ActionSets/0.d6a"
  - section "ActionSets/01.d6a"
  - section "ActionSets/attack.d6a"
  - section "ActionSets/back_flutter.d6a"
  - section "ActionSets/back_high.d6a"
  - section "ActionSets/back_low.d6a"
  - section "ActionSets/back_middle.d6a"
  - section "ActionSets/black_flutter.d6a"
  - section "ActionSets/body_1.d6a"
  - section "ActionSets/clap.d6a"
  - section "ActionSets/forward_flutter.d6a"
  - section "ActionSets/go_forward_high.d6a"
  - section "ActionSets/go_forward_low.d6a"
  - section "ActionSets/go_forward_middle.d6a"
  - section "ActionSets/kick.d6a"
  - section "ActionSets/left_move.d6a"
  - section "ActionSets/right_move.d6a"
  - section "ActionSets/stand_flip.d6a"
  - section "ActionSets/stand_high.d6a"
  - section "ActionSets/stand_low.d6a"
  - section "ActionSets/stand_middle.d6a"
  - section "ActionSets/turn_left_high.d6a"
  - section "ActionSets/turn_left_low.d6a"
  - section "ActionSets/turn_left_middle.d6a"
  - section "ActionSets/turn_right_high.d6a"
  - section "ActionSets/turn_right_low.d6a"
  - section "ActionSets/turn_right_middle.d6a"
  - section "ActionSets/twist.d6a"
  - section "ActionSets/twist_f.d6a"
  - section "ActionSets/twist_l.d6a"

  </details>

- [SpiderPi Pro code](https://github.com/Hiwonder/SpiderPi-Pro) ([details](../overview/references.md#maker-spiderpi-pro-source)): section "action_groups/wave_and_grip.d6a"

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
