<!--
title: "Large-model programs: walking and seeing"
description: "How to write the five spoken examples that walk, follow and look -- what each tells the model, the form of the answer, every walking value, the box from the model, and tests."
part: rebuild
status: draft
order: 92
group: Examples, voice and large models
-->
# Large-model programs: walking and seeing

Five example programs let you command the robot in free sentences. `llm_control_move` walks in counted steps. `llm_visual_patrol` and `llm_color_track` start the phone app's line
following and object tracking for the color you name. `vllm_with_camera` answers questions about what the camera sees, and `vllm_track` finds an object that you describe and walks after it.
All five stand on three other programs, which listen, ask a language model and speak. Below them, the walking program and the servo program move the robot. Remember one thing: only
counted steps end by themselves. A walk commanded as a velocity goes on after the sentence is done, so whatever began it must also stop it.

This page rests on the examined robot's files, read completely. None of the five was run and no model was asked, so it is open how well the models obey and how the robot then walks.
Read first: [speech and answers](large-model-programs.md), above all [what the examples have in common](large-model-programs.md#what-the-spoken-examples-have-in-common). That section describes
the frame, the part that all spoken examples share: start, waiting for an answer, speaking, listening again. This page describes only what each example adds to it.

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

The drawing shows where each answer of the model goes. Only two examples command the walk themselves; the two color examples leave it to a program of the phone app.

```mermaid
flowchart TB
  A["/agent_process, asks the model"]
  A -->|answer| L["llm_visual_patrol"]
  A -->|answer| C["llm_color_track"]
  A -->|answer| M["llm_control_move"]
  A -->|answer| F["vllm_track"]
  A -->|answer| W["vllm_with_camera"]
  L -->|color| LF["/line_following"]
  C -->|color| OT["/object_tracking"]
  M -->|counted steps| K["walking program<br/>/controller"]
  LF -->|velocity| K
  OT -->|velocity| K
  F -->|velocity| K
  F -->|arm pose, once| S["servo program<br/>/controller_manager"]
  W -->|arm pose, once| S
```

## How it works

Follow one sentence through `llm_control_move`: "take two steps forward, then turn right". The program `/agent_process` sends it to a language model, together with the example's *prompt*, its standing
instructions for the model. The prompt has said that a movement is three numbers, for direction, turning and steps. So the model answers with a short text in JSON, a common
notation for lists and named values: `{"action": [[0.0, 0.0, 2], [0.0, -0.2, 4]], "response": "On my way"}`.

The example first sends "On my way" to be spoken. Then it turns each group of three numbers into one message on the topic (a named message channel) `/controller/traveling`. The walking program (`/controller`)
counts the steps and stops by itself.

The other examples differ in what they ask of the model, and in who walks afterwards:

| Example | The model answers with | What the example does with it | What ends the walk |
|---|---|---|---|
| `llm_control_move` | a list of movements | sends each as a counted walk | the last step |
| `llm_visual_patrol` | the color of a line | starts line following with this color | the wake word |
| `llm_color_track` | the color of an object | starts object tracking with this color | the wake word |
| `vllm_with_camera` | a sentence about the camera picture | has it spoken | it does not walk |
| `vllm_track` | a box around the object in the picture | keeps the box on the object from picture to picture, and sends a velocity for each | nothing: without an object the robot steps on the spot (inferred) |

This has two consequences. The model decides once for each sentence; all following after that is ordinary control on the robot. And the wake word, the spoken call that makes the robot listen, is also the only
spoken stop, but it does something different in each of the four that walk. So each section below says what the wake word does.

How this is known: the five programs of the examined robot and the walking program's code; not tried.

## What you need

You write the five programs and their launch files. They stand on the packages of [speech and answers](large-model-programs.md#what-you-need), where the versions, the voice unit and the accounts are listed. Beside those,
each example uses some of the robot's other programs:

| Example | Needs |
|---|---|
| `llm_control_move` | `controller.controller_client` of the [walking program](walking-program.md), a [class that sends its messages](walking-program-commands.md#the-class-controllerclient) |
| `llm_visual_patrol` | `/line_following` of the package `app` ([line following and object tracking](app-programs-line-and-object.md)) |
| `llm_color_track` | `/object_tracking` of the package `app` (same page) |
| `vllm_with_camera` | the color camera, a screen, and the program `wmctrl`, which keeps the window on top |
| `vllm_track` | the same three; the [picture rate counter](maker-libraries.md#picture-rate-sdkfps) `sdk.fps`; and the object follower `ObjectTracker` with its [two model files](maker-libraries-picture-helpers.md#following-a-marked-object-track_anything) |

How this is known: the imports, topics and services in the examined robot's five programs.

## Launch files

A [launch file](../api/ros2-launch-files.md) starts several programs together. Each example has one of its own name, which starts the example, the three speech programs and those of the robot's base programs that it needs. After a normal start of the robot these base programs already run.
So [stop them first](../software/operations.md#stop-the-robots-programs), or they run twice, and [start them again](../software/operations.md#start-the-robots-programs-again) afterwards.

All five take the argument `mode` (1) and pass it to `start.launch.py` of the package `large_models`, which starts the speech programs. This table tells what else each one includes, and the name under which the example then runs:

| Launch file | Includes, with their arguments | Node name |
|---|---|---|
| `llm_control_move.launch.py` | `controller/controller.launch.py`; `large_models/start.launch.py` (`mode`) | `/llm_control_move` |
| `llm_visual_patrol.launch.py` | `app/line_following_node.launch.py` (`debug` true); `start.launch.py` (`mode`) | `/llm_line_following` |
| `llm_color_track.launch.py` | `app/object_tracking_node.launch.py` (`debug` true); `start.launch.py` (`mode`) | `/llm_color_track` |
| `vllm_with_camera.launch.py` | `controller.launch.py`; `peripherals/depth_camera.launch.py`; `start.launch.py` (`mode`, `camera_topic`) | `/vllm_with_camera` |
| `vllm_track.launch.py` | `slam/launch/include/robot.launch.py` (`sim` false, `master_name` from `MASTER`, `robot_name` from `HOST`); `start.launch.py` (`mode`) | `/vllm_track` |

Three entries need a word more:

- **`debug` true** makes the two app programs bring up the base programs too, and show their picture [in a window](app-programs-lidar-line-tracking.md#debug-mode).
- **`camera_topic`** (`depth_cam/rgb/image_raw`) is a second argument of `vllm_with_camera.launch.py`. It also goes to the example's node as the parameter of that name.
- **`MASTER` and `HOST`** are environment variables. [`robot.launch.py`](mapping-and-navigation-setup.md#the-robots-parts-robotlaunchpy) starts the most of all: with the base programs also the camera, the lidar and the gamepad program.

How this is known: the examined robot's launch files. In the public code `llm_control_move.launch.py` starts the parts one after the other with pauses and can use a model on the robot.

## Walking in counted steps: `llm_control_move`

This is the simplest of the five, because the walking program does the counting. The example only has to get usable numbers from the model and hand them over at the right pace.

### What the walking model is told

The prompt says that the model is a six-legged robot, and gives these rules:

- A movement is a list of three numbers: direction, turning, steps.
- The direction goes from 0 to 3.14. 0 is ahead, and it is counted to the left.
- The turning goes from -0.2 to 0.2. Left is positive.
- The number of steps is 4 for a turn if the user names none.
- Several movements go in order into the list `action`. The list is empty if nothing fits.
- `response` is a witty sentence of 5 to 10 words.
- The answer is only the JSON, without an explanation.

Two examples follow in the prompt: two steps ahead and a turn to the right; then two ahead, two to the left and a turn to the left. The second one has this answer:

```json
{"action": [[0.0, 0.0, 2], [1.57, 0.0, 2], [0.0, 0.2, 4]], "response": "..."}
```

Improve two things in your prompt. The range of the direction ends at 3.14, straight back, so the model has no number for steps to the right; allow 0 to 6.28. And in the original's English prompt
the brackets of both examples do not match; write them correctly.

### From the answer to the steps

With each answer the example does this:

1. Send `response` to be spoken.
2. For each group of three (direction, turning, steps) send one `kinematics_msgs/msg/Traveling` on `/controller/traveling` with the values below, then wait 1 s.
3. After each wait look whether the wake word was heard. If so, send the *stance*, the message that ends a walk and puts the legs in the standard standing pose (`gait` -2, `time` 1, `steps` 0), and drop the rest of the list.

A movement either walks or turns on the spot, never both, because any turning sets the stride to 0. These are the fields of the message:

| Field | If the turning is 0 | If it is not 0 |
|---|---|---|
| `gait` (order of the feet) | 2 | 2 |
| `stride` | 45.0 mm | 0.0 |
| `height` | 30.0, with `relative_height` true: percent of the body height | the same |
| `direction` | from the model, rad | from the model |
| `rotation` | 0.0 | from the model |
| `time` | 1.0 s for each step | 1.0 s |
| `steps` | from the model, a whole number | the same |
| `interrupt` | true | true |

The original passes on whatever number the model sends, and one of them is dangerous:

<!-- BEGIN GENERATED hazards id=zero-steps-means-forever form=short -->
- HAZARD: A walking command with 0 steps also walks without end. ([full text](../api/walking.md#choose-the-values-of-a-counted-walk))
<!-- END GENERATED -->

So refuse numbers of steps below 1 and above a limit of your own ([20 is proposed](large-model-programs.md#when-an-answer-cannot-be-used)), and cut direction and turning to their ranges. Turn the number of steps into a whole number, because a model may send `2.0`, which the field does not take.

### Why a list of movements is cut short

The wait of 1 s is the time of one step, but a movement can have several. A new walk replaces the running one at the end of the step in progress. So in a list with several parts, each part but the last does only about
one step, whatever its number says (inferred).

You can choose. A copy that shall behave like the original waits 1 s. A better one waits `steps` x `time` and looks for the wake word during that wait, and so does what the sentence says.

### The wake word during a counted walk

Here the wake word stops less than one would expect. It counts only while an answer is being worked on, and it then drops the movements not yet sent. A walk that comes last in the list, or alone, goes on to its last step once it has been handed over
and the answer is finished.

The example also differs from the frame in one point: `play_finish`, the message that the sentence has been spoken, directly calls `/vocal_detect/enable_wakeup`, without waiting for the walk. It takes no pose at the start and does not move the arm.

How this is known: the examined robot's `llm_control_move.py`; the meaning of the fields from [walking](../api/walking.md#controllertraveling-topic); the replaced walk from the walking program's code. The public copy also takes the stance and a pose of the arm at the start (servos 19 to 24
at 500, 720, 130, 150, 500, 500, in 1 s).

## Following a line or a color: `llm_visual_patrol`, `llm_color_track`

These two do not walk themselves. They pass a color to one of the [two app programs](app-programs-line-and-object.md), the programs behind the phone app's modes, and that program looks and walks. So the examples are one program
with different names:

| | `llm_visual_patrol` | `llm_color_track` |
|---|---|---|
| Function in the answer | `line_following('red')` | `color_track('red')` |
| Colors named to the model | red, green, blue, black | none listed; its example is green |
| Services used | `/line_following/enter`, `/line_following/set_color`, `/line_following/set_running`, `/line_following/init_finish` | the same four of `/object_tracking` |
| Role given to the model | a smart robot | a companion robot |

A service is a call that gets a reply. For both programs the types are `std_srvs/srv/Trigger` for `enter` and `init_finish`, `interfaces/srv/SetString` for `set_color`, and `std_srvs/srv/SetBool` for `set_running`.

### What the color model is told

The prompt asks the model to turn what the user says into JSON with two entries. `action` is a list of function calls as texts, in order, or an empty list if none fits. `response` is a witty sentence of 10 to 30
characters. There is one function, no explanation is wanted, and one example is given. The answer looks like
`{"action": ["line_following('red')"], "response": "..."}`.

The Chinese prompts ask for the same; the example of line following is then the black line.

### From the answer to the color

At the start, after setting the prompt, the example waits for `init_finish` of the app program and calls its `enter`. Then it plays the start sound. `enter` puts the arm in the pose that looks at the floor ahead.

With each answer it does this:

1. Look in every text of `action` for the function with a name in single quotation marks. Pass over a text without a match.
2. For each match (pattern: the name of the function, `('`, one or more characters other than `'`, `')`): call `set_color` with the name between the marks, then `set_running` with true.
3. Send `response` to be spoken.

An unknown color is not refused here. Line following knows `red`, `green`, `blue` and `black`; any other name, except `white`, makes it take the stance again and again. So compare the name with your list before you call `set_color`.

### The wake word as the stop

The wake word works during the walk, because the example calls `enable_wakeup` as soon as the reply has been spoken. It makes the example call `enter` again, and `enter` ends the walk. So "say the wake word" is the spoken stop.

The example keeps one mark, "a wake word ends the following":

1. It is off at the start.
2. It goes on each time the example has called `enable_wakeup` after an answer. A new answer does not touch it.
3. A wake word calls `enter` if the mark is on, or if an answer is being worked on, and then switches the mark off.

So of several wake words after one answer only the first calls `enter`.

The two app programs end the walk in different ways, and a copy of them must keep this:

- **Line following** drops the color and then sends the stance with every picture, because it was last used [with a named color](app-programs-line-and-object.md#colors-picked-or-named).
- **Object tracking** drops the color, sends no velocity any more, and sends its walking settings on `/step_controller/cmd_param`. The walking program answers such a message by dropping the walk under way and taking the pose named in it, `DEFAULT_POSE`, in 2 s.

How this is known: the examined robot's `llm_visual_patrol.py`, `llm_color_track.py`, and `line_following.py` and `object_tracking.py` of `app`; the effect of `/step_controller/cmd_param` from the walking program's `step_controller.py`. Not tried.

## Talking about the picture: `vllm_with_camera`

From here on the model also sees. This example sets the kind of model `vllm`, a language model that takes pictures, so `/agent_process` adds a camera picture to each sentence. The prompt is empty (one line break): the model gets your question and the picture, nothing else.
The whole answer is spoken. The example itself uses the camera only to show you the picture:

1. At the start, after setting the prompt, move the arm in 1.0 s to: servo 19 at 500, 20 at 720, 21 at 130, 22 at 150, 23 at 500, 24 at 700. Send this on `/servo_controller`, in [counts](../hardware/servos.md), the servo's unit of position (0 to 1000 over 240 degrees).
2. The working thread takes one picture at a time from the camera topic, with a queue of two, turned into red, green, blue.
3. If an answer has come, send it to be spoken. Then do the usual end of the frame: once it has been spoken, switch listening on.
4. Show the picture, stretched to 960 x 540, in a window named `image`. At the first picture move the window to (960, 0) and call `wmctrl -r image -b add,above`, so that it stays on top.
5. Any key in the window ends the loop. The node stays but answers no more.

Neither this example nor `vllm_track` waits for the servo program before it moves the arm. If the robot's programs are just starting, the pose can be lost, and the camera then looks elsewhere. In yours wait for the service `/controller_manager/init_finish` first.

It does not listen to `/vocal_detect/wakeup`, because nothing it does needs to be stopped.

Change two things in yours. Without camera pictures the original speaks nothing, since the loop waits for a picture before it looks for an answer; keep the two apart. And its window distorts the picture, which has 640 x 400 points; use 960 x 600.

How this is known: the examined robot's `vllm_with_camera.py`.

## Walking after a described object: `vllm_track`

The last example joins seeing and walking. The model finds the object once and gives a box around it. After that a *tracker*, a small neural network on the robot's main processor, finds the box again in each new picture, and no more pictures are sent out.
Two [controllers](maker-libraries.md#controller-sdkpid) turn the place of the box into a speed ahead and a turning rate.

### What the picture model is told

In English, the prompt says that the model's job is to find an object in a picture and to follow it. It gives these rules:

- `object` is the name of the object, taken from the sentence, in English. Nothing is reported that was not named.
- `xyxy` holds the upper left and the lower right corner, as shares of the picture from 0 to 1. It is an empty list if the object is not there.
- `response` tells in 5 to 30 characters what was found.

One example follows, a person. The answer looks like this:

```json
{"object": "person", "xyxy": [0.1, 0.3, 0.4, 0.6], "response": "..."}
```

The original's English prompt contradicts itself. In one place it asks for the corners as positions in pixels, and then twice for shares from 0 to 1. Only the shares fit the arithmetic below, so leave the word pixel out of yours. It also calls the model a smart car, and wants the answer to take the places of things to one another into account.

The Chinese prompt asks for corners in **pixels** instead, so the two languages need different arithmetic below. It calls the model a six-legged robot and gives no example.

### Start of the follower

The node reads six parameters, all floats. They are the gains of the two controllers, which say how strongly each reacts: P to the error, I to its sum over time, D to its change.

| Controller | P | I | D |
|---|---|---|---|
| speed ahead | `kp1` 0.1 | `ki1` 0.0 | `kd1` 0.0 |
| turning | `kp2` 0.002 | `ki2` 0.0 | `kd2` 0.0 |

They go to the tracker with `update_pid([kp1, ki1, kd1], [kp2, ki2, kd2])`. A change of any of them while the program runs is taken over at once. Then:

1. Begin as the frame does, with the kind `vllm`.
2. Move the arm in 1.5 s to: 24 at 700, 23 at 500, 22 at 100, 21 at 100, 20 at 750, 19 at 500.
3. Send one velocity of zero on `/controller/cmd_vel`. Wait 1.8 s. Go on with the frame.

Do not copy the zero velocity of step 3. It makes a standing robot step on the spot (inferred). Leave it out, or send the stance.

### With each picture

The pictures come on `/depth_cam/rgb/image_raw`. The robot's camera sends `bgr8`, blue first, which is what the tracker and the window expect. So the bytes are taken as they are, height x width x 3; only if `DEPTH_CAMERA_TYPE` is `usb_cam` are red and blue exchanged.
One picture is stored, the newest. The thread does this for each:

1. Scale the picture to W x H = 960 x 600.
2. If an answer has come, [read it](#reading-the-answer).
3. If there is none, wait 20 ms.
4. Do the end of the frame: if the work is finished and the sentence spoken, switch listening on.
5. If there is a new box, hand it to the tracker with this picture: `set_track_target(box, picture)`. From now on the example follows.
6. If it follows, call `track(picture)`. It gives a speed ahead, a turning rate and the picture with the box drawn. Send the two numbers as `linear.x` and `angular.z` of a `geometry_msgs/msg/Twist` on [`/controller/cmd_vel`](../api/walking.md#controllercmd_vel-topic).
7. Write the picture rate into the picture and show it in the window `image`, at (960, 0), on top, as in `vllm_with_camera`. The key q or Esc sends one zero velocity and ends the thread.

How `track` turns a box into the two numbers is on [picture helpers](maker-libraries-picture-helpers.md#one-step).

### Reading the answer

This is step 2 of the list above. The corners from the model become a box (x, y, width, height) in the scaled picture of 960 x 600:

1. If the text begins and ends with three backquotes, take those off, and the word `json` with its line break.
2. Read the rest as JSON. Send `response` to be spoken.
3. If `xyxy` is not empty, turn the corners into pixels of the camera's picture, 640 x 400:
   - In English each corner (sx, sy) becomes `x = int(sx * 640)`, `y = int(sy * 400)`.
   - In Chinese the numbers go through `data_process(xyxy, 640, 400)` of the client object in `speech`, which gives `x = int(sx * 640 / 999)` and `y = int(sy * 400 / 999)`
     ([how this is known](software-without-source.md#the-speech-package)).
4. Turn the two corners (x1, y1) and (x2, y2) into the box:

   ```
   X = int(x1 / 640 * 960)         Y = int(y1 / 400 * 600)
   width = int((x2 - x1) / 640 * 960)    height = int((y2 - y1) / 400 * 600)
   ```

An answer can fail in four ways:

| What came | What happens |
|---|---|
| an empty list in `xyxy` | the model did not find the object. The robot says so and goes on following the last object, if there was one |
| a text that is no JSON | drop the box and speak the text as it is |
| JSON, but the numbers in `xyxy` cannot be used | `response` has been sent already; drop the box and say no more. The original ends its thread there with an error |
| a missing key | the original ends its thread; a rebuild should not |

### Stopping

This is the weak point of the example. The wake word, once listening is on again, makes the tracker forget the object. From then on, and also when the tracker loses the object, `track` gives 0 and 0, and the example goes on sending that velocity with every picture.
**A velocity of zero does not make this robot stand:** it steps on the spot (inferred). Nothing in the program ends that, and closing it does not either.

A rebuild sends the stance (`gait` -2, `time` 1) once when the object is lost, on the wake word and at the end. After that it sends no more velocities until there is a new box.

One thing is in the way: `track` also gives 0 and 0 when the object stands exactly right, so its answer alone does not say whether the object is lost. Let your `ObjectTracker` keep a mark of its own for the last picture, true if there was a box. No program of the maker reads the attributes of the class, so an additional one harms nothing. An object can be hidden for a moment, so take it for lost only after 10 pictures in a row without a box (a proposal), and send no velocity for those pictures.

How this is known: the examined robot's `vllm_track.py`; the stepping on the spot from the walking program's code, not tried. The public copy follows with a tracker for the graphics processor, uses the depth picture for the distance, and marks with the mouse as well.

## Check your copy

You can test all but the seeing without a model, a voice unit or a walking robot. Put a stand-in, a small program of your own, in the place of `/agent_process`. Let it publish the answers below on `/agent_process/result`, and record what your example sends.
Do not run these on a standing robot, because they send real walking commands; the walking program is not needed for them.

| Program | Answer sent | Expected |
|---|---|---|
| `llm_control_move` | `{"action": [[0.0, 0.0, 2], [0.0, -0.2, 4]], "response": "ok"}` | text `ok`; then `gait` 2, `stride` 45, `height` 30, `direction` 0, `rotation` 0, `time` 1, `steps` 2, `relative_height` true; then the same with `stride` 0, `rotation` -0.2, `steps` 4: 1 s later in the original and a copy like it, 2 s later (2 steps of 1 s) with the longer wait |
| the same, with true on `/vocal_detect/wakeup` within the first second | the same | after the first walk `gait` -2, `time` 1, `steps` 0; no second walk |
| the same | `It is noon.` | only the text `It is noon.` |
| `llm_visual_patrol` | `{"action": ["line_following('red')"], "response": "ok"}` | `set_color` `red`, `set_running` true, text `ok`, in this order |
| the same, after `play_finish`, with true on `/vocal_detect/wakeup` two times | -- | `/line_following/enter` once, at the first |
| the same, before any answer, with true on `/vocal_detect/wakeup` | -- | no call of `enter` |
| `llm_color_track`, following a color, after `play_finish`, with true on `/vocal_detect/wakeup` | `{"action": ["color_track('green')"], "response": "ok"}` | `/object_tracking/enter` once. With the app program running: one `CmdParam` with `DEFAULT_POSE`, and no velocity after it |
| `llm_color_track` | `{"action": ["color_track("green")"], "response": "ok"}` | not readable; the original says nothing more, a rebuild an excuse |
| `vllm_track` | `{"object": "cup", "xyxy": [0.1, 0.3, 0.4, 0.6], "response": "ok"}` | text `ok`; the tracker starts with (96, 180, 288, 180) |
| the same, with a line of three backquotes and `json` before the answer and three backquotes after it | as above | the same |
| the same, with `ASR_LANGUAGE` `Chinese` | `{"object": "cup", "xyxy": [100, 300, 400, 600], "response": "ok"}` | the tracker starts with (96, 180, 288, 180) |
| the same | `{"object": "cup", "xyxy": [], "response": "none"}` | text `none`, no velocity |
| `vllm_track` while it follows, with a stand-in tracker that finds no box in 20 pictures | -- | your copy: `gait` -2 once, and no velocity after it. The original sends 0 and 0 with every picture |
| the same, but the box stands in the middle, at (480, 300) | -- | velocities of 0 and 0, and no stance |

The last question is whether `vllm_track` steers the right way. Let a stand-in tracker give a box around the point named, in the picture of 960 x 600. An object high in the picture is too far away, so the robot goes ahead; one to the left makes it turn left:

| Middle of the box | `linear.x`, m/s | `angular.z`, rad/s |
|---|---|---|
| (480, 300) | 0 | 0 |
| (470, 290) | 0 | 0 |
| (480, 200) | 0.03 | 0 |
| (480, 400) | -0.03 | 0 |
| (200, 300) | 0 | 0.118 |
| (960, 300) | 0 | -0.186 |

How this is known: worked out from the rules on 2026-12-29 with a small program written for this page.

## What a rebuild should not copy

Two faults show in how the robot walks. The second is the worse one, because the robot does not come to rest:

<!-- BEGIN GENERATED problems page=rebuild/large-model-programs-walking-and-seeing.md -->
### A spoken walk with several parts is cut short

- **Affects:** `llm_control_move`
- **What you see:** Of a sentence such as "two steps ahead, then turn right" each part but the last does about one step.
- **Why:** The program waits 1 s after each part, whatever its number of steps, and a new walk replaces the running one at the end of the step in progress.
- **What to do:** Name one movement in each sentence, or change the wait to the number of steps times the time of a step.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples/llm_control_move.py, function process; [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/step_controller.py, function loop

### vllm_track goes on stepping when it has lost its object

- **Affects:** `vllm_track`
- **What you see:** After the wake word, or when the object is lost, the robot should step on the spot instead of standing. It should do so from the start on, too.
- **Why:** The program sends a velocity of zero to stop, which on this robot is a walk without progress.
- **What to do:** Send a `Traveling` message with `gait` -2 on `/controller/traveling` after the program has ended.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples/vllm_track.py, functions init_process and process; [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/step_controller.py, function cmd_vel
<!-- END GENERATED -->

Beside that, do not copy:

- Numbers from a model that reach the walking program without a check.
- An answer that cannot be read and leaves the robot deaf; see [speech and answers](large-model-programs.md#what-a-rebuild-should-not-copy).

## What it must copy to stay compatible

These names and this order can be seen from outside the programs, so keep them:

- The node names, among them `/llm_line_following` for the program `llm_visual_patrol`.
- The service `~/init_finish` of each (`~` stands for the node's own name).
- The order `set_color`, then `set_running`, and `enter` before both.

**Next:** [places and carrying](large-model-programs-places-and-carrying.md), where the answer becomes a plan with several steps.

## Open questions

No example was run. The first gap matters most: if the model answers with pixels instead of shares, `vllm_track` puts its box in the wrong place.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Walking after a described object:** with an account of your own, call `/agent_process/set_vllm_content` with a camera picture and the English prompt described here, and enter whether the model answers with shares from 0 to 1 or with pixels.
- TODO(robot-on): **Walking after a described object:** in the container, enter what `speech.OpenAIAPI(...).data_process([100, 100, 500, 500], 640, 400)` of the examined robot returns; the public builds give `[64, 40, 320, 200]`.
- TODO(robot-on): **Walking in counted steps:** with the robot supported, send two walks of 3 steps with 1 s between them and count the steps of each.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>9 places cited</summary>

  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/driver/controller/controller/step_controller.py, function set_step_mode_base
  - src/driver/controller/controller/step_controller.py, function loop

  </details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
