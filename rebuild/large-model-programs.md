<!--
title: "Large-model programs: speech and answers"
description: "How to write the three programs behind every spoken dialogue -- listening, asking a language model, speaking -- with topics, services, models, sounds, launch files and the course of one dialogue."
part: rebuild
status: draft
order: 91
group: Examples, voice and large models
-->
# Large-model programs: speech and answers

Three small programs let the robot hold a spoken dialogue. The first (`vocal_detect`) waits for the wake word, the phrase that makes the robot listen, and
turns your next sentence into text. The second (`agent_process`) sends the text to a large language model at an outside company. The third (`tts_node`) speaks the
reply. The maker's example programs stand on top of them and turn the model's answer into walking, looking and gripping.
You write the three yourself and need a voice unit, a loudspeaker, the internet and accounts of your own; the robot walks and sees without them. Remember one thing: the
robot stops listening after every sentence, and only the example that is running makes it listen again.

This page rests on the examined robot's files, read completely. No voice unit and no account was connected, so nothing here was seen working. What the outside
services return, and the inside of the compiled package `speech`, is beyond this page. Read first: [voice helpers](maker-libraries-voice-helpers.md)
for the shared settings and the wake word, and [speech package](speech-package.md) for `speech`. The [voice programs](voice-programs.md) of the pages before are the other way to speak to the robot: they know only fixed orders, but need no internet.

<!-- BEGIN GENERATED hazards id=voice-device-moves-robot form=short -->
- HAZARD: If the maker's voice device is plugged in, every start of the robot also starts a program that walks on spoken words. ([full text](../api/using-display-and-controls.md#spoken-orders))
<!-- END GENERATED -->

The drawing follows one dialogue from top to bottom. The three programs in the box are the subject of this page. Look at the last arrow: it is the one that lets the robot hear again.

```mermaid
sequenceDiagram
  participant U as Person
  box rgba(110,150,200,0.2) This page
  participant V as vocal_detect
  participant A as agent_process
  participant T as tts_node
  end
  participant P as Example program
  participant S as Outside services
  U->>V: wake word
  V->>P: wakeup (true)
  U->>V: a sentence
  V->>S: sound
  S->>V: text
  V->>A: asr_result (text)
  Note over V: stops listening
  A->>S: instructions and text
  S->>A: answer
  A->>P: result (the answer)
  P->>T: tts_text (words to say)
  P->>P: walk, look or grip
  T->>S: words
  S->>T: sound
  T->>P: play_finish (true)
  P->>V: enable_wakeup (true)
```

## How it works

Each of the three is a node, a program that takes part in [ROS 2](../api/ros2-basics.md). Nodes send messages on topics, which are named streams, and call each other through services, which give a reply. The three know nothing of the robot's body: they only pass on texts and pictures.

Follow one sentence. You say the wake word, and `vocal_detect` publishes true on `/vocal_detect/wakeup`, plays a short answer, opens the microphone and
hands the sound to a speech service. The text comes back and goes out on `/vocal_detect/asr_result`. At that moment `vocal_detect`
stops listening for the wake word.

`agent_process` takes the text, puts the prompt in front, and asks the model. The prompt is the standing instruction that the running example has given it. The model's answer goes out unchanged on
`/agent_process/result`, and the example reads it. Most examples have told the model to answer with a small JSON text that holds a list of actions and one
sentence to say. The sentence goes to `/tts_node/tts_text`, and the actions become commands to the robot.

When the sentence has been spoken, `tts_node` publishes true on `/tts_node/play_finish`. The example then calls the service `/vocal_detect/enable_wakeup`, and the wake
word works again.

This has two consequences. The example, not `vocal_detect`, decides when the robot listens again, so an example that ends or waits leaves it deaf. And while an example works through its actions, the wake word
usually cannot interrupt it.

How this is known: the examined robot's `vocal_detect.py`, `agent_process.py`, `tts_node.py` and the examples.

## What you need

The programs run in the Docker container, under ROS 2 Humble and Python 3.10. Two environment variables steer them. Without `ASR_LANGUAGE` none of the three starts, and
without `MIC_TYPE` the launch file of `vocal_detect` fails:

| Variable | Value | Chooses |
|---|---|---|
| `ASR_LANGUAGE` | `Chinese`, or another word that acts as English. Write exactly `English`, because `llm_control` knows only these two words | services, models, sounds and prompts |
| `MIC_TYPE` | `xf` for the six-microphone array, any other word for the WonderEcho Pro | the voice unit; read by the launch file of `vocal_detect` only |

These packages must be there as well. The versions are those in the container:

| Package | Version or source | Used for |
|---|---|---|
| `speech` | 1.1, see [speech package](speech-package.md) | listening, speaking, models |
| `large_models.config` | [voice helpers](maker-libraries-voice-helpers.md#shared-settings-large_modelsconfig) | names, addresses and models |
| `large_models_msgs` | [interface definitions](interface-definitions.md) | service types |
| `openai`, `dashscope`, `webrtcvad` | 1.106.1, 1.24.3, 2.0.10 | inside `speech`; `large_models.config` also imports `dashscope` itself |
| `cv_bridge`, NumPy | those of the container | pictures |

The last thing you need are accounts of your own with the companies in the next table. Enter their keys in the
[four names for keys](maker-libraries-voice-helpers.md#shared-settings-large_modelsconfig) of the settings file.

### What goes to which service

The programs send what you say, and with some examples a camera picture, to outside companies. The language decides which company gets what:

| Job | English | Chinese | What is sent |
|---|---|---|---|
| speech to text | OpenAI, `whisper-1`, language `en` | Alibaba Cloud, `paraformer-realtime-v2` | the sound from the microphone after the wake word |
| text answers | OpenAI, `gpt-4o-mini` | Alibaba Cloud, `qwen-max-latest` | the prompt and your sentence |
| answers about a picture | OpenRouter, `qwen/qwen2.5-vl-72b-instruct` | StepFun, `step-1o-vision-32k` | the prompt, your sentence and one camera picture |
| text to speech | OpenAI, `tts-1`, voice `onyx` | Alibaba Cloud, `sambert-zhinan-v1` | the words to say |

Answers to texts and pictures come through the chat interface that OpenAI defined, whichever company runs the model. So you can change the model by changing three settings: its name, the key and the address. Speech goes by other
ways, which are described with [the package `speech`](speech-package.md).

The addresses stand on [voice helpers](maker-libraries-voice-helpers.md#shared-settings-large_modelsconfig). Where an example deviates, its section says so. None of these models was asked for this spec, and a service may
have withdrawn one since.

How this is known: the examined robot's `config.py` and the calls in all programs; the versions from `evidence/2026-12-29-computer-and-container/container-python.txt`.

## The two packages

The maker keeps the three programs in one ROS 2 package and the examples in a second. Both are Python packages for `ament_python`, version 0.0.0, license Apache-2.0. Neither declares a dependency; a rebuild should. `setup.cfg` sends
the programs to `lib/<package>`, where `ros2 run` finds them under these names:

| Package | Folder in the workspace's `src` | Programs (`ros2 run` names) |
|---|---|---|
| `large_models` | `large_models/large_models` | `vocal_detect`, `agent_process`, `tts_node` |
| `large_models_examples` | `large_models_examples` | `llm_control_move`, `llm_color_track`, `llm_visual_patrol`, `navigation_controller`, `automatic_pick`, `automatic_transport`, `vllm_with_camera`, `vllm_track`, `vllm_navigation`, `vllm_navigation_transport`, `vllm_transport_dietitianl`, `llm_control` |

Two more names are registered in the second package and have no file, so starting them fails: `llm_control_move_offline` and `transport_dietitianl`. Leave them out.

### What is installed

Besides its programs and its `package.xml` each package installs a few folders. Note what is missing, because an ordinary build would then lack it.

- **`large_models`** installs the folder `launch` to `share/large_models/launch`, but **not the sounds**. The settings file finds them beside itself, in `resources/audio`. That works only because the workspace is built with
  [`--symlink-install`](ros-setup.md), so that the installed module points into `src`. Install them properly, or build the same way.
- **`large_models_examples`** installs `config/*.yaml` to `share/large_models_examples/config`. All files of the program folder, with the subfolders `navigation_transport`, `transport_dietitianl` and `function_calling`, go to
  `share/large_models_examples/large_models_examples/...`. The launch files lie among the programs there, and launch files include each other by that path. The model files in `resources/models` are not installed.

The launch files of both packages look for everything else in the installed packages (`get_package_share_directory`): the launch files of `controller`, `slam`, `navigation`, `peripherals` and `app`, the maps in `slam`, and the settings files.
Only the [three basket files](large-model-programs-places-and-carrying.md#the-basket-programs-for-another-robot) can choose `src` instead.

The three subfolders have no `__init__.py`, so the search for packages leaves their programs out of an ordinary install (inferred). A rebuild adds one to each.

How this is known: the examined robot's `setup.py`, `setup.cfg`, `package.xml` and launch files of both packages; `evidence/2026-12-29-computer-and-container/ros-executables.txt` for the names.

## Interfaces

The examples, and your own programs, reach the three nodes only through the topics and services below, so a rebuild must offer every one of them under the same name and type. All topics are reliable and volatile with a history of one message:
nothing is kept for a program that joins late, and of two texts sent quickly the first can be lost. Where a row below says only "success true", the field `message` of the reply stays empty.

In the later sections `~` stands for the node's own name, as in the programs: `~/wakeup` of `vocal_detect` is `/vocal_detect/wakeup`. The programs run without a [name space](../api/ros2-basics.md#names-and-name-spaces) (a prefix to all names), so the
full names are those of the tables.

### What `vocal_detect` offers

This node is both the source of the sentences and the switch for listening. The service to remember is `enable_wakeup`:

<!-- BEGIN GENERATED table file=data/api/large-model-interfaces.yaml columns=name,role,type,meaning where=node:/vocal_detect -->
| Topic or service | Role | Type | What it says or does |
|---|---|---|---|
| /vocal_detect/asr_result | publishes | std_msgs/msg/String | The recognized sentence, as text. Sent only if something was understood. |
| /vocal_detect/wakeup | publishes | std_msgs/msg/Bool | Always true: the wake word was heard. Sent before the answer sound is played. |
| /vocal_detect/angle | publishes | std_msgs/msg/Int32 | Direction of the voice in whole degrees, sent just before the sentence. Only with the six-microphone array and in mode 1. |
| /vocal_detect/set_mode | serves | large_models_msgs/srv/SetInt32 | 1: wait for the wake word, then listen once. 2: listen once at once, then go back to 1. 3: listen again and again without a wake word. Any other number: do nothing. A number other than 1 also switches listening on. Reply: success true. |
| /vocal_detect/enable_wakeup | serves | std_srvs/srv/SetBool | true: go on listening in the present mode; false: pause. Wake words that arrived meanwhile are thrown away. Reply: success true. |
| /vocal_detect/init_finish | serves | std_srvs/srv/Empty | Empty reply. The service exists only after the node has finished its start, so a program waits for it and then knows that the node is ready. |
<!-- END GENERATED -->

### What `agent_process` offers

You can use the model in two ways. Either set the model and the prompt once and let every spoken sentence be answered on `/agent_process/result`, or ask one question by a service and get the answer in its reply:

<!-- BEGIN GENERATED table file=data/api/large-model-interfaces.yaml columns=name,role,type,meaning where=node:/agent_process -->
| Topic or service | Role | Type | What it says or does |
|---|---|---|---|
| /vocal_detect/asr_result | subscribes | std_msgs/msg/String | A sentence to answer. An empty text is only logged. |
| /depth_cam/rgb/image_raw | subscribes | sensor_msgs/msg/Image | Color pictures; the topic is the parameter camera_topic. The newest two are kept. |
| /agent_process/result | publishes | std_msgs/msg/String | The model's whole answer as text, unchanged. |
| /agent_process/set_model | serves | large_models_msgs/srv/SetModel | Which model answers from now on: model, model_type (llm or vllm), api_key and base_url are read, the other fields are not. Reply: success true, without a test. |
| /agent_process/set_prompt | serves | large_models_msgs/srv/SetString | The standing instructions for the model. Reply: success true. |
| /agent_process/set_llm_content | serves | large_models_msgs/srv/SetContent | One question at once: query, prompt, model, api_key, base_url. The reply's message is the answer. The settings of set_model stay as they are, and nothing is published. |
| /agent_process/set_vllm_content | serves | large_models_msgs/srv/SetContent | The same with a picture: the one in the request, or the oldest stored camera picture if the request's picture has no data. The reply's message is the answer. |
| /agent_process/record_chat | serves | std_srvs/srv/SetBool | true: collect the recognized sentences from now on; false: stop. |
| /agent_process/get_chat | serves | std_srvs/srv/Trigger | The reply's message holds the collected sentences, joined by commas. |
| /agent_process/clear_chat | serves | std_srvs/srv/Empty | Empties the collection. In the original collecting itself goes on. |
| /agent_process/init_finish | serves | std_srvs/srv/Empty | Empty reply. The service exists only after the node has finished its start, so a program waits for it and then knows that the node is ready. |
| /agent_process/set_tool | serves | large_models_msgs/srv/SetTools | For function calling; missing on the robot, in Hiwonder's public code only. The functions that the model may call, one JSON text each. Reply: success true. |
| /agent_process/tools | publishes | large_models_msgs/msg/Tools | For function calling; missing on the robot, in Hiwonder's public code only. The function that the model calls: number, name, and the arguments as a JSON text. |
| /agent_process/tools_result | subscribes | large_models_msgs/msg/Tools | For function calling; missing on the robot, in Hiwonder's public code only. The outcome of a call: the same number and name, and a text for the model. |
<!-- END GENERATED -->

### What `tts_node` offers

To speak, publish a text on the first topic and wait for true on the second:

<!-- BEGIN GENERATED table file=data/api/large-model-interfaces.yaml columns=name,role,type,meaning where=node:/tts_node -->
| Topic or service | Role | Type | What it says or does |
|---|---|---|---|
| /tts_node/tts_text | subscribes | std_msgs/msg/String | A text to speak. An empty text plays the sound for nothing understood. |
| /tts_node/play_finish | publishes | std_msgs/msg/Bool | Always true: the last text or sound has ended. |
| /tts_node/init_finish | serves | std_srvs/srv/Empty | Empty reply. The service exists only after the node has finished its start, so a program waits for it and then knows that the node is ready. |
<!-- END GENERATED -->

The fields of the service types are on [interface definitions](interface-definitions.md#language-models-large_models_msgs). The interfaces for navigation are on
[places and carrying](large-model-programs-places-and-carrying.md), those for gripping on [the pick-up program](large-model-programs-the-pick-up-program.md).

How this is known: the examined robot's three programs.

## Listening: `vocal_detect`

The dialogue begins here. The node watches the voice unit for the wake word, records one sentence and publishes its text. It knows two voice units: a ring of six microphones, which also reports the
direction of the voice, and the WonderEcho Pro, a box with microphone and loudspeaker.

### Its parameters

The node reads seven parameters at its start and never again. The launch file replaces some of the defaults:

| Parameter | Default in the program | From the launch file | Meaning |
|---|---|---|---|
| `awake_method` | `xf` | the value of `MIC_TYPE` | `xf`: six-microphone array; any other word: WonderEcho Pro |
| `mic_type` | `mic6_circle` | the same | form of the array |
| `port` | `/dev/ring_mic` | the same | serial device of the voice unit |
| `enable_wakeup` | true | true | whether it listens at the start |
| `enable_setting` | false | false | true: write the wake word into the array at the start; takes over 30 s |
| `awake_word` | `hello hi wonder` | `xiao3 huan4 xiao3 huan4` | used only if `enable_setting` is true. Chinese syllables with the number of the tone |
| `mode` | 1 | 1 | how it listens, see [below](#its-work) |

Because `enable_setting` is false, the wake word that holds is the one stored in the voice unit, whatever `awake_word` says. The launch file has five arguments: `mode`, `enable_wakeup`, `awake_method`, `chinese_awake_words` (it fills `awake_word`) and
`enable_setting`.

### At the start

The classes named here come from the package `speech`:

1. Open the voice unit on `port`. For `xf` use `CircleMic`, which also gets the wake word, the form of the array and `enable_setting`; otherwise use `WonderEchoPro`. If the port is missing, the program ends with an error.
2. Make the listener. For Chinese this is `RealTimeASR`; otherwise `RealTimeOpenAIASR`, then `update_session(model='whisper-1', language='en')`.
3. Create the topics and services, start the working thread, create `~/init_finish`, log `start`.

### Its work

The working thread first empties the port. Then it repeats the following without end. The mode decides what makes it listen: the wake word (1), a single request by a program (2), or nothing at all, because it listens again and again (3).

1. If listening is off, wait 20 ms.
2. Mode 1: ask the voice unit once (`wakeup()`). If nothing was heard, wait 20 ms. If the word was heard, publish true on `~/wakeup`, play `wakeup.wav`, then listen once.
3. Mode 2: listen once, then set the mode to 1.
4. Mode 3: listen once.
5. Any other mode: wait 20 ms.

"Listen once" means:

1. Call `asr()` and wait for the text. In Chinese the model's name goes along.
2. If there is a text: play `dong.wav`; with the array and in mode 1 publish the angle; publish the text; switch listening **off**.
3. If there is none: play `dong.wav`, and in mode 1 also `no_voice.wav`. Listening stays on, so in mode 1 the wake word is needed again.

How long it listens is decided inside `speech`, because `vocal_detect` sets no times. The [public builds](speech-package.md#listening-with-openai) of that package give up after 3 s without speech. A pause of 800 ms (English) or 1500 ms (Chinese) ends the sentence. There is no longest
time for a sentence in either language. The robot's build should do the same (inferred).

The services `set_mode` and `enable_wakeup` empty the port before they set their value, so that an old wake word does not count.

### Three faults of the original

In the original an angle of exactly 0 degrees counts as nothing heard. And a damaged message from the array raises an error that nothing catches. The working thread then ends while the node runs on, and
[no word is heard any more](maker-libraries-voice-helpers.md#hearing-the-wake-word).

The third fault lies in the order of step 2: the text goes out first, and listening is switched off after it. A program that answers in between, with `enable_wakeup` true, is overruled, and the robot stays deaf (inferred). Nothing depends on this order. In yours switch listening off, then publish the text.

How this is known: the examined robot's `vocal_detect.py`, `vocal_detect.launch.py` and `awake.py`.

## Asking the model: `agent_process`

The text from `vocal_detect` arrives here. The node remembers five things: the prompt (empty at the start), the model (`llm_model` of the settings), the kind of model, a client made from `api_key` and `base_url`, and a queue of
at most two camera pictures. The kind is `llm` for a model that gets text only, as at the start, or `vllm` for one that also gets a picture.

The node's one parameter is `camera_topic`: `depth_cam/rgb/image_raw`, from the launch file `/depth_cam/rgb/image_raw`.

### On each input

Each topic and service has its own small task:

| When this comes | The node does |
|---|---|
| a picture | Turn it into blue, green, red with 8 bits. If two are stored, drop the older. Store it. |
| a sentence that is not empty | If collecting is on, add the sentence and a comma to the collection. Then ask the model, as described below the table, and publish the answer on `~/result`, also if it is empty. |
| `record_chat` | Switch collecting on or off. |
| `get_chat` | Hand over the collection without the commas at its end, and keep it. |
| `clear_chat` | Empty the collection. |
| `set_model` | Store model and kind, and make a new client. |
| `set_prompt` | Store the text. |
| `set_llm_content`, `set_vllm_content` | Make a client for this one question, ask, and put the answer into `message` with `success` true. |

For the kind `llm` the question is `llm(sentence, prompt, model=...)`. For `vllm` the node takes the
**oldest** stored picture out of the queue and asks `vllm(sentence, picture, prompt=..., model=...)`. With two pictures stored, the model thus sees the one before the newest. The picture is sent as it comes from the camera, 640 x 400, without scaling.

There is no memory of earlier sentences: every question stands alone. So "and now the other one" means nothing to the model.

### One thing at a time

While the node waits for a model, no picture is stored and no service answers. That has a trap: with `vllm` and no picture stored yet, it waits for a picture that it can no longer receive, and hangs.
In yours, give the pictures or the questions a callback group of their own and run the node with several threads. A callback group tells ROS 2 which of a node's tasks may run at the same time.

### When a service fails

A service can fail because there is no internet, the key is wrong or the model was withdrawn. Both [public builds of `speech`](speech-package.md#asking-a-model) then pass the error on, and the program catches nothing. So the node ends, no result is published, and no later sentence is answered (inferred).

Catch the error in yours, write it into the log, and publish an empty text. An example built as described [below](#what-the-spoken-examples-have-in-common) then speaks its excuse and listens again.
For a single question (`set_llm_content`, `set_vllm_content`) reply with `success` false and an empty `message`. The original has no such reply, because it ends. Its callers read only `message`, so they take an empty one as "no answer".

A service can also be slow. Give up a question after 60 s and treat it like a failure; the original sets no limit of its own. Function calling fails in another way, because it asks from a thread of its own; see [a failure during a round](large-model-programs-functions-and-demonstrations.md#when-the-model-fails-during-a-round).

How this is known: the examined robot's `agent_process.py`; the behavior on failure from two public builds of `speech`, not tried.

## Speaking: `tts_node`

The example has read the answer and now sends the words to say. At the start this node sets the volume to 100 percent and makes `RealTimeTTS` for Chinese or `RealTimeOpenAITTS` otherwise. Then it creates its topics, starts a thread and creates `~/init_finish`.

A message on `~/tts_text` only stores its text, over an older one. The thread looks every 10 ms:

1. If there is no text, do nothing.
2. If the text is empty, play `no_voice.wav`. Otherwise call `tts(text, model=tts_model, voice=voice_model)`, which returns when the text has been spoken.
3. Forget the text and publish true on `~/play_finish`.

Step 3 also forgets a text that arrived while the last one was being spoken. It is never heard, and only one `play_finish` comes for both. A rebuild takes the text out before it speaks.

How this is known: the examined robot's `tts_node.py`; that `tts` waits for the end of the sound is inferred from this use.

## The sounds

Short recordings tell the user what the robot is doing: it is ready, it listens, it did not understand. There is an English and a Chinese set of eight files. The programs open them by name, and none looks at the words or the length, so your own recordings do.

| File | Seconds, English / Chinese | Says | Played by |
|---|---|---|---|
| `start_audio.wav` | 0.6 / 0.8 | I'm ready; in Chinese "all ready" | each example when it is ready |
| `wakeup.wav` | 0.6 / 0.4 | I'm here; the same | `vocal_detect` after the wake word |
| `dong.wav` | 0.4 / 0.4 | a tone of 520 Hz that begins at 0.7 of the full range and dies away, to 0.4 of that after half its time and to nothing at its end; the same file in both sets | `vocal_detect` when listening has ended |
| `no_voice.wav` | 2.2 / 2.5 | is sorry and asks you to say it again; in Chinese that it did not hear clearly, please once more | `vocal_detect`, and `tts_node` for an empty text |
| `error.wav` | 1.3 / 1.0 | is sorry, it cannot do that; in Chinese that it is still learning | only the demonstrations |
| `record_finish.wav` | 1.1 / 0.7 | that it has remembered it; the same | nobody |
| `start_track.wav` | 1.1 / 0.8 | that following begins; the same | nobody |
| `track_fail.wav` | 1.2 / 1.1 | that it could not find the target; the same | nobody |

All are mono with 16 bits. The Chinese set and `dong.wav` have 16000 samples a second, the other English ones 24000. The Chinese folder holds a ninth file, `tts_audio.wav`, which no program opens.

The tone `dong.wav` has 6476 samples. It reaches its full strength within 4 ms. If x is the part of its length that has passed, from 0 to 1, its strength follows `0.7 (0.53 (1 - x) + 0.47 (1 - x)^2)` of the full range, to within 0.006.

You need not make them: the maker's [public repository](../overview/references.md#maker-code) holds the same files, in `src/large_models/large_models/large_models/resources/audio`.
If you want new ones in the same style, the maker made the English ones with OpenAI's `tts-1-hd` and the voice `onyx`,
`wakeup.wav` at speed 0.7 and `start_audio.wav` at 0.9, and the Chinese ones with `sambert-zhinan-v1` (inferred).

How this is known: the files in Hiwonder's code, which have the same checksums as the robot's; the tone measured in the file. The meaning of the words comes from the examined robot's demonstrations `openai_tts_demo.py` and `tts_demo.py`. That the files
came from them is inferred; they were not listened to. The English files' headers hold no valid length; it was worked out from the size.

## Launch files

A launch file starts one or more programs with their settings. Each of the three programs has one named after it, `<program>.launch.py`, which starts it with its output on the screen. `start.launch.py` includes the three at the same time, and the examples include
`start.launch.py`. Order does not matter, because the examples wait for the services.

`start.launch.py` takes two arguments: `mode` (1), which goes to `vocal_detect`, and
`camera_topic` (`/depth_cam/rgb/image_raw`), which goes to `agent_process`. `tts_node.launch.py` has no argument.

How this is known: the examined robot's four launch files. The public copy starts `agent_process` first and the other two 10 s later.

## What the spoken examples have in common

An example waits until the three programs offer their services, and then takes over the dialogue. The spoken examples on the next pages differ in what they do with an answer, but their frame is the same: how they start, wait for an answer, read it and make the robot listen again. Write this frame once. Where
an example departs from it, its own section says so.

### Start of an example

The node must handle several calls at once, so it runs in a `MultiThreadedExecutor`, the part of ROS 2 that spreads a node's work over threads. The subscription to `/tts_node/play_finish` and the start timer are in a reentrant callback group, which lets its members run at the same time.

1. Create the publisher for `/tts_node/tts_text` and the subscriptions to `/agent_process/result`, `/tts_node/play_finish` and, except in `vllm_with_camera`, `/vocal_detect/wakeup`.
2. Wait without limit for `/vocal_detect/enable_wakeup`, `/vocal_detect/set_mode`, `/agent_process/set_model`, `/agent_process/set_prompt` and the services of the example's own. `set_mode` is waited for and never called.
3. From a timer that fires once, do the rest in this order:
   1. Call `set_model` with one of the two rows below.
   2. Call `set_prompt` with the example's instructions.
   3. Do the example's own preparation.
   4. Play `start_audio.wav`.
   5. Start the working thread.
   6. Create `~/init_finish` (`std_srvs/srv/Empty`).
   7. Log `start` and the prompt.

The table gives the names in `large_models.config` whose values go into `set_model`:

| Kind | `model_type` | English: model, key, address | Chinese |
|---|---|---|---|
| text | `llm` | `llm_model`, `api_key`, `base_url` | the same names |
| picture | `vllm` | `vllm_model`, `vllm_api_key`, `vllm_base_url` | `stepfun_vllm_model`, `stepfun_api_key`, `stepfun_base_url` |

### Work on each answer

The callbacks only store what came. The thread looks every 10 ms:

1. If an answer is stored: do the example's work with it, send the words to speak, mark the work as finished, forget the answer.
2. If the work is finished **and** `play_finish` has come: forget both marks and call `/vocal_detect/enable_wakeup` with true.

### End of an example

The original examples simply end at Ctrl+C, without a stance. The three programs of this page print `shutdown` and leave the port of the voice unit to the operating system. So a robot that walks by a velocity walks on when only the example ends.
In yours call `exit()` of the voice unit in `vocal_detect`. In every example that walks send the stance as the last message, in the way described for [the examples that carry objects](example-programs-transport-repairs.md#the-stop-at-the-end).

### Reading the answer

A model does not always send clean JSON, so the example cuts the useful part out. If the text holds the word `action`, the part from the first `{` to the first `}` after it, both included, is read as a dictionary with the keys `action` (a list) and `response` (the words to say).
If the word `action` is not there, the whole text is spoken.

Because the end is the first `}`, no answer may hold a brace inside. Everything around the braces, such as three backquotes, is ignored.

Accept JSON, and also single quotation marks, which models like to send. For instance, try `json.loads` first, and `ast.literal_eval` if that fails. An action such as `move('kitchen')` is a text: take the name and the argument out with
a pattern, and act only on names that the example lists.

### Prompts in Chinese

With `ASR_LANGUAGE` `Chinese` each example sends a Chinese prompt with the same rules, the same names of functions and the same form of the answer. The names of places are then the Chinese ones, `response` is to be Chinese, and the lengths count Chinese characters. Names of colors and
objects stay English. Where a Chinese prompt asks for something else, above all other units for corners, the section of the example says so.

### When an answer cannot be used

The original has no time limits and catches almost nothing. An answer that cannot be read ends the working thread: the node stays, says nothing, and the wake word stays off. An empty answer is taken for no answer, with the same end.

An answer without `response` ends differently in each program. `llm_visual_patrol` and `llm_color_track` send an empty text, so the user hears `no_voice.wav` and the wake word comes back. `vllm_navigation` and the two carrying programs send nothing, so no `play_finish` comes and the robot stays deaf. In `llm_control_move` the working thread ends.

A rebuild speaks a short excuse if the answer is empty or unreadable. If only `response` is missing, it does the actions and switches listening on again without waiting for speech.

Give each wait a limit, too. The maker has none, so these are proposals of this spec and not values of the original:

| What | Proposed limit | Why |
|---|---|---|
| steps of one spoken walk | 1 to 20 | 0 means without end; 20 steps of 1 s are 20 s |
| wait for the arrival at a place | 660 s | the helper that walks there gives up after 600 s |
| wait for the end of a grip or a putting down | 300 s | the approach has no limit of its own |
| wait for a camera picture | 5 s | the camera sends several each second |
| a model's answer inside `agent_process` | 60 s | a slow service would hold the plan |
| a call of `set_llm_content` or `set_vllm_content` | 70 s | longer than the row above, so that the reply still comes |
| wait for `play_finish` | 60 s | a sentence of 40 words takes less |

How this is known: the examined robot's nine example programs, compared with one another.

## Check your copy

These tests show whether your three programs and your frame behave like the original. All but the last run without outside services: put stand-ins with the same calls in place of `speech.speech` and `speech.awake`. The rows that begin with "frame" test an example.

| Test | Expected |
|---|---|
| wake word, then `asr()` gives `go ahead` | in this order: true on `/vocal_detect/wakeup`; `wakeup.wav`; `dong.wav`; with the array the angle; `go ahead` on `/vocal_detect/asr_result`. A second wake word does nothing |
| then call `/vocal_detect/enable_wakeup` with true | the next wake word works |
| wake word, then `asr()` gives an empty text | `wakeup.wav`, `dong.wav`, `no_voice.wav`; no text; the wake word goes on working |
| call `/vocal_detect/set_mode` with 2 | `asr()` runs at once, without wake word and without `/vocal_detect/wakeup`; no angle; afterwards mode 1 |
| the array reports a direction for which `wakeup()` returns 0 | the original: nothing happens. If you leave this fault out, as advised below: the same as for any other direction |
| an empty text on `/vocal_detect/asr_result` | nothing on `/agent_process/result` |
| `record_chat` true, sentences `a` and `b`, then `get_chat` | message `a,b` |
| `get_chat` a second time | `a,b` again |
| `set_vllm_content` with an empty picture, after camera pictures 1, 2, 3 | the model gets picture 2 |
| the same once more, without a new picture | the model gets picture 3 |
| an empty text on `/tts_node/tts_text` | `no_voice.wav`, then one true on `/tts_node/play_finish` |
| frame: answer `Sure! {"action": [], "response": "ok"} bye` | `ok` is spoken; after `play_finish` one call of `enable_wakeup` with true |
| frame: answer `It is noon.` | the same with `It is noon.` |
| frame: answer `{"action": []}`, without `response` | your copy: one call of `enable_wakeup` with true. The original differs from program to program, see [above](#when-an-answer-cannot-be-used) |
| a stand-in that calls `enable_wakeup` with true as soon as the text of `asr_result` arrives, then a second wake word | your copy: the second wake word works. The original can miss it |
| the model's stand-in raises an error at one sentence, then answers the next | your copy: an empty text, then the answer on `/agent_process/result`. The original node ends at the first |
| with an account: `ros2 service call /agent_process/set_llm_content` with a model, key, address and the query `Say yes` | `success` true, a short answer in `message`, nothing on `/agent_process/result` |

How this is known: worked out from the code, not run.

## What a rebuild should not copy

The worst fault of the original is that the robot can stop listening for good:

<!-- BEGIN GENERATED problems page=rebuild/large-model-programs.md -->
### A spoken program can stop listening for good

- **Affects:** all programs of `large_models_examples` that take spoken orders
- **What you see:** After an empty or unreadable answer of the model, or a place that was not reached, the wake word has no effect any more.
- **Why:** `vocal_detect` switches itself off after each sentence, and only the example switches it on again, after its work. An error in the answer ends the example's working thread, and a failed walk is never reported.
- **What to do:** Call `/vocal_detect/enable_wakeup` with `data: true`, or start the example again.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/large_models/large_models/large_models/vocal_detect.py, function record; robot:/home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples/llm_visual_patrol.py, function process; robot:/home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples/navigation_controller.py, function goal_callback
<!-- END GENERATED -->

The smaller faults are explained in the sections above. Go through this list before you call your copy finished:

- In `agent_process`: one thread for everything, waiting without end for a camera picture, and no care for a service that fails.
- In `tts_node`: losing a text that arrives while another is spoken.
- `clear_chat` empties the collection but goes on collecting; it was meant to stop it.
- In `vocal_detect`: a direction of 0 degrees is no wake word. Test the result with `is not False`, because in Python 0 and `False` are equal.
- Also in `vocal_detect`: a damaged message from the array that ends the listening for good, and a text that goes out before listening is switched off.
- Sounds that are missing after an ordinary installation.

## What it must copy to stay compatible

The maker's examples run with your three programs only if these four things stay as they are:

- All names and types in the tables above, and that `vocal_detect` switches itself off after each sentence. The examples rely on it.
- `play_finish` after every text, also after an empty one.
- `init_finish` that appears only when the node is ready.
- Pictures given to the model in the order blue, green, red.

The maker's public code has more than the examined robot: a switch `ASR_MODE` for models that run on the robot, two more fields in `SetModel`, the volume 80 instead of 100, and the exchange for function calling. The last is on
[function calling](large-model-programs-functions-and-demonstrations.md). You need none of it to match the robot.

**Next:** [walking and seeing](large-model-programs-walking-and-seeing.md) for the first five examples, then [places and carrying](large-model-programs-places-and-carrying.md).

## Open questions

The gaps concern the outside services and the voice units, which were not connected. Until they are closed, take the listening times and the behavior on failure as inferred.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Asking the model:** with an account set up, switch the Wi-Fi off, say a sentence, and enter what `/agent_process` logs and whether the node is still there. By the public builds of `speech` it should be gone.
- TODO(robot-on): **Listening:** with a voice unit connected, enter how long `vocal_detect` listens when nobody speaks, and how long a pause ends a sentence. Expected are 3 s and 800 ms (English).

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code)): src/large_models/large_models/large_models/agent_process.py
- [WonderEcho Pro command words](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#Command%20Word%20Broadcast%20Protocol%20English%20Template.xlsx) ([details](../overview/references.md#maker-wonderecho-pro-command-words))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
