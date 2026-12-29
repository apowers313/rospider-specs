<!--
title: "Large-model programs: function calling"
description: "How to let a language model call the robot's functions one by one -- the exchange, the eleven functions with their arguments, places, gripping, launch files, faults, and tests."
part: rebuild
status: draft
order: 95
group: Examples, voice and large models
-->
# Large-model programs: function calling

The program `llm_control` lets a language model steer the robot step by step. It offers the model eleven functions, such as walking to a place, looking or
gripping, and carries out one at a time. The model learns the result of each call before it chooses the next. So a task such as "look for the ball, and if it is
not there, look at home" needs no plan made in advance; the other spoken examples fix the plan first. `llm_control` stands between the programs that listen, ask
and speak and those that walk, navigate and move the arm. Remember one thing: on the examined robot it cannot start, because parts of it are missing. A rebuild must complete it.

This page rests on the examined robot's files and, for the half of the exchange that the robot lacks, on [Hiwonder's code](../overview/references.md#maker-code). Nothing was run and no
model was asked, so all behavior here is what the code was written to do. The [small demonstrations](large-model-demonstrations.md) in the folder `large_models` have a page of their own.
Read first: [speech and answers](large-model-programs.md) for the programs that listen, ask and speak.

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=zero-steps-means-forever form=short -->
- HAZARD: A walking command with 0 steps also walks without end. ([full text](../api/walking.md#choose-the-values-of-a-counted-walk))
<!-- END GENERATED -->

The drawing shows one task. Look at the box in the middle: it is the round that repeats, one function each time.

```mermaid
sequenceDiagram
  participant M as language<br/>model
  participant A as agent_process
  participant C as llm_control
  participant S as vocal_detect,<br/>tts_node
  participant R as programs that<br/>move the robot
  C->>A: at the start: set_model,<br/>set_prompt, set_tool
  S->>A: asr_result (your sentence)
  A->>M: instructions, sentence,<br/>list of functions
  loop until no call comes
    M->>A: words to say,<br/>one function call
    A->>C: tools (number,<br/>name, arguments)
    A->>C: result (the words)
    C->>S: tts_text (the words)
    C->>R: walk or grip
    C->>A: tools_result (number,<br/>name, outcome)
    A->>M: the outcome
  end
  M->>A: closing words
  A->>C: result (the words)
  C->>S: tts_text (the words)
```

## How it works

Each program here is a node, that is, a running ROS program. Nodes send messages on named topics and call each other's services, which answer. Follow one sentence through them.

When `llm_control` starts, it hands three things to `agent_process`, the program that talks to the language model: which model to ask, the standing instructions, and the list of
functions. Each function is described by its name, its purpose and its arguments. Then you say "look for the ball". `vocal_detect` turns the sound into text, and
`agent_process` sends the text, the instructions and the list to the model.

The model may answer with words, with a function call, or with both. The words go to `tts_node`, which speaks them. The call goes out on the topic `/agent_process/tools`, for instance
`move_to_location` with the football field as its destination. `llm_control` carries it out, which can take minutes for a walk. Then it sends one sentence about the outcome back on
`/agent_process/tools_result`. `agent_process` passes it to the model as the result of that call, and the round begins anew. The task ends when the model answers without a call.

This has two consequences. The model knows of the robot only what these texts tell it, so a result must also say when something failed. And `agent_process` waits for each result without
a limit, so a function that sends none ends the talk for good.

How this is known: the examined robot's `llm_control.py`, and for `agent_process` Hiwonder's code.

## What you need

`llm_control` moves nothing by itself. It calls the programs below, so these must run or be there first:

| Part | Needed for | Where it is described |
|---|---|---|
| `vocal_detect`, `agent_process`, `tts_node`, with your own accounts | every spoken task | [speech and answers](large-model-programs.md#what-you-need) |
| the types `Tools` and `SetTools`, and the exchange that uses them | every function call | `Tools.msg` and `SetTools.srv` in `upstream/large_models_msgs`; [below](#what-agent_process-must-add) |
| Nav2 (the navigation software) with a stored map, and `navigation_controller` | walking to a place, knowing where the robot is | [places and carrying](large-model-programs-places-and-carrying.md#walking-to-a-place-navigation_controller) |
| `/line_following` of the package `app` | following a line | [line following](app-programs-line-and-object.md#line-following) |
| the walking program (`/controller`) and the servo program (`/controller_manager`) | walking, stances, arm poses | [walking program](walking-program.md), [servo program](servo-program.md) |
| `/arm_kinematics`, which turns a position into servo positions | gripping; `llm_control` does not start without it | [arm calculation](manipulator-kinematics-program.md) |
| the depth camera, color and depth | all questions about pictures, gripping | [depth camera](../hardware/depth-camera.md) |
| `ObjectTracker`, which keeps a box on an object from picture to picture (called the follower below) | gripping | [picture helpers](maker-libraries-picture-helpers.md#following-a-marked-object-track_anything) |

**What the robot's copy lacks.** Four things are missing on the examined robot: the types `Tools` and `SetTools`, the topics and the service that carry them, and the Python module `pycuda`.
For the types and the exchange, take the two files named above and add what the next section describes. `pycuda` serves a follower for the graphics processor. You can do without it, because the follower of
[`vllm_track`](large-model-programs-walking-and-seeing.md#walking-after-a-described-object-vllm_track) runs on the main processor.

How this is known: the imports of the examined robot's `llm_control.py`, compared with what the container holds; see
[programs that cannot start](../software/ros2-workspace.md#some-supplied-programs-cannot-start-in-the-container). That it stops at its start is inferred.

## What `agent_process` must add

The robot's `agent_process` knows two kinds of model, `llm` for text and `vllm` for pictures. Function calling needs a third kind, `llm_tools`, and three interfaces. A name that begins with `~`
stands under the name of its node, so `~/result` here is `/agent_process/result`.

| Name | Kind and type | Meaning |
|---|---|---|
| `/agent_process/set_tool` | service, `SetTools` | the functions, one JSON text each |
| `/agent_process/tools` | topic, sent, `Tools` | the model's call: its number, the function's name, the arguments as a JSON text |
| `/agent_process/tools_result` | topic, received, `Tools` | the outcome: the same number and name, and a text |

All three have a history of one, so only the newest message is kept. The type `large_models_msgs/msg/Tools` has the texts `id`, `name` and `data`. The type `large_models_msgs/srv/SetTools`
has a list of texts `tools` and is answered by `success` and `message`.

Each text of `set_tool` describes one function in the form that OpenAI defined: `type` is `function`, and `function` holds `name`, `description` and `parameters`, the last as a JSON schema. For one function it looks like this:

```json
{"type": "function",
 "function": {"name": "describe_current_view",
              "description": "...",
              "parameters": {"type": "object",
                             "properties": {"question": {"type": "string", "description": "..."}},
                             "required": ["question"]}}}
```

### The round in `agent_process`

With the kind `llm_tools`, a sentence that arrives is only stored. A thread of its own does the asking and looks every 20 ms:

1. A sentence is stored and no result is awaited: ask the model with the sentence, the prompt (the standing instructions) and the functions. If a call comes back, publish it on `~/tools` and note that a result is awaited. If words come back, publish them on `~/result`.
2. A result is awaited and has come: hand it to the model under its number. If another call comes back, publish it and go on waiting. If not, forget the course of the talk and await nothing. If words come back, publish them.

In both steps the call is published before the words. Only one call is handled at a time. If the model asks for several at once, [the first counts](speech-package.md#a-talk-with-functions). A sentence that arrives during a round waits, and only the newest one is kept. One case is lost in the maker's code: a sentence that comes while the model is still thinking about the first question of a round. Take the sentence out of the store before you ask, and it waits like the others.

`set_model` during a round makes a new client, which knows nothing of the talk, but the maker's code still waits for the result and hands it to that client. The service should refuse it, and the error ends the thread (inferred). In yours let `set_model` end the round.

### When the model fails during a round

In the maker's code an error of the service ends only the thread that asks. The node goes on, and its other services still answer, but no later sentence gets an answer and nothing is published. The robot stays deaf until the program is started again (inferred).

With the later public build of `speech` even [an answer of words alone](speech-package.md#a-talk-with-functions) is such an error, so there the first closing words would end the thread.

In yours log the error, call `reset_tools()`, await nothing any more, and publish an empty text on `~/result`. Do the same when a round ends and its last answer had no words at all. The maker's code publishes nothing then, so `llm_control` cannot know that the task is over. An empty text tells it.

### The calls into `speech`

The package [`speech`](speech-package.md) does the asking. `agent_process` uses three calls of it: `llm_tools(text, prompt, model, tools, enable_search=, enable_think=)`,
`llm_tools_result(id, text)` and `reset_tools()`.

- `tools` is a list of dictionaries, not of texts: `agent_process` reads each JSON text of `set_tool` once and stores the result.
- `enable_search` and `enable_think` are `None` unless `ASR_LANGUAGE` is `Chinese`, so the request does not name them. In Chinese both are `False`, and the request carries them as false. The longer `SetModel` (next section) has two fields for them, which `llm_control` does not set. With the robot's shorter form pass `False` yourself.
- The first two calls return a pair: the words, and either nothing or the list of number, name and arguments, the last as a dictionary.
- The arguments go into `data` as JSON with an indent of 2, with Chinese letters as they are.

Whether the robot's build of `speech` has the three calls is not known. One of the two [public builds](software-without-source.md#the-speech-package) has them. With the public package `openai` the same is done with its field `tools`.

### Keep the robot's `SetModel`

`set_model` tells `agent_process` which model to use, and its type exists in two forms. The robot's `SetModel` has [ten request fields](interface-definitions.md#where-the-robot-differs-from-the-public-files). The copy in `upstream/` has two more, `enable_search` and `enable_think`.
Keep the robot's form, because two programs whose `SetModel` differs cannot call each other. You lose nothing, since `llm_control` sets neither of the two.

Take the public form with twelve fields only if you build every program of the four large-model pages yourself. An `agent_process` built that way hands the two fields on in Chinese and leaves them out of the request otherwise.

How this is known: Hiwonder's code, `agent_process.py`; the message types from the copies in `upstream/large_models_msgs`.

## Start of `llm_control`

With that exchange in place, `llm_control` can do its part. Its node is named `/llm_control_move`, like the [walking example](large-model-programs-walking-and-seeing.md#walking-in-counted-steps-llm_control_move). The environment variable
`ASR_LANGUAGE` must be exactly `Chinese` or `English` here. With any other word no model is chosen, and the program cannot work.

It reads these parameters once:

| Parameter | Default in the program | Meaning |
|---|---|---|
| `use_depth_cam` | true | must be true, because the picture topics are only set then |
| `transport_debug` | `none` | no effect: only the service `~/transport_mode` starts a trial |
| `kp1`, `ki1`, `kd1` | 0.01, 0, 0 | the follower's first controller |
| `kp2`, `ki2`, `kd2` | 0.002, 0, 0 | the follower's second controller |

### What it does at the start

1. Read two pixels from `config/automatic_pick_roi.yaml`; without the file (292, 370) and (305, 325). For `automatic_pick` they say [where an object must stand](large-model-programs-the-pick-up-program.md#settings-and-start). Here they have no effect: the program does not walk to a pixel, and never writes the file. You can leave them out. It also reads the color file `lab_config.yaml` and stops without it, but no function looks for a color.
2. Create the topics and services. Three things come from the camera: `/depth_cam/rgb/image_raw`, `/depth_cam/depth/image_raw` and the lens values of the **depth** picture, `/depth_cam/depth/camera_info`. They belong together if their times differ by at most 0.02 s (queue 3).
   The newest two sets are kept, and whoever needs a picture takes the older one out.
3. Listen to `/amcl_pose`, where Nav2 says where the robot is: reliable, transient local, with a history of 10. Nav2 sends it rarely and keeps the last one for late listeners.
4. Wait without limit for `/arm_kinematics/get_current_pose`, `/arm_kinematics/set_pose_target` and `/controller/set_pose_1` (through the walking client). Then wait 5 s each for `set_model`, `set_prompt` and `set_tool` of `agent_process` and for `enter`, `set_color` and `set_running` of `/line_following`. Only a warning follows if one of these six is missing, but without one of the first three the next step never ends.
   It does not wait for `/line_following/exit`, `/vocal_detect/enable_wakeup` and `/navigation_controller/set_pose`.
5. Set the kind `llm_tools` with a model: in English `qwen/qwen3-max` at OpenRouter, in Chinese `qwen3-max` at Alibaba Cloud. Set the prompt, then the functions.
6. Move the arm to 500, 700, 155, 70, 500, 700 (servos 19 to 24) in 1.5 s, and wait 1.5 s. The original does not wait for the servo program (`/controller_manager/init_finish`) before, so on a robot that is just starting the pose can be lost. In yours wait for that service.
7. Start three threads: for the functions, for the display and for the follower. Play `start_audio.wav`. Create `~/init_finish`, which tells others that the node is ready.

### What the model is told

The prompt says that the model is a friendly robot, and it sets the order of a task:

1. Break the task into numbered steps.
2. Before each function say in at most 20 words, wittily, what comes.
3. After it comment on the result, at most 20 words.
4. At the end give a summary of at most 40 words. Answer in English.

The Chinese text asks for a robot that speaks in the first person as to a friend. The plan, the words before a function and those after it have 10 to 20 characters each, the summary 10 to 15. A short text is also wanted when no function is needed.

### What it offers to others

Beside `~/init_finish` the node offers three interfaces. No spoken task needs them, and the first two [do not work as meant](#parts-of-it-that-never-worked); the third lets you watch what the program has found:

<!-- BEGIN GENERATED table file=data/api/large-model-interfaces.yaml columns=name,role,type,meaning where=node:/llm_control_move -->
| Topic or service | Role | Type | What it says or does |
|---|---|---|---|
| /llm_control_move/transport_mode | serves | large_models_msgs/srv/SetString | Only the program llm_control: pick starts a trial of the grip, place was meant to start one of the putting down and ends with an error. The reply, success true with an empty message, comes before the trial and for any text. |
| /llm_control_move/transport_color | serves | large_models_msgs/srv/SetString | Only the program llm_control: meant to set the color; the original's function cannot be called. |
| /llm_control_move/result_image | publishes | sensor_msgs/msg/Image | Only the program llm_control: bgr8, the camera picture with the found boxes. |
<!-- END GENERATED -->

How this is known: the examined robot's `llm_control.py`.

## While it runs

After the start the program reacts to four things: a call, words from the model, the end of speech, and the wake word.

**A call** on `/agent_process/tools` is carried out in one thread, one after another. The function's text goes back on `/agent_process/tools_result` with the number and name of the call. An error is caught and returned as a text with the function's name. A pause of 2 s follows.

**Words** on `/agent_process/result` are spoken, unless they are the list of steps. The program takes a text for that list, and stays silent, if one of its lines begins, after blanks, with a whole number and a point. By this rule a line that begins with "3.5 m" is silent, too.

**When speech has ended,** the program calls `/vocal_detect/enable_wakeup` with true each time, so that the wake word works again. That also happens after the words before a function, so the wake word works while the function runs. Nothing else switches listening on. If a whole task brings only the list of steps, or no words at all, the original stays deaf. In yours call `enable_wakeup` at once for each text that is not spoken, also for an empty one.

**On the wake word** it does this:

1. Stop line following if it runs.
2. Send `gait` -1 with `time` 1 to the walking program, which takes [the stance `SLAM_POSE`](../api/walking.md#choose-the-values-of-a-counted-walk), and wait 1 s.
3. Make the follower forget its object, and forget all boxes.

Which waits it ends depends on two marks. Every task begins with a wake word, so it matters when each mark is set anew:

| Mark | Set | Cleared by | Ends the wait of |
|---|---|---|---|
| a line is followed | by `line_following` | the wake word only, not by a normal end | `lidar_scan_detect` |
| a counted walk is waited for | by `robot_move_control`, after its first second | the wake word, after step 3, so 1 s after it was heard | `robot_move_control` |

So a wake word before a function begins does not cut that function short. There is one exception, and it is right: a wake word between `line_following` and `lidar_scan_detect` ends the latter after its first 2 s. And `lidar_scan_detect` without a line followed before returns after 2 s.

**The wake word does not end a walk to a place.** `move_to_location` goes on waiting, and Nav2 goes on sending velocities, so the robot soon walks on after the stance (inferred). `navigation_controller` offers no way to cancel. If yours shall stop there, give that program a service of your own that calls `cancelTask()`, and let the function return that the user stopped it.

The display thread shows the color picture and to its right the depth picture in a window named `result_image`. The boxes are green (0, 255, 0), 2 pixels thick, and stay until the wake word or the next question about distances. The depth in mm is multiplied by 0.2, cut at 255 and colored with OpenCV's `COLORMAP_JET`, so everything beyond 1.275 m looks alike.
It publishes the color picture with its boxes, without the depth, on `~/result_image`. The key q or Esc in the window ends this thread and the follower, so nothing can be gripped after that. The functions, the display and the follower take their pictures from the same store, so each picture reaches only one of them.

How this is known: the examined robot's `llm_control.py`.

## The functions

This is what the model can order. All arguments are required. In the JSON schema `direction`, `rotation` and `step` have the type `number`, all others `string`. Three have a list of allowed values (`enum`): `destination` (the five [names](#the-places)), `color` (the five colors) and `action` (`pick`, `place`).
A function without arguments has empty `properties`. The model may send `step` as `2.0`, so make a whole number of it before you use it.

| Function | Arguments | Does |
|---|---|---|
| `get_available_locations` | none | gives the table of [places](#the-places) |
| `get_current_location` | none | gives the name of the nearest place with the word `at` (less than 0.2 m away) or `near`. Waits up to 10 s for the first `/amcl_pose` |
| `move_to_location` | `destination`: one of the five names | [walks there](#walking-move_to_location-and-robot_move_control) |
| `robot_move_control` | `direction` 0 to 3.14 rad, `rotation` -0.2 to 0.2 rad/s, `step`, 4 for a turn | [walks a counted number of steps](#walking-move_to_location-and-robot_move_control) |
| `line_following` | `color`: red, green, blue, black, yellow | [begins to follow a line](#following-a-line-line_following-and-lidar_scan_detect) and returns at once |
| `lidar_scan_detect` | `scan_detect`: a text, not used, but the original does nothing if it is empty | [waits until line following has ended](#following-a-line-line_following-and-lidar_scan_detect); the model must call it after `line_following` |
| `describe_current_view` | `question` | has the picture model answer in 10 to 40 words, without a question back; speaks the answer and returns it |
| `get_object_box_distance` | `user_query` | has the picture model box one or more objects; returns the mean depth in each box in m |
| `obj_box_detect` | `user_query` | waits 3 s, then has the picture model box one object; returns its answer |
| `object_track` | `box`: a text | was meant to follow that box; [never worked](#parts-of-it-that-never-worked) |
| `arm_transport_function` | `object_name`, `action`: `pick` or `place` | [grips](#gripping-arm_transport_function-with-pick) or [puts down](#putting-down-arm_transport_function-with-place) |

The description of each function and argument tells the model when to use it. They are Chinese with the English behind them, whichever language is set. Beyond what the table says they give these rules, which a copy needs to get similar plans:

- `move_to_location` takes long, and its return means that the robot has arrived.
- `lidar_scan_detect` must always be called while a line is followed. Its description promises that it helps to avoid obstacles.
- `obj_box_detect` and `object_track` are for things that no color names; `object_track` needs the box first.
- `describe_current_view` is not for gripping and putting down.
- `arm_transport_function` finds the object by itself, so no box is needed before it.

The maker also wrote stage directions of a show into them. Write your own for your rooms:

- At the zoo, tell which animals are there.
- Look for the football on the football field, then at home.
- If somebody is thirsty, go to the store and grip a drink, the smallest or the red one, not the black one.

### What each function returns

The model only reads these texts, so the wording is free. What counts is that each text says what happened. Except for `move finished` the original gives most of them in Chinese with the English in parentheses behind it.

| Function | Text |
|---|---|
| `get_available_locations` | a JSON object with an indent of 2: each name with a list of five numbers, x, y, roll, pitch, yaw; roll and pitch are 0. Chinese letters stand as they are |
| `get_current_location` | that the robot is at, or near, the named place; or that it does not know where it is |
| `move_to_location` | that the named place was reached; or that the name is not known |
| `robot_move_control` | `move finished` |
| `line_following` | that it follows the line of that color |
| `lidar_scan_detect` | that line following has stopped, and whether standing was the cause |
| `describe_current_view` | that the look succeeded, with the answer of the model; or that it failed |
| `get_object_box_distance` | for each object the name, a colon and the distance as `0.25m`, rounded to three places, joined with a comma; without a good depth a word that says so; nothing found, a sentence |
| `obj_box_detect` | that it was found, with the model's answer as a dictionary, **also if `xyxy` is empty**; `{}` after an error. In yours say that it was not found |
| `object_track` | was to be `Start Tracking`, at once; the original returns the text of an error |
| `arm_transport_function` | the action, the name of the object and that it is finished; or that the object was not found |

The last row holds a trap: the text says "finished" also if nothing was gripped, so the model cannot tell.

### The places

The first three functions of the list work with a table of five places in the program, in m and degrees in the frame `map` of the stored map. No other program reads these names, so use your own names and rooms. Only the list for the model and the table must agree.

To make the same names as the original, note that each is one text: the Chinese word, then the English one in plain parentheses, without a blank between the two. The same five texts are the allowed values of `destination`, in this order, whichever language is set. They stand here as Python writes them in escapes:

| Place, exact name | x | y | yaw |
|---|---|---|---|
| `\u52a8\u7269\u56ed(Zoo)` | -0.782467 | 1.1869 | 0.00402482 |
| `\u8db3\u7403\u573a(Football Field)` | 0.822368 | 0.756738 | -0.061 |
| `\u8d85\u5e02(Store)` | -0.540225 | -0.89297 | 0.066667 |
| `\u5bb6(Home)` | 0.943655 | -0.534877 | -0.006 |
| `\u8d77\u70b9(Starting Point)` | -0.129831 | 0.0669761 | 0.0 |

### Walking: `move_to_location` and `robot_move_control`

The two functions walk in different ways. `move_to_location` leaves the way to Nav2:

1. Send the stance `gait` -1 with `time` 1 and wait 1 s.
2. Walk two steps back: `gait` 2, `direction` pi, `time` 1, `steps` 2, the rest as the walking client sets it (`stride` 30, `height` 15). Wait 3 s.
3. If the name is not in the table, return a text that says so.
4. Call `/navigation_controller/set_pose` and wait without limit for `/navigation_controller/reach_goal`.
5. Beep twice with one message on `/ros_robot_controller/set_buzzer`: `freq` 2500, `on_time` 0.1, `off_time` 0.5, `repeat` 2.

A place that is not reached [is never reported](large-model-programs-places-and-carrying.md#walking-to-a-place-navigation_controller), so step 4 can wait for good. Give it a time limit, and check the name before the first step.

`robot_move_control` sends one counted walk with the values of [`llm_control_move`](large-model-programs-walking-and-seeing.md#walking-in-counted-steps-llm_control_move). Then it waits 1 s and `step` seconds more; the wake word ends the longer wait. As there, refuse a `step` below 1, because 0 means walking without end.

### Following a line: `line_following` and `lidar_scan_detect`

`line_following` calls `/line_following/enter`, `set_color` and `set_running` true, in this order, and returns at once. The app program does not know yellow, although the model may choose it.

The model must then call `lidar_scan_detect`, which waits for the end. In spite of its name it uses no lidar. It watches the velocities that line following sends on `/controller/cmd_vel`:

1. Wait 2 s and set the remembered velocity to 0.
2. Look every 10 ms at the last velocity that came. Count the looks in a row in which both the speed ahead and the turning rate are smaller than 0.001 **in size**, without their signs.
3. After 500 such looks call `/line_following/set_running` false, wait 2 s, call `/line_following/exit`, wait 1 s, and return that it has stopped.

The wake word also ends the wait. The function then returns that line following has stopped, without calling `set_running` or `exit` itself. The program notes velocities only after `line_following` has been called once.

**This test does not see an obstacle.** `/line_following` [sends nothing at all](app-programs-line-and-object.md#from-the-line-to-a-velocity) when it stops for one or loses the line. So the last velocity, 0.05 m/s ahead, stays remembered, and the function waits until the wake word comes (inferred).
The robot meanwhile [walks on](app-programs-line-and-object.md#the-obstacle-note) with that velocity. Only a line that was never found ends the wait, after about 7 s.

In a rebuild count also the time since the last velocity: none for 5 s means that line following has stopped sending. Then send the stance before you return, because the walk does not end by itself.

### Questions about pictures

Three functions and the grip ask a model about a picture. These questions do **not** go through `/agent_process`. `llm_control` has a client of its own and calls [`vllm`](speech-package.md#asking-a-model) directly. In English it asks at OpenRouter with `vllm_model`, in Chinese
at Alibaba Cloud with `qwen-vl-max-latest`, not at StepFun as the other examples. Each question takes one stored color picture.

Whoever wants a box asks for corners in pixels, in both languages: `{"object": "name", "xyxy": [xmin, ymin, xmax, ymax]}`, or a list of these for `get_object_box_distance`. If the answer stands between backquotes marked `json`, they are taken off.

The numbers are used as they come, as pixels of the camera's picture of 640 x 400. No [`data_process`](speech-package.md#reference) follows here, also not in Chinese, although [`vllm_track`](large-model-programs-walking-and-seeing.md#reading-the-answer) and the carrying program convert Chinese answers from a scale of 0 to 999. Those two ask another model, that of StepFun. Which scale `qwen-vl-max-latest` uses was not tried. Before you use boxes in Chinese, ask your model for the box of an object near the lower right corner: numbers above 640 across, or above 400 down, are on the larger scale and need `data_process`.

The prompts for boxes ask for the name in English, for nothing that was not named, and for an empty `xyxy` (or an empty list) if the thing is not there. The prompt of `describe_current_view` describes a household robot and holds the question, which also goes out as the user's message. In Chinese it adds two rules of the maker's show: say nothing of wooden pallets or round tables, and call the Eiffel Tower bronze.

For the distance the box is cut by one pixel on each side, and only depths above 0 and below 30000 mm count. Their mean is the result.

### Gripping: `arm_transport_function` with `pick`

This function boxes the object, works out where it is, and closes the gripper there. It does not walk to the object, so the object must already be within reach of the arm.

1. Move the arm to 500, 700, 155, 70, 500, 730 in 1.5 s and wait 2 s. Take the standard stance (`gait` -2) and wait 1 s.
2. Box the object by its name. The question to the picture model is only "Detect the" and the name. If nothing is found, return that. If the question fails and a box from an earlier `obj_box_detect` is still kept, the original grips at that one; forget old boxes first.
3. Hand the box to the follower, which starts with the next stored picture, not with the one that the model saw, and wait 1 s. The first middle of the box that the follower gives counts, half the sum of its corners cut to whole pixels, together with the depth picture taken at that moment. Stop following and wait 1 s. If the follower never gives a box, the original waits here without end; give up after a few seconds.
4. Work out the position as on [the pick-up program](large-model-programs-the-pick-up-program.md#where-the-object-is), with one difference: the camera point p is further changed by -0.035 m in its second and +0.02 m in its third number. Without one good depth nothing moves, and the function ends here.
5. Choose the pitch, that is, how steeply the gripper comes down: 80 degrees if the height is below 0.1 m, else 30. Then take 0.01 m off x and off the height, and ask the arm calculation for the servo positions.
6. Move the arm as in the table. If the arm calculation finds no solution, only the last row happens.

| Movement | Move time, s | Then wait, s |
|---|---|---|
| servo 19 to its place | 1 | 1 |
| servos 19 to 23 to theirs | 1.5 | 1.5 |
| servo 24 to 500 (close) | 0.5 | 1 |
| 500, 700, 155, 70, 500, 500 (back) | 1.5 | 1.5, then 15 more |

The last 15 s are only 0.2 s if the name of the object is exactly the Chinese word for a football, `\u8db3\u7403`. Why is not known. The text returned is the same whether something was gripped or not.

### Putting down: `arm_transport_function` with `place`

Putting down needs no picture: the arm always goes to the same pose and opens the gripper there. The function takes one stored picture without using it and waits 1 s, then takes the stance `gait` -2 and waits 1 s. These poses follow:

| Pose: servos 19, 20, 21, 22, 23, 24 | Move time, s | Then wait, s |
|---|---|---|
| 500, 100, 470, 300, 500, 500 | 1.5 | 1.5 |
| the same again | 0.3 | 0.3 |
| 500, 200, 310, 325, 500, 700 (open) | 0.5 | 0.5 |
| the same again | 0.3 | 0.3 |
| 500, 700, 155, 70, 500, 500 | 1.5 | 1.5 |
| the same again | 1.5 | 0.3 |

How this is known: for all functions, the examined robot's `llm_control.py`.

### Parts of it that never worked

Leave these out or write them anew, because the code holds them without the effect they were meant to have:

- **`object_track`** stops with an error when it reads the box. If it did not, no velocity would be sent: that part is switched off, so nothing walks after the object. It was meant to return `Start Tracking` at once and to let the follower's thread go on, so that the model could speak meanwhile. Use the way of [`vllm_track`](large-model-programs-walking-and-seeing.md#walking-after-a-described-object-vllm_track): scale the picture and the box to 960 x 600, because the follower's row 300 is the middle of a picture 600 high. Return at once, follow in a thread of its own, and send the stance once on the wake word or when the object is lost.
- **The follower** is called in the form of the public `ObjectTracker` with a depth picture. The robot's class [has another form](maker-libraries-picture-helpers.md#the-public-code), so the call would fail, and the grip would wait for its box without end.
- **`transport_color`** stops with an error.
- **`transport_mode`** answers `success` true with an empty message at once, for any text. It reads the two pixels again and starts a trial in a thread of its own; see below.
- **A function that returns nothing** leaves `agent_process` waiting without end. This happens if an argument is empty or missing, or if the model names a function that does not exist. Answer with a text that says so.

The trial that `transport_mode` starts depends on the text. With `none` nothing useful follows. With `pick` and `place` the arm takes the pose with which a pick begins and waits 2 s, and the robot takes the stance. With `place` the thread then ends with an error.
With `pick` the arm goes to 500, 80, 330, 710, 500, 730 in 1.5 s, holds it for about 7 s and goes back. Then `arm_transport_function` is called with the object `red` and `pick`. Do not copy that pose before you have checked on a supported robot that it touches nothing.

How this is known: the examined robot's `llm_control.py` and `track_anything.py`; the consequences are inferred.

## The launch files

A launch file starts several programs together. `llm_control` has two, one inside the other: the outer one brings up the robot's programs, the inner one the speech programs and `llm_control` itself.

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

The outer one is `llm_control_progress.launch.py`. Its argument `function` decides whether the robot can walk to places:

| `function` | Starts |
|---|---|
| `navigation` | the viewer RViz with `navigation/rviz/navigation_controller.rviz`, `navigation/launch/navigation.launch.py` (`use_teb` true), `navigation_controller`, and the inner launch file |
| anything else | camera, walking program, lidar, `/line_following` (`debug` false), and the inner launch file. Without navigation, `move_to_location` cannot work |

With `navigation` nothing starts `/line_following`. The program then warns three times, begins about 15 s later, and still offers `line_following` to the model, which is told that the robot follows the line although nothing happens. Start `/line_following` yourself in this case, or take the two functions for lines out of the list.

The inner one is `llm_agent_progress.launch.py`. It starts the three speech and model programs and `llm_control` with `use_depth_cam` and `transport_debug`. With `function` `smart_factory` or `road_network` it names programs that do not exist.

These are the arguments of both:

| Launch file | Arguments with defaults |
|---|---|
| `llm_control_progress.launch.py` | `function` (`default`), `use_depth_cam` (`True`), `camera_topic` (`/depth_cam/rgb/image_raw`); for navigation also `map` (`map_01`), `robot_name`, `master_name` |
| `llm_agent_progress.launch.py` | `function`, `mode` (1), `interruption` (`False`, not used), `camera_topic`, `use_depth_cam` (false), `transport_debug` (`none`) |

The inner file sets `use_depth_cam` to false by default, and the program needs true. The outer file passes true on, so start that one, or give the argument yourself.

How this is known: the examined robot's two launch files.

## The demonstrations

Before you try function calling, test your accounts with something smaller. The folder `/home/ubuntu/large_models` in the container holds 21 small programs that show the package `speech` by itself, without ROS and without moving anything. They have [a page of their own](large-model-demonstrations.md).

## Check your copy

These tests need no model and no robot that walks: a stand-in answers in place of the model, and you watch the topics. The first three rows test the exchange, the others `llm_control`.

| Test | Expected |
|---|---|
| `agent_process` with the kind `llm_tools`, a stand-in model that answers any sentence with the words `Look.` and the call `describe_current_view` | the model got the functions as a list of dictionaries, not of texts; one message on `/agent_process/tools` with number, name and `{"question": ...}`; then `Look.` on `/agent_process/result` |
| then a `Tools` message with the same number and `a cup` on `/agent_process/tools_result`; the stand-in answers `Done.` | `Done.` on `/agent_process/result`; the next sentence begins a new round |
| `set_model` between the call and its result, then a sentence | your copy: a new round begins. The maker's code waits for the old result |
| a result text whose second line begins `1.` | not spoken |
| `get_current_location` with the robot at (0.95, -0.40) | at Home (0.135 m away) |
| the same at (0.0, 0.5) | near Starting Point (0.452 m) |
| `get_available_locations` | JSON that reads back as five names with five numbers each; the first is `\u52a8\u7269\u56ed(Zoo)` with -0.782467, 1.1869, 0, 0, 0.00402482 |
| `move_to_location` with `Zoo` alone | a text that the name is not known; no call of `/navigation_controller/set_pose` |
| `get_object_box_distance`, stand-in answer `[{"object": "cup", "xyxy": [100, 100, 120, 120]}]`, a depth picture of 250 mm everywhere | `cup: 0.25m` |
| `line_following`, then `lidar_scan_detect` while `angular.z` -0.1 and `linear.x` 0 come on `/controller/cmd_vel` | no end after 10 s, because a turn to the right is a movement |
| the same, then true on `/vocal_detect/wakeup` | `set_running` false, `Traveling` with `gait` -1, and the result at once |
| true on `/vocal_detect/wakeup`, 2 s later `robot_move_control` with 3 steps | the result comes 4 s after the walk was sent; the earlier wake word does not shorten it |
| a call with a function name that does not exist | your copy: one message on `/agent_process/tools_result` that says so. The original sends none |
| `obj_box_detect`, stand-in answer `{"object": "cup", "xyxy": []}` | your copy: not found. The original says found |
| `llm_tools` raises an error, then a new sentence comes | your copy: an empty text on `/agent_process/result`, then a new round. The maker's code answers nothing more |
| an empty text, or only `1. walk`, on `/agent_process/result` | your copy: nothing spoken, one call of `/vocal_detect/enable_wakeup` with true |
| `move_to_location` with a right name, then true on `/navigation_controller/reach_goal` | one message on `/ros_robot_controller/set_buzzer` with `repeat` 2, then the result |
| the texts handed to `set_tool`, read back as JSON | eleven functions; the type of `direction`, `rotation` and `step` is `number`; `enum` stands with `destination`, `color` and `action` |

In the test with `Zoo` alone the original walks two steps back before it answers. So put a stand-in in place of the walking program, or check the name first in your copy.

How this is known: worked out from the code, not run.

## What a rebuild should not copy

The worst fault is a talk that hangs, because the robot then answers nothing more:

- A round that ends in endless waiting because one function returned nothing. Always send a result.
- A thread that ends when [the model fails](#when-the-model-fails-during-a-round), and a robot that stays deaf after a task without spoken words.
- A walk to a place without a time limit, and two steps back before the name of the place is checked.
- `lidar_scan_detect` as it is, because it [misses an obstacle](#following-a-line-line_following-and-lidar_scan_detect).
- The parts under [Parts of it that never worked](#parts-of-it-that-never-worked).
- The demand for the graphics processor: the follower of `vllm_track` does without.

## What it must copy to stay compatible

The words that the robot says are yours to choose. An `agent_process` and an `llm_control` from different hands work together only if both keep this:

- The three texts in `Tools`, and that the number comes back unchanged.
- One call at a time, and one result for each.

**Next:** the [small demonstrations](large-model-demonstrations.md), the last programs of this group; or the [tests against the original](acceptance-tests.md) for the whole robot.

## Open questions

What is open here matters only to someone who wants function calling exactly as the maker meant it.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **What agent_process must add:** in the container, `python3 -c "from speech import speech; print(hasattr(speech.OpenAIAPI, 'llm_tools'))"`. Enter whether the robot's build has the calls for functions.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>8 places cited</summary>

  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/driver/controller/controller/step_controller.py, function set_step_mode_base
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug

  </details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
