<!--
title: "Large-model programs: places and carrying"
description: "How to write the spoken programs that walk to places and carry things -- the plan, the tables of places, the helper navigation_controller, the box from the model, launch files, tests."
part: rebuild
status: draft
order: 93
group: Examples, voice and large models
-->
# Large-model programs: places and carrying

Two spoken programs turn one sentence into a journey with several steps. `vllm_navigation` walks to named places on a stored map, looks at something there and tells you about it.
`vllm_navigation_transport`, the carrying program, fetches an object from one place and puts it down at another. Both leave the movements to helpers: `navigation_controller` sends the
robot to a place, and `automatic_pick` walks the last steps to an object and grips it or puts it down. They stand on the three programs that listen, ask a language model and speak.
Remember one thing: a place that is not reached is never reported, so the plan then waits for good.

This page rests on the examined robot's files, read completely. None of these programs was run, and no model was asked. The numbers under [Check your copy](#check-your-copy) were worked out on a PC.
Read first: [speech and answers](large-model-programs.md), because both programs use [the frame described there](large-model-programs.md#what-the-spoken-examples-have-in-common) and this page tells
only what they add to it. The helper `automatic_pick` has [a page of its own](large-model-programs-the-pick-up-program.md).

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

The drawing shows the carrying program among its neighbors. It talks to the language models and to the two helpers; only the helpers and what stands behind them move the robot. "Down" and "up" at an arrow say which way each thing goes.

```mermaid
flowchart TB
  A["Language models,<br/>asked through /agent_process"]
  P["Carrying program<br/>vllm_navigation_transport"]
  N["navigation_controller"]
  K["automatic_pick"]
  V["Nav2:<br/>finds the way on the map"]
  W["Walking program<br/>/controller"]
  S["Servo program<br/>/controller_manager"]
  A <-->|"plan and box down,<br/>picture and name up"| P
  P <-->|"place down,<br/>reach_goal up"| N
  P <-->|"pick or place, then the box down,<br/>picture and action_finish up"| K
  N -->|"goal"| V
  V -->|"velocity"| W
  K -->|"velocity, stance"| W
  K -->|"arm positions"| S
```

## How it works

You say "put the red cube into the red box". The program `agent_process` hands the sentence to a language model that answers in text, here called the text model. Its answer is a plan of four
calls: move to the red cube, pick it, move to the red box, place it there. The carrying program works through them in order.

For a move it looks the name up in a table of places and calls `navigation_controller`. That program hands the place to Nav2, the public navigation software for ROS, which walks the robot
there on the stored map. On arrival `navigation_controller` publishes true on the topic `reach_goal` (a topic is a named channel for messages between programs).

For a pick the carrying program tells `automatic_pick` to get ready and takes one camera picture from it. It asks a second language model, the picture model, where the object is, and hands the box
from the answer to `automatic_pick`. That program walks the last steps, grips and reports, and the plan goes on with the next call. The next drawing shows this exchange for one pick; time runs downward.

```mermaid
sequenceDiagram
  participant P as carrying program
  participant K as automatic_pick
  participant A as agent_process
  P->>K: pick
  K-->>P: start_pick, at once
  K->>P: image_result (a picture)
  P->>A: set_vllm_content (picture, name)
  A-->>P: the box around the object
  P->>K: set_box (the box)
  K->>K: learn the color, walk, measure, grip
  K->>P: action_finish (true)
```

This has two consequences:

- **The models choose what to do and where to look, and nothing more.** All walking and gripping is ordinary control, so you can test it without a model.
- **Every step waits for a message from a helper.** If the message does not come, the plan stands still, and the robot stays deaf to the wake word.

How this is known: the examined robot's `vllm_navigation_transport.py`, `navigation_controller.py` and `automatic_pick.py`.

## What you need

The programs belong to the ROS package `large_models_examples`, and these parts must be there beside it. The versions stand on the linked pages.

| Part | For |
|---|---|
| the frame and the three programs of [speech and answers](large-model-programs.md) | both spoken programs |
| Nav2 with a stored map, and its Python module `nav2_simple_commander` ([mapping and navigation](mapping-and-navigation-setup.md)) | `navigation_controller` |
| `automatic_pick` with [what it needs itself](large-model-programs-the-pick-up-program.md#what-you-need) | the carrying program |

How this is known: the import lines and calls of the examined robot's programs.

## Walking to a place: `navigation_controller`

This helper stands between a program that knows a place and Nav2, which knows the way. Both spoken programs need it. A caller asks for a walk through the service `set_pose` (a service is a request with a reply) and learns of the arrival from
`reach_goal`. The other rows of the table are its start signal and what it shows in RViz, the viewer of ROS:

<!-- BEGIN GENERATED table file=data/api/large-model-interfaces.yaml columns=name,role,type,meaning where=node:/navigation_controller -->
| Topic or service | Role | Type | What it says or does |
|---|---|---|---|
| /navigation_controller/set_pose | serves | interfaces/srv/SetPose2D | Walk to a place on the map: x and y in m, roll, pitch and yaw in degrees. The reply, success true and the message navigation pick, comes at once, before the robot walks. |
| /navigation_controller/reach_goal | publishes | std_msgs/msg/Bool | true when the place is reached. Nothing is sent when the walk fails or is canceled. |
| /navigation_controller/init_finish | serves | std_srvs/srv/Empty | Empty reply. The service exists only after Nav2 has become active. |
| /nav_goal | publishes and subscribes | geometry_msgs/msg/PoseStamped | The place as a goal in the frame map. The node sends it to itself; a message from another program works too. |
| /path_point | publishes | visualization_msgs/msg/MarkerArray | A flag at the goal, for the viewer RViz. |
| /goal_pose | publishes | geometry_msgs/msg/PoseStamped | Declared and never sent. |
<!-- END GENERATED -->

The row to remember is `reach_goal`: silence can mean that the robot is still walking or that it has given up.

The launch files hand the program the parameters `map_frame` (`map`) and `nav_goal` (`/nav_goal`), but it uses those two values fixed.

### Start of the helper

In the steps, `~/` before a name stands for the program's own name:

1. Create a `BasicNavigator` (the class of `nav2_simple_commander` that talks to Nav2), the topics and `~/set_pose`. The node, as a running ROS program is called, runs in a `MultiThreadedExecutor`, with the subscription to `/nav_goal` in a reentrant group.
2. Call `waitUntilNav2Active()`. It sends the start position 0, 0, 0 on `/initialpose` and waits until Nav2 is ready, [as in the examples that carry objects](example-programs-transport.md#at-the-start).
3. Create `~/init_finish`, so that callers can see that Nav2 is ready.

Because step 2 sends the start position, nobody has to do anything on a screen if the robot stands at the origin of the map. If it stands elsewhere, correct the position afterwards.

### From a call to the walk

`~/set_pose` brings x and y in m and roll, pitch and yaw in degrees. The program answers before the robot walks:

1. Publish on `/path_point` a list with one marker that deletes all (frame `map`).
2. Make a `PoseStamped` in the frame `map` with the time of now, x, y, height 0, and the turning as a quaternion.
3. Publish on `/path_point` a marker at that pose, the same [flag](example-programs-transport.md#the-flag) as in the package `example`: kind mesh, `package://example/resource/flag.dae`, size 0.08, 0.08, 0.2, a random color, not transparent, no end of its life.
4. Publish the pose on `/nav_goal` and answer `success` true, `navigation pick`.

The program itself listens on `/nav_goal`, and the walk begins there:

1. Hand the pose to `goToPose` and wait until `isTaskComplete()`.
2. On every fifth turn of the waiting loop look at the feedback. If `navigation_time` is over 600 s, call `cancelTask()`.
3. At the end publish true on `~/reach_goal` **only** if the result is success. If the walk failed or was canceled, only a line in the log says so.

A second goal can come while the first walk is still going on, for instance after `vllm_navigation` was interrupted. The original does not guard against it. Nav2 takes the new goal in place of the old one, and two waiting loops then share one `BasicNavigator`, which keeps the result of the newest goal only. So `reach_goal` never comes for the first goal and can come twice for the second,
or a loop ends with an error, as [in the examples that carry objects](example-programs-transport.md#two-threads-on-one-navigator) (all inferred). Handle one goal at a time: let the newer goal end the older loop without a report.

Two more faults show only at the end of a walk, and both have a simple cure:

- **A refused goal can look like an arrival.** `goToPose()` returns false when Nav2 refuses the goal, for instance outside the map. The original does not look at it. If an earlier walk succeeded, that old result is still there, and `reach_goal` true comes at once, where the robot stands (inferred, as in [the examples that carry objects](example-programs-transport.md#a-refused-goal-looks-like-an-arrival)). In yours take false for a failed walk.
- **Nobody stops the legs.** The original sends no stop on arrival. Nav2 ends with a velocity of zero, so the legs [probably go on stepping](mapping-and-navigation-setup.md#after-a-goal-the-legs-probably-go-on-stepping) while the robot looks, speaks or asks a model. In yours let this helper send one `kinematics_msgs/msg/Traveling` with `gait` 0 and `time` 1.0 on `/controller/traveling` when a walk has ended in any way, before `reach_goal`. `gait` 0 finishes the step under way, and the next velocity starts the walk again.

A rebuild should also report failure, for instance with false, and the callers should then give up with a sentence. Change both sides together, because the original callers treat false as "not yet".

How this is known: the examined robot's `navigation_controller.py`.

## Places, looking and telling: `vllm_navigation`

With a helper that walks to coordinates, a spoken program only has to turn a sentence into places and questions. "Go to the front desk, see whether the door is closed, come back and tell" becomes a list of these four calls:

| Call | Does |
|---|---|
| `move('kitchen')` | walk to a named place and wait for the arrival |
| `move('origin')` | the same, back to the start of the map |
| `vision('Is the door closed?')` | ask the picture model about what the camera sees now; keep the answer |
| `play_audio()` | speak the kept answer and wait until it has been spoken |

### What the models are told about the errand

The **text model** learns that it is a robot with a camera and a loudspeaker. It is to turn the sentence into JSON with a list `action` of calls as texts, in order, empty if nothing fits, and a witty
`response` of 5 to 20 characters. The calls are the four above. The front desk sentence is its one example. The names of the places are **not** listed for the model, so it can invent some; list them in your prompt.

The **picture model** learns that it is a household robot. It is to look carefully, answer kindly, not ask back, and use 20 to 40 words.

In Chinese both prompts ask for the same, with the same lengths counted in characters. The example of the text model is: go to the zoo, see which animals are there, come back and tell.

### The table of places

The places are a table in the program. Each has x and y in m and roll, pitch and yaw in degrees, in the frame `map`, whose origin is where the robot stood when the map was begun. They fit a room of the maker's, so you
replace them by your own. Roll and pitch are 0 everywhere:

| Place, English | Name in the Chinese table | x | y | yaw |
|---|---|---|---|---|
| `kitchen` | `\u53a8\u623f` | 2.8 | -2.8 | 0 |
| `front desk` | `\u524d\u53f0` | 2.8 | -2.7 | 0 |
| `bedroom` | `\u5367\u5ba4` | 0.0 | 0.0 | 0 |
| `zoo` | `\u52a8\u7269\u56ed` | 1.3 | 0.37 | 0 |
| `space base` | `\u822a\u5929\u57fa\u5730` | 1.58 | -0.74 | -48 |
| `football field` | `\u8db3\u7403\u573a` | 0.32 | -0.65 | -90 |
| `origin` | `\u539f\u70b9` | 0.0 | 0.0 | 0 |
| `home` | `\u5bb6` | 0.1 | 0.4 | 0 |

The Chinese names stand here as Python writes them in escapes, so `"\u5bb6"` in a program is the name itself. The names must agree with those in the prompt: with `ASR_LANGUAGE` set to `Chinese` the model answers `move('...')` with a Chinese name.

### Working through an errand

At the start the program does what the frame says and waits for three more services: `/agent_process/set_vllm_content`, `/navigation_controller/set_pose`, and, after setting the prompt,
`/navigation_controller/init_finish`. The last one means that it waits until Nav2 runs. The original also makes a publisher on `/servo_controller` for stored arm motions and never uses it; leave it out.

With each answer of the text model:

1. Clear the mark "interrupted". Send `response` to be spoken.
2. Take the calls in order. After each, if the wake word was heard meanwhile, stop the plan.
3. `move`: clear the mark "arrived", call `set_pose` with the numbers of the place, wait until `/navigation_controller/reach_goal` gives true, looking every 10 ms. The wake word ends the wait, but not the walk: the goal is not canceled.
4. `vision`: call `/agent_process/set_vllm_content` with the picture model's address, key and name, the picture prompt and the question, without a picture, so that the camera's stored one is used. Keep `message`.
5. `play_audio`: wait until a `play_finish` has come (that of `response`), clear it, send the kept answer to be spoken, forget it, and wait for the next `play_finish`, looking once a second. Do **not** clear this second one: step 6 needs it, and without it the robot never listens again.
6. Close as [the frame](large-model-programs.md#what-the-spoken-examples-have-in-common) does, which switches listening on again.

### Where an errand gets stuck

Four cases go wrong in the original, and a rebuild should treat each:

- **An unknown place.** A name that is not in the table ends the original's thread, and the robot is deaf from then on. Say that the place is unknown.
- **A `play_finish` before the first answer,** for instance because another program let the robot speak. It has the same end. Start with the mark "work finished" off.
- **An answer nobody speaks.** What `vision` fetched is never spoken if no `play_audio` follows it.
- **A plan that is not valid JSON.** A model may put single quotation marks around the keys; read the plan as [the frame advises](large-model-programs.md#reading-the-answer). The original's own example in the prompt holds one call with double quotation marks inside a JSON
  text, which is not valid. Write `move('origin')` there.

Stopping by voice normally fails, too. Listening is off while a plan is worked on, so the wake word can interrupt it only if something else has called `/vocal_detect/enable_wakeup`. A rebuild that shall be stoppable by
voice switches listening on when `response` has been spoken, and cancels the goal.

How this is known: the examined robot's `vllm_navigation.py`. The public copy has other Chinese places.

## Carrying: `vllm_navigation_transport`

Carrying is an errand with two other calls: `pick` and `place` stand where looking and telling stood. The program runs as the node `/vllm_navigation`, the same name as the one above. Never start both.

### What the models are told about the load

The **text model** learns that it is a language expert who takes a command apart into picking and placing. One carrying is: move to the object, pick it, move to the target, place it. If the user names no place, it leaves the
move out. It gets the seven places below and two examples, red cube and blue cube. It answers in JSON only, with a `response` of 10 to 30 characters and no talk of a finished task. The calls are `move('red cube')`, `pick('red cube')`, `place('red box')`.

The **picture model** is to find the one object named in the text, decide whether it can be gripped, and give its corners: in English as shares from 0 to 1, in Chinese as pixels. The answer is
`{"object": "red box", "xyxy": [0.1, 0.3, 0.4, 0.6]}`. Like that of [`vllm_track`](large-model-programs-walking-and-seeing.md#what-the-picture-model-is-told), the original's English prompt first says pixels and then shares. Ask for shares only.

One rule stands in the wrong prompt: only cubes with red, green or blue faces are cubes, and the floor is to be ignored. The text model gets it but sees no picture, so it has no effect there; the picture model does not get it. Put it into the prompt of the picture model.

### Places for objects and boxes

These places are a table in the program as well. The Chinese table does more than translate the names: three of the seven places have other numbers there. x and y are in m, yaw in degrees.

| Place, English | English x | English y | English yaw | Name in the Chinese table | Chinese x, y, yaw |
|---|---|---|---|---|---|
| `green cube` | 0.0 | 0.45 | 90 | `\u7eff\u8272\u65b9\u5757` | 0.0, 0.45, 90 |
| `red box` | 1.2 | 0.55 | 0 | `\u7ea2\u8272\u76d2\u5b50` | 0.9, -0.5, 0 |
| `red cube` | 0.25 | 0.35 | 90 | `\u7ea2\u8272\u65b9\u5757` | 0.25, 0.35, 90 |
| `green box` | 1.2 | -0.9 | -62 | `\u7eff\u8272\u76d2\u5b50` | 0.3, 0.0, 0 |
| `blue cube` | 0.0 | 0.5 | -180 | `\u84dd\u8272\u65b9\u5757` | 0.0, 0.0, 0 |
| `blue box` | -0.2 | -0.75 | -90 | `\u84dd\u8272\u76d2\u5b50` | -0.2, -0.75, -90 |
| `origin` | 0.0 | 0.0 | 0 | `\u539f\u70b9` | the same |

### Working through a carrying plan

At the start the program waits for the services that `vllm_navigation` waits for and also for `/automatic_pick/set_box`, `/automatic_pick/pick` and `/automatic_pick/place`. It keeps the newest two pictures of `/automatic_pick/image_result`, blue, green, red.

With each answer it speaks `response` and then takes the calls in order:

- `move`: as [above](#working-through-an-errand), without a way to interrupt. An unknown place ends the plan.
- `pick(name)`: wait 3.0 s. Call `/automatic_pick/pick`. Take one stored picture. Ask for the box. If there is one, call `/automatic_pick/set_box` with it. Then clear the mark "finished" and wait for true on `/automatic_pick/action_finish`, looking every 10 ms.
- `place(name)`: the same with `/automatic_pick/place`, but of the picture only the upper `int(0.7 * height)` rows go to the model.

What `automatic_pick` does between `set_box` and `action_finish` is on [the pick-up program](large-model-programs-the-pick-up-program.md#how-it-works).

### Asking for the box

The box is all that the picture model contributes to a grip. It comes about in four steps:

1. Call `/agent_process/set_vllm_content` with the picture model's name, key and address, the picture prompt, `query` the bare name, and the picture as `bgr8`.
2. If the answer holds the word `object`, take off a fence of three backquotes and read from the first `{` to the first `}` as JSON.
3. Turn `xyxy` into pixels. In English these are `int(share * width)` and `int(share * height)` of the picture sent. In Chinese `data_process(xyxy, width, height)` does it, which takes the numbers as parts of 999 ([its rule](speech-package.md#reference)). The upper left corner of the cut picture is that of the whole, so the pixels need no correction.
4. If the word is missing, speak the answer and go on without a box. The robot's copy sends a wrong type there and its thread ends, which the public copy corrects.

Without a box `automatic_pick` never begins to walk and never finishes, so the plan hangs. An empty `xyxy` ends the thread of the original with an error. Give the wait a limit, and an empty `xyxy` a sentence.

When you give up, take the order back too, because `automatic_pick` still waits for a box. Call its service `/automatic_pick/set_target_color` with x -1 and y -1, which forgets the color and takes the stance. The original keeps the order itself even then, so [your `automatic_pick` must drop it](large-model-programs-the-pick-up-program.md#taking-an-order-back).

How this is known: the examined robot's `vllm_navigation_transport.py`, compared with Hiwonder's code.

## Launch files

A launch file starts several programs together. Four of them start the programs of this page and their helpers. Each also starts the robot's base programs a second time, so stop the programs of the normal start before.

| Launch file | Arguments with defaults | Starts |
|---|---|---|
| `automatic_pick.launch.py` | `debug` false, `enable_display` true, `master_name`, `robot_name` | `slam/launch/include/robot.launch.py`, `automatic_pick` with the settings file |
| `navigation_transport.launch.py` | `map` `map_01`, `debug` false, `master_name`, `robot_name` | under the name space `robot_name`: `automatic_pick.launch.py` with `enable_display` false, and 15 s later `navigation/launch/include/bringup.launch.py`; beside it `navigation_controller` |
| `vllm_navigation_transport.launch.py` | `mode` 1, `map`, `master_name`, `robot_name` | `navigation_transport.launch.py`, `large_models/start.launch.py`, `vllm_navigation_transport` |
| `vllm_navigation.launch.py` | the same | `navigation/launch/navigation.launch.py` (`sim` false, `use_teb` true), `navigation_controller`, `start.launch.py`, `vllm_navigation` |

`master_name` and `robot_name` come from the environment variables `MASTER` and `HOST`, both `/`. The include of `bringup.launch.py` gets these values:

| Argument | Value |
|---|---|
| `use_sim_time` | false |
| `map` | the path `slam/maps/<map>.yaml` |
| `params_file` | `navigation/config/nav2_params.yaml` |
| `namespace` | the robot's name |
| `use_namespace` | false |
| `autostart` | true |
| `use_teb` | true |

None of the four opens RViz on the robot. `navigation_controller` sends the start position 0, 0, 0 itself; if the robot stands elsewhere, open the viewer yourself and correct it there with "2D Pose Estimate".

`automatic_pick.launch.py` hands down only the two names. So [`robot.launch.py`](mapping-and-navigation-setup.md#the-robots-parts-robotlaunchpy) uses its own default `sim` `true`. That chooses other limits for the gamepad, 0.02 m/s and 0.5 rad/s, but they have no effect, because the gamepad program does not read them. Simulated time most likely does not reach any program
([launch tree](launch-tree.md)). `navigation_transport.launch.py` inherits this. A rebuild hands down `sim` `false`.

How this is known: the examined robot's launch files.

## The basket programs for another robot

A third spoken program lies in the same package. `vllm_transport_dietitianl` (the maker's spelling) is `vllm_navigation_transport` for a household and carries a basket. Its `pick()` and `place()` take no name, and no picture model is asked, because the
program behind it, [`automatic_transport`](large-model-programs-the-pick-up-program.md#the-basket-version-automatic_transport), knows its two targets by stored colors.

<!-- BEGIN GENERATED hazards id=automatic-transport-moves-legs form=short -->
- HAZARD: The robot's copy of the example `automatic_transport` sends arm positions to leg servos as soon as it starts. ([full text](../api/maker-applications.md#examples))
<!-- END GENERATED -->

So start none of its launch files with the examined robot's copy. The public copy of `automatic_transport` is adapted to this robot.

The spoken program works a plan through like the carrying program: `pick()` waits 3 s, calls `/automatic_transport/pick` and waits for `/automatic_transport/action_finish`. It also listens to `/automatic_transport/image_result` and waits for `/agent_process/set_vllm_content`, but uses neither: the pictures are stored and thrown away. Leave both out.

Its text model learns that it is a butler who takes a command apart into picking and placing. Every placing needs a pick before it. `response` is witty and has 10 to 30 characters, and only the JSON is wanted. Three examples show how plans differ with where the robot and the thing are:

| What the user wants | Plan |
|---|---|
| a thing fetched from another room to the room where the user is | move to the thing, pick, move to the user's room, place |
| a thing that the robot already stands at brought back to its room | pick, move to the thing's place, place, so without a move before the pick |
| both, one after the other: one thing brought back, then its neighbor fetched | pick, move to the first thing's place, place, move to the second thing, pick, move to the user's room, place |

The model also gets the seven names of this table. x and y are in m, yaw in degrees:

| Place, English | Name in the Chinese table | x | y | yaw |
|---|---|---|---|---|
| `living room remote control` | `\u5ba2\u5385\u7684\u9065\u63a7\u5668` | 0.9 | 1.0 | 0 |
| `living room medicine box` | `\u5ba2\u5385\u7684\u836f\u7bb1` | 0.9 | 0.5 | 0 |
| `living room` | `\u5ba2\u5385` | 0.85 | 1.0 | 0 |
| `bedroom` | `\u5367\u5ba4` | -0.35 | 0.7 | 90 |
| `bedroom toiletries` | `\u5367\u5ba4\u7684\u6d17\u6d74\u7528\u54c1` | -0.9 | 0.7 | 90 |
| `bathroom` | `\u6d74\u5ba4` | -0.62 | -0.75 | -90 |
| `kitchen breakfast` | `\u53a8\u623f\u7684\u65e9\u9910` | 0.86 | -0.8 | -90 |

The Chinese prompt also names a kitchen (`\u53a8\u623f`) that the table lacks, so a plan can hold a place the program does not know.

The three launch files `automatic_transport`, `transport_dietitianl` and `vllm_transport_dietitianl` mirror those of the carrying program, with `use_teb` false. The second also opens RViz with a view file that is not on the robot.
Unlike [those above](#launch-files), they also read the environment variable `need_compile` and stop without it: `True` takes the other packages from the installed copy, any other word from `src`. The examined robot's `automatic_transport` also reads `MACHINE_TYPE` and stops at its start without it, because its approach depends on the kind of wheels of the other robot. The public copy does not read it.

How this is known: the examined robot's files in `transport_dietitianl` and Hiwonder's public copies of them.

## Check your copy

Test the plans on a PC, with stand-ins in the place of Nav2, `automatic_pick`, `/agent_process` and `/tts_node`, so that nothing moves and no model is asked. The walking rule and the grip have [tests of their own](large-model-programs-the-pick-up-program.md#check-your-copy).

| Test | Expected |
|---|---|
| `set_pose` with x 1.58, y -0.74, yaw -48 | reply at once; on `/nav_goal` z -0.40674 and w 0.91355 of the quaternion, x and y 0 |
| plan `{"action": ["move('zoo')", "vision('Which animals?')", "move('origin')", "play_audio()"], "response": "ok"}` | text `ok`; goal (1.3, 0.37); after true on `reach_goal` one call of `set_vllm_content`; goal (0, 0); after the next true the kept answer is spoken |
| box answer `{"object": "red box", "xyxy": [0.1, 0.3, 0.4, 0.6]}` for `place`, picture 640 x 400 | sent picture 640 x 280; `set_box` with 64, 84, 256, 168 |
| the same with `ASR_LANGUAGE` `Chinese` and `"xyxy": [100, 300, 400, 600]` | `set_box` with 64, 84, 256, 168 |
| a stand-in for Nav2 that succeeds once and refuses the next goal | your copy: true, then false on `reach_goal`. The original: true two times |
| any walk that ends | your copy: one `Traveling` with `gait` 0 before `reach_goal`. The original sends none |
| carrying program, `pick`, and the picture model answers with an empty `xyxy` | your copy: one call of `set_target_color` with -1, -1, a sentence, and the wake word works again |
| carrying program, plan with a move to a name that is not in the table, then `pick` | no goal and no call of `pick`; the wake word works again after `play_finish` |
| basket program, plan `{"action": ["move('bedroom')", "place()"], "response": "ok"}` | goal (-0.35, 0.7), yaw 90; after true on `reach_goal` and 3 s one call of `/automatic_transport/place`; the plan ends with true on `/automatic_transport/action_finish` |

How this is known: worked out from the code, not run.

## What a rebuild should not copy

A copy that passes these tests can still have the faults of the original. The worst is that one missing message leaves the robot waiting and deaf, a [known problem of all spoken programs](large-model-programs.md#a-spoken-program-can-stop-listening-for-good). Leave these out:

- Waits without end for an arrival, a finished grip, or a box that never came.
- A goal that goes on after the plan was stopped.
- A refused goal that is reported as an arrival, and legs that nobody stops [at the end of a walk](#from-a-call-to-the-walk).

## What it must copy to stay compatible

The programs find each other by names, types and the order of events. So keep the replies that come before the work is done, and `reach_goal` and `action_finish` that come after it.

**Next:** [the pick-up program](large-model-programs-the-pick-up-program.md), which walks the last steps and grips; then [function calling](large-model-programs-functions-and-demonstrations.md), another way from a sentence to a plan.

## Open questions

The programs were never run and no model was asked. So nobody knows how often the models return a usable plan or box. What is missing about the grip stands with [the pick-up program](large-model-programs-the-pick-up-program.md#open-questions).

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>8 places cited</summary>

  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/driver/servo_controller/config/servo_controller.yaml, servo IDs of the leg joints

  </details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
