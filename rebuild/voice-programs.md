<!--
title: Voice programs
description: "How to write the programs that walk on spoken orders -- the two voice units, wake word, recognition, every text and beep, what each order makes the robot do, launch files."
part: rebuild
status: draft
order: 89
group: Examples, voice and large models
-->
# Voice programs

The voice programs let a person move the robot with eight fixed spoken orders, without the internet. They have two halves. A reader listens to a voice unit, a microphone device that you buy, and turns each order into one line of text. The walking part turns that text into a four-second walk, a turn or a dance, which the walking program and the servo program carry out. You write both halves; the robot walks, maps and sees without them. Two kinds of voice unit exist and each needs its own reader, but there is only one walking part. So remember that the exact text between the halves is what a copy must keep.

This page rests on the maker's package as it is on the examined robot, read completely. No voice unit was connected to that robot, so nothing here was seen working on it. A rebuild still cannot know which words a delivered WonderEcho Pro has been taught (the maker's published firmware files [have other numbers](voice-devices.md#make-its-firmware) than this program), nor which way the angle 0 of a mounted six-microphone array points.

Read first: [voice helpers](maker-libraries-voice-helpers.md) for the bytes of both units, and [ROS 2 basics](../api/ros2-basics.md) if nodes and topics are new to you. Programs that understand free sentences instead of fixed orders, but need the internet, follow on [speech and answers](large-model-programs.md).

<!-- BEGIN GENERATED hazards id=voice-device-moves-robot form=short -->
- HAZARD: If the maker's voice device is plugged in, every start of the robot also starts a program that walks on spoken words. ([full text](../api/using-display-and-controls.md#spoken-orders))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

The drawing shows two ways that meet in the walking part, `voice_control_move`. A robot uses only one of them, and the setting `MIC_TYPE` picks it. The array's way takes three programs, because the array hears only the wake word by itself. Not drawn are the short beeps that `voice_control` and `voice_control_move` ask of the board driver (`/ros_robot_controller`).

```mermaid
flowchart TB
  subgraph box [With the WonderEcho Pro]
    B[WonderEcho Pro] -->|5 bytes for<br/>each word| W[wonder_echo_pro_node]
  end
  subgraph array [With the six-microphone array]
    R[six-microphone array] -->|wake word,<br/>direction| A[awake_node]
    R -->|sound| V[voice_control]
    A -->|awake_flag| N[asr_node]
    V <-->|get_offline_result| N
  end
  W -->|voice_words| M[voice_control_move]
  N -->|voice_words| M
  A -->|angle| M
  M -->|velocity, stance| C[walking program]
  M -->|dance| S[servo program]
  M -->|spoken answer| L[loudspeaker]
```

## How it works

Every program here is a node, a running program with a name in ROS 2. Nodes send messages on topics, which are named channels, and ask each other for one answer through services.

Follow the order "go forward" with the WonderEcho Pro, a box with a microphone and a loudspeaker. First you say the wake word, the phrase that makes the unit listen: "hello hiwonder". The box recognizes it by itself and sends five bytes over its serial line. The reader, `wonder_echo_pro_node`, looks them up and publishes the text for "wake word heard" on the topic `/asr_node/voice_words`. `voice_control_move` answers with a sound file, "I'm here".

Now you say "go forward". The box sends five other bytes, and the reader publishes `go forward`. `voice_control_move` plays an answer and publishes one velocity, 0.05 m/s ahead. The walking program (`/controller`) walks at that velocity until it is told to stop. So `voice_control_move` lets 4 s pass and then asks for the standard stance, the robot's default standing pose. The stance ends the walk.

With the array the recognition happens on the computer. `awake_node` reports the wake word and the direction of the voice. `asr_node` then asks `voice_control` to listen. That program beeps, waits a second, records, and hands the sound to a closed library of the company iFLYTEK. The library knows only the phrases of one grammar file. The phrase comes back to `asr_node`, which publishes it, and the rest is the same.

This has three consequences. The walk ends only because `voice_control_move` remembers to end it, so a walk goes on if that program stops first. Only one order counts at a time, and one that arrives during the answer to another order or during a dance is lost. And "come here" needs the direction, which only the array gives. With the WonderEcho Pro this order breaks the program; the hazard is under [turning to the voice](#turning-to-the-voice).

How this is known: Hiwonder's code on the robot, not tried. The words "I'm here" are from the maker's [manual](../overview/references.md#maker-manual-chapter-9) section 9.4.4.

## What you need

These programs do little themselves: other parts do the hearing, the recognition and the walking. Have these parts first. You buy the voice unit; the last column says where each other part comes from or how to make it.

| Part | Used for | Where |
|---|---|---|
| a voice unit, reachable as `/dev/ring_mic` | hearing | [voice devices](voice-devices.md) |
| the walking program with `/controller/set_pose_1`, `/controller/cmd_vel`, `/controller/traveling` | walking | [walking program](walking-program.md) |
| `ControllerClient` of the package `controller` | sending the stance | [walking program](walking-program.md) |
| `ActionGroupController`, the file `twist.d6a` in `/home/ubuntu/software/actionset_editor/ActionGroups` | the dance | [stored motion files](stored-motion-files.md) |
| `speech.awake`, `xf_mic_asr_offline.voice_play` | the box's bytes, spoken answers | [voice helpers](maker-libraries-voice-helpers.md) |
| `xf_mic_asr_offline_msgs` | two service types | [interface definitions](interface-definitions.md#voice-module-xf_mic_asr_offline_msgs) |
| pySerial 3.5; ALSA's library with its header files | serial port; recording in C++ | Python and Ubuntu packages |
| for the array: `liboffline_record_lib.so`, `libmsc.so`, `common.jet`, an application number of your own | recognition | [software without source](software-without-source.md#spoken-commands-without-the-network) |

Three environment variables steer the programs. A program or launch file that misses its variable ends with a KeyError:

| Variable | Chooses | Values |
|---|---|---|
| `MIC_TYPE` | the voice unit | exactly `xf` means the array; every other word means the WonderEcho Pro |
| `ASR_LANGUAGE` | the language of the texts and answers | exactly `Chinese` means Chinese; every other word means English |
| `need_compile` | where two of the [launch files](#launch-files) find the files they include | `True` or another word |

The examined robot has `xf` and `English`, although its kit holds the WonderEcho Pro. By the code no spoken order is then obeyed, and no error message says so; see [known limits of the voice units](../hardware/sound.md#known-limits).

How this is known: the import lines, launch files and settings on the examined robot.

## The package and its files

All the programs of this page live in one ROS 2 package, `xf_mic_asr_offline`. It has the build type `ament_cmake` and holds one C++ program, four Python programs and one Python module. Its folder in the workspace is `src/xf_mic_asr_offline`. The table says what the build does with each item:

| Item | What the build must do with it |
|---|---|
| `voice_control`, from one C++ file | link with `offline_record_lib`, `asound`, `pthread`, `rt`, `dl`; install to `lib/xf_mic_asr_offline` |
| `awake_node.py`, `asr_node.py`, `wonder_echo_pro_node.py`, `voice_control_move.py`, in `scripts` | install as programs, with their endings, to the same folder |
| the Python package `xf_mic_asr_offline` with `voice_play` | install as a Python package |
| the folders `launch`, `config`, `feedback_voice` | install to `share/xf_mic_asr_offline` |
| `lib/arm64` with the two libraries | used for linking only; not installed |

Declare more in `package.xml` than the original does. It names only `rclcpp`, `rclpy`, `ros_robot_controller_msgs` and `xf_mic_asr_offline_msgs`. The C++ program also uses `std_msgs`, which the build finds only because `ros_robot_controller_msgs` brings it along (inferred). At run time the Python programs also need `std_srvs`, `geometry_msgs`, `controller`, `servo_controller`, `servo_controller_msgs` and the Python package `speech`. Some imports of the original do nothing: `voice_control_move.py` imports `sdk`, `sensor_msgs` and NumPy, and `asr_node.py` imports `voice_play`, without using them.

Keep the source folder on the robot. The programs do not use the installed copies of `config` and `feedback_voice`, because their paths lead into `/home/ubuntu/ros2_ws/src/xf_mic_asr_offline`. That folder also needs a folder `audio` that can be written to; without it `voice_control` ends at the first order.

The build does not install the two libraries, so put them where the system looks for libraries. The maker's [microphone lesson](../overview/references.md#maker-ring-microphone-lesson) section 4.5 copies them to `/usr/lib` on a PC. Do the same in the container with the files of `lib/arm64` (not tried on the robot). Where the examined robot finds them was not read. `LD_LIBRARY_PATH` there names no folder that holds them, and the search path written into the wrapper library leads to a folder of its first maker.

Leave out what no program reads: `tmp` (a file `system.tar`, its checksum, two recordings) and `lib/x64`. The folder `config/msc/res/asr/GrmBuilld` must exist, but its content is made anew at each start. The rule file `xf_mic.rules` in this package is not the one in use; that one is on [helper scripts](helper-scripts.md).

How this is known: the package's build files, scripts and header files on the robot, and its list of files of 2026-12-29. That the lesson's step is needed on the robot too is inferred.

## Interfaces

The programs of the package know each other only by the names and texts of this section, so copy them to the letter.

### Topics, services and parameters of the package

Everything these programs offer to others stands in the next three tables. All of it exists only with a voice unit connected. The two readers share the node name `/asr_node`, so the walking part need not know which one runs. The first table answers what you can listen to. The delivery is reliable and volatile everywhere, with a queue of 1, but of 10 for `/voice_control/voice_words`:

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,type,node,meaning where=page:rebuild/voice-programs.md -->
| Topic | Type | Node | Meaning |
|---|---|---|---|
| /awake_node/awake_flag | std_msgs/msg/Bool | /awake_node | True each time the six-microphone array reports the wake word; false is never sent. |
| /awake_node/angle | std_msgs/msg/Int32 | /awake_node | Direction of the voice in degrees, 0 to 359, sent once directly after each awake_flag; 90 is ahead and larger numbers lie to the right. |
| /asr_node/voice_words | std_msgs/msg/String | /asr_node | The recognized order as text, for example go forward, or a report such as wake word heard or fallen asleep. |
| /voice_control/voice_words | std_msgs/msg/String | /voice_control | The same recognized order, sent by the recognizer itself before it answers the request. |

- **/awake_node/angle:** That 90 is ahead follows from what /voice_control_move does with the number; no array was tried.
- **/asr_node/voice_words:** Two programs with the same node name publish it, one for each voice unit; only one of them runs. The exact texts are in the section on what the words look like.
- **/voice_control/voice_words:** None of the maker programs listens to it.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

The services are of two kinds. Those named `init_finish` do nothing; the other programs only look whether they exist, to learn that a program is ready. The others give the array or the recognizer something to do:

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect,reply,on_failure where=page:rebuild/voice-programs.md -->
| Service | Type | Effect | Reply | On failure |
|---|---|---|---|---|
| /awake_node/init_finish | std_srvs/srv/Trigger | None; its presence says that the array is open and, if asked for, set up. | `success` true. | none known |
| /awake_node/set_mic_type | xf_mic_asr_offline_msgs/srv/SetString | Tells the array which kind of microphones it has: mic4, mic6 or mic6_circle. | `success` always false; `message` holds the part of the answer of the array from code on, or the word False. | No reply comes if the array does not answer, and the node then answers no other request either. |
| /awake_node/get_setting | std_srvs/srv/Trigger | Asks the array for its version. | `success` always false; `message` holds the part of the answer of the array from code on, or the word False. | No reply comes if the array does not answer, and the node then answers no other request either. |
| /awake_node/set_wakeup_word | xf_mic_asr_offline_msgs/srv/SetString | Writes a new wake word into the array. | `success` false and an empty `message`, also when it worked; it comes 30 s after the command was sent. | No reply comes if the array does not answer, and the node then answers no other request either. |
| /voice_control/get_offline_result | xf_mic_asr_offline_msgs/srv/GetOfflineResult | Beeps, waits 1 s, listens once and recognizes one phrase of the grammar. | `result` ok and the phrase in `text`, or fail with a reason and a blank as `text`; it comes when the listening is over. | All texts are empty if the recognizer cannot be started. If the sound device cannot be opened the program ends and no reply comes. |
| /asr_node/init_finish | std_srvs/srv/Trigger | None; its presence says that spoken orders are listened for. | `success` true with the six-microphone array, false with the WonderEcho Pro. | none known |
| /voice_control_move/init_finish | std_srvs/srv/Trigger | None; its presence says that the program is ready. | `success` true. | none known |

- **/awake_node/set_mic_type:** The node reads the port in a second thread at the same time, which can take the answer away. Set the array up at the start of the program instead.
- **/awake_node/set_wakeup_word:** The start at power-on writes the word of the launch file again.
- **/voice_control/get_offline_result:** A request with offline_recognise_start 0 is answered at once with empty texts.
- **/asr_node/init_finish:** Callers look only whether the service is there.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

Parameters are values that a program is given at its start. "Default in code" holds when nothing is given; "Value as shipped" is what the maker's [launch files](#launch-files) give. `voice_control` also takes the text `appid`, at most 17 characters. It is your own application number from iFLYTEK, you hand it over at every start, and the speech model `common.jet` must be the file made for the same number. In the table `seconds_per_order` and `delay` are in seconds:

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=node,name,type,default_in_code,shipped_value,effect where=page:rebuild/voice-programs.md -->
| Node | Parameter | Type | Default in code | Value as shipped | Effect |
|---|---|---|---|---|---|
| /awake_node | mic_type | string | mic6_circle | mic6_circle | The kind of microphones named to the array when enable_setting is true. |
| /awake_node | port | string | /dev/ring_mic | /dev/ring_mic | The serial port of the array. |
| /awake_node | enable_setting | bool | false | false | If true, the program sets the kind of microphones and the wake word in the array at its start, which takes more than 30 s. |
| /awake_node | awake_word | string | xiao3 huan4 xiao3 huan4 | hello hi wonder | The wake word written into the array when enable_setting is true. |
| /asr_node | confidence | integer | 18 | 18 | With the six-microphone array: how sure the recognition must be before an order counts. |
| /asr_node | seconds_per_order | integer | 3 | 15 | With the six-microphone array: how long the program listens for one order at most. |
| /asr_node | port | string | /dev/ring_mic | /dev/ring_mic | With the WonderEcho Pro: its serial port. |
| /voice_control | source_path | string | (empty text) | /home/ubuntu/ros2_ws/src/xf_mic_asr_offline | The folder that holds the folders config and audio. |
| /voice_control_move | move | bool | false | true | If true, the program takes the standard stance once at its start. From the first word on it acts as if it were true. |
| /voice_control_move | delay | integer | 0 | 0 | A wait after the voice unit is ready and before the program obeys. |

- **/awake_node:** The start at power-on, startup_test.launch.py, sets enable_setting to true.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

The walking part listens to two topics and sends on four that belong to other programs. All six are reliable and volatile, the defaults of ROS 2, with a queue of 1:

| Name | Type | Direction |
|---|---|---|
| `/asr_node/voice_words` | `std_msgs/msg/String` | listens |
| `/awake_node/angle` | `std_msgs/msg/Int32` | listens |
| `/controller/cmd_vel` | `geometry_msgs/msg/Twist` | sends |
| `/controller/traveling`, through the helper node `/controller_client` | `kinematics_msgs/msg/Traveling` | sends |
| `/servo_controller` | `servo_controller_msgs/msg/ServosPosition` | sends, for the dance |
| `/ros_robot_controller/set_buzzer` | `ros_robot_controller_msgs/msg/BuzzerState` | sends |

`voice_control` also sends to `/ros_robot_controller/set_buzzer`, with a queue of 10.

### What the words look like

The text on `/asr_node/voice_words` is the seam between the two halves, and the walking part compares it letter by letter. An order is the bare phrase, in lower case, with one blank between words and no prefix.

The WonderEcho Pro sends the packet `AA 55 00 nn FB` for an order (all bytes on this page are hexadecimal). Its fourth byte `nn` chooses the text:

| `nn` | English text | Chinese text |
|---|---|---|
| `01` | `go forward` | `\u524d\u8fdb` |
| `02` | `go backward` | `\u540e\u9000` |
| `03` | `turn left` | `\u5de6\u8f6c` |
| `04` | `turn right` | `\u53f3\u8f6c` |
| `05` | `move left` | `\u5de6\u5e73\u79fb` |
| `06` | `move right` | `\u53f3\u5e73\u79fb` |
| `07` | `dance` | `\u8df3\u4e2a\u821e\u5427` |
| `08` | `come here` | `\u8fc7\u6765` |

This page writes Chinese characters as `\u` and their number, as Python and JSON do. The real message holds the characters in UTF-8. The box's reader sends these texts exactly. The array's reader passes on what the recognizer heard, and a phrase that the grammar builds from parts may then hold blanks between them, in Chinese too. So a listener of your own should take the blanks out of a Chinese text before it compares, as the walking part does.

Four more texts are no orders but reports. They mix Chinese and English, are the same in both languages, and have no blank before the bracket:

| Report | Exact text | Sent by |
|---|---|---|
| wake word heard | `\u5524\u9192\u6210\u529f(wake-up-success)` | both readers |
| fallen asleep | `\u4f11\u7720(Sleep)` | both readers |
| fifth failure in a row | `\u5931\u8d25` `5` `\u6b21(Fail-5-times)`, without the gaps | the array's `asr_node` |
| tenth failure in a row | `\u5931\u8d25` `10` `\u6b21(Fail-10-times)`, without the gaps | the array's `asr_node` |

How this is known: Hiwonder's code of all five programs on the robot (`wonder_echo_pro_node.py`, `awake_node.py`, `asr_node.py`, `voice_control_move.py`, `voice_control.cpp`), not tried.

## Reader for the WonderEcho Pro: `wonder_echo_pro_node.py`

The first reader is the simplest program of the package, because the box recognizes the words by itself: the program only turns five bytes into a text. Its node name is `asr_node`. At the start it does this:

1. Start ROS and the node. Read the parameter `port`.
2. Open the port with `speech.awake.WonderEchoPro`. If the port is not there, the program ends with pySerial's error.
3. Read `ASR_LANGUAGE`, make the publisher, start the reading thread, then offer `/asr_node/init_finish`.

The reading thread repeats this for as long as the program runs:

1. Throw away everything that has arrived.
2. Read up to five bytes, waiting at most 20 ms.
3. If nothing came, sleep 20 ms and begin again.
4. Write the bytes as lower-case hexadecimal without blanks and look them up: `aa550300fb` is the wake word, `aa550200fb` falling asleep, `aa550001fb` to `aa550008fb` the table above in the language chosen.
5. Publish the text that was found. If nothing was found, publish the hexadecimal text itself, for example `aa550009fb`, or `aa55` when only two bytes came. Five bytes that do not end in `FB` are treated the same way.

If the port goes away while the program runs, the reading thread ends with pySerial's error. The node and its service stay, but no word is published any more. In yours log the error and end the program, or open the port again; nothing else depends on which.

Because of step 1 a packet can be lost; [what a rebuild should not copy](#what-a-rebuild-should-not-copy) tells how to do better. Nothing is sent back to the box. The box decides by itself how long it listens after the wake word and when it falls asleep.

How this is known: Hiwonder's code on the robot. The public copy differs only in printing each packet to the screen.

## Reader for the array, first half: `awake_node.py`

With the array the reader's work is split over three programs. The first, `awake_node`, owns the array's serial port and reports the wake word and its direction. It does not see the order itself.

It holds its own copy of the class `CircleMic`, which speaks the protocol under [the six-microphone array](maker-libraries-voice-helpers.md#the-six-microphone-array-circlemic). The methods named below are described there. Two things differ from that page: the threshold sent with the wake word is the text `"500"`, not `"400"`, and hearing is an endless loop instead of a call.

At the start:

1. Start ROS and the node, read the four parameters, offer the services `set_mic_type`, `get_setting` and `set_wakeup_word`, and make the two publishers. No service is answered before step 5.
2. Open the port: 115200 bits per second, 8 data bits, no parity, 1 stop bit, RTS and DTR off, read timeout 0.02 s.
3. If `enable_setting` is true, call `switch_mic(mic_type)`, then `set_wakeup_word(awake_word)`. The second waits until 30 s after its command went out. **If the array does not answer, this step never ends.**
4. Start the listening thread, then offer `/awake_node/init_finish`. Its presence tells `asr_node` that the setting is over.
5. Answer requests until the program ends. At the end close the port and wait 1 s.

The listening thread repeats this without end:

1. Read one byte, waiting at most 20 ms. If it is `A5`, read the next, which must be `01`, and the next, which must be `04`. If one does not fit, go to step 5.
2. Read four bytes, of which the first two are the length n, low byte first. Then read n + 1 bytes, the content and its checksum. The checksum is not tested.
3. If the content holds the word `content`, take the text from `{"content` to `aiui_event"}` and read `content.info.ivw.angle` in it, in degrees. A real array sends it as `80.0`; cut it to the whole number a. The [whole report](voice-devices.md#read-the-wake-word-and-its-direction) is known from a picture of the maker's.
4. Publish true on `/awake_node/awake_flag`, and directly after it the published angle p on `/awake_node/angle`.
5. Sleep 20 ms.

The published angle is p = 600 - a, less 360 if that is 360 or more; so p = (240 - a) mod 360. A frame that breaks off before both bytes of its length, a report without an angle, or a lost port ends the listening thread with an error, and the node runs on deaf. In yours skip such a frame, and treat a lost port as in the box's reader. Since the walking part takes p = 90 as ahead and greater p as right, the array must be mounted so that it reports a = 150 for a speaker in front.

The three setting services send to the array on the port that the listening thread also reads. So the thread can swallow the array's answer, and then the service, and with it every other service of the node, waits without end. In yours let one thread read the port and hand frames to whoever waits for them.

How this is known: Hiwonder's code on the robot, equal to the public copy by checksum, not tried. The form of the angle is from a picture in the maker's [microphone lesson](../overview/references.md#maker-ring-microphone-lesson) page 29.

## Reader for the array, second half: `asr_node.py`

The second program of the array's way, also named `asr_node`, stands between the other two: after a wake word from `awake_node` it asks `voice_control` for an order until one is understood. It remembers two things: whether the robot is awake (at first no) and the number of failures in a row (at first 0).

At the start it waits, without a time limit, for `/voice_control/get_offline_result` and then for `/awake_node/init_finish`. Then it starts a timer of 0.1 s and offers `/asr_node/init_finish`. The timer's work waits for the answer of `voice_control`, and messages must still be received meanwhile. So the node runs in an executor (the ROS object that calls a node's functions) with several threads, and the timer has a callback group of its own, which lets it run beside the other functions.

On each `/awake_node/awake_flag`: set failures to 0, set awake to the value received, and publish the report "wake word heard".

On each timer tick, if awake:

1. Call `/voice_control/get_offline_result` with `offline_recognise_start` 1, `confidence_threshold` = parameter `confidence`, `time_per_order` = parameter `seconds_per_order`. All three are fields of 8 bits with a sign, so a parameter above 127 ends the program. Wait for the answer without a time limit, looking every 10 ms.
2. Act by the answer:

| Answer | Action |
|---|---|
| `text` is the report "fallen asleep" | awake = no, failures = 0; nothing is published. The grammar has no such phrase, so this does not occur |
| `result` is `ok` | awake = no, failures = 0; publish `text` |
| `result` is `fail` | add 1 to the failures. At 5 publish the report of the fifth failure, at 10 that of the tenth. At 15 publish "fallen asleep", awake = no, failures = 0 |
| anything else, as when the recognizer could not start | nothing; the next tick asks again |

So **each order needs its own wake word**, although the walking part prints that none is needed for 15 seconds. After a wake word without an order the robot listens up to 15 times, with a beep before each. With the shipped 15 s for each try that can take four minutes.

A second wake word while a request is under way sets the failures to 0 and is reported, but it brings no request of its own: if the running one succeeds, the robot sleeps again. The answer to the wake word overlaps with the listening. The walking part plays it for 1.66 s in English, while `voice_control` beeps at once and records about 1 s after the wake word. So the end of "I'm here" can be in the recording (inferred). Say the order after the answer has ended.

How this is known: Hiwonder's code on the robot, equal to the public copy by checksum. The four minutes are worked out: 15 times 1 s, up to 15 s, and 1 s.

## The recognizer: `voice_control`

The third program of the array's way turns sound into a phrase. `voice_control` is the only C++ program of the package. When `asr_node` asks, it records one order and has it recognized by two libraries: iFLYTEK's `libmsc.so` and a thin wrapper around it, `liboffline_record_lib.so`. The functions and variables named below belong to the wrapper. What they do, call by call, is on [software without source](software-without-source.md#spoken-commands-without-the-network); here is the program itself.

At the start:

1. Read the text parameters `source_path`, empty by default, and `appid`, your own application number.
2. Build the paths from `source_path`: the speech model `config/msc/res/asr/common.jet`, written with `fo|` before it; the folder `config/msc/res/asr/GrmBuilld` (spelled so) for the built grammar; the grammar `config/call.bnf`; the recording `audio/vvui_deno.pcm`.
3. Make the two publishers and offer the service. Other programs see it from now on, but it is not answered before step 5.
4. Log in and build the grammar with `initial_asr_paramers(model, folder, grammar, "contact")`. If that fails, print the reason and go on. The service stays, but no order is then recognized.
5. Start the thread that watches the time, and answer requests, one at a time.

For each request with `offline_recognise_start` not 0:

1. Set `whether_finised` to 0, because the library never does it, and a 1 left from the last order would stop this one at its first piece. Then begin a recognition with `create_asr_engine`. If it does not return 0, answer at once with all three texts of the reply empty.
2. Send a beep: 3000 Hz, on 0.05 s, off 0.01 s, once. Wait 1 s.
3. Open the recording file for adding, then the sound device `hw:CARD=XFMDPV0018,DEV=0` for recording: interleaved, 16-bit samples with the low byte first, one channel. If either cannot be opened, or the device refuses a setting, the program **ends** with code 1. It sets no period and no buffer size, so ALSA chooses them. Ask for a buffer of 0.5 s in yours (a proposal), because an overrun ends the recording.
4. Read pieces of 512 samples, 1024 bytes. Add each to the file and hand it to `demo_xf_mic` with the state 1 for the first piece and 2 for all later ones.
5. Stop when `whether_finised` is 1. The library sets it when it has heard the end of the phrase, a pause of 0.9 s. The watching thread sets it when more than `time_per_order` seconds have passed since the first piece. Set it back to 0 once you have seen the 1. Also stop on a read error or a short piece.
6. Close the device and the file. Judge the answer in `whole_result`, by the rules below.
7. End the recognition with `delete_asr_engine`, wait 1 s, and send the reply.

The answer of step 6 is a text in XML. Its length and the confidence in it, a number from 0 to 100, decide the reply:

| Case | `result` | `fail_reason` | `text` |
|---|---|---|---|
| answer longer than 250 bytes, and its confidence at or above `confidence_threshold` | `ok` | empty | the phrase, each vertical bar replaced by a blank; also published on `/voice_control/voice_words` |
| confidence lower, or answer of 250 bytes or fewer (its confidence counts as 0) | `fail` | `low_confidence error or 11212_license_expired_error` | one blank |
| no answer at all since the last request | `fail` | `no_valid_sound error` | one blank |

The first `<focus>` and the first `<confidence>` of the answer count. An answer above 250 bytes without them ends the original with a memory fault; answer `fail` in yours. With a threshold of 0 even a short answer counts as `ok`, with one blank as its text, so keep the threshold at 1 or more.

"No answer at all" does not mean NULL or an empty text. The original tests whether `whole_result` still points to the program's own empty text of the last request; [the wrapper](software-without-source.md#spoken-commands-without-the-network) explains it. So silence in the first request after the start gives the reason `low_confidence ...`, and later silence normally `no_valid_sound error`. No program reads the reason. In yours treat an empty text, a blank and NULL alike as no answer.

The reply has only these three texts, `result`, `fail_reason` and `text`. Rely on `result` only. The code 11212 is iFLYTEK's number for a trial that has run out. By the maker's [manual](../overview/references.md#maker-manual-chapter-9) section 9.3.1 a free one lasts 90 days.

The recording file keeps everything that was recorded, one order after the other, as raw samples. Before each piece is added, the program looks at its size. When it is larger than 10240000 bytes, 320 s of sound, it is deleted at once, the rest of that order's sound is lost, and the next order begins a new file. No program reads it, so a rebuild can leave it out.

The time counts only while recording, and exactly, not in whole seconds. It is over when the clock has gone more than `time_per_order` seconds beyond the first piece; the recording then ends with the piece under way. The original takes the computer's date and time for this; use a clock that only runs forward. If the time runs out while you speak, the phrase is lost, because the answer is judged before the library is asked for its last word.

### The sampling rate

Ask the sound device for 16000 samples a second, because the recognizer takes the sound at that rate. The original does not ask for it: by a slip it asks for the rate nearest to 0, so it gets the lowest that the device offers. That works only if the array offers 16000 and nothing lower. It most likely does, because a picture in the maker's [microphone lesson](../overview/references.md#maker-ring-microphone-lesson) page 54 shows `voice_control` recognize a phrase with the confidence 96 (inferred). If your device refuses 16000, record at a rate that it offers and convert the sound.

### The grammar `call.bnf`

What the recognizer can hear is fixed by one text file: it knows only the phrases in it. The file is read at each start of `voice_control`, so a changed phrase works after a restart. The file is UTF-8 with a byte order mark and has 66 phrases, 33 in each language, all allowed at any time. The full list, with the rules of the form, is under [grammar of the spoken commands](file-formats.md#grammar-of-the-spoken-commands). A file for the eight orders alone, made for this page in the same form, is enough for walking:

```
#BNF+IAT 1.0 UTF-8;
!grammar call;
!start <order>;
<order>:<walk>|<other>;
<walk>:go (forward|backward)|turn (left|right)|move (left|right);
<other>:dance|come here;
```

This file was not tried with the library. For Chinese add the texts of [the number table](#what-the-words-look-like). The original also takes `stop`, which no program obeys, and phrases for navigation, colors, sorting and gripping, for which this robot has no listener.

How this is known: Hiwonder's code of `voice_control` with its header files and the grammar on the robot, restated. The wrapper library was read in its public files, the texts and the machine code for the Jetson and for PCs.

## The walking part: `voice_control_move.py`

Both ways end here. This program is the same for both voice units: it takes the text and makes the robot move. It works in two threads. One receives messages; the other, the obeying thread, carries out orders and ends walks.

### Start

Much of the start is waiting, first for the walking program and then for a reader:

1. Start ROS and the node, read the parameter `move` (false by default) and the variable `ASR_LANGUAGE`.
2. Make the helper node `controller_client` in the same process and wait, without a time limit, for `/controller/set_pose_1`. It shows that the walking program is ready; it is never called.
3. Make the publishers and the two subscriptions.
4. Wait, without a time limit, for `/asr_node/init_finish`. With the array this takes more than 30 s if its wake word is written anew.
5. Read the parameter `delay` and wait that many seconds.
6. Remember: no order, no angle, end of walk = now, stance owed. Start the obeying thread.
7. Offer `/voice_control_move/init_finish`, play the answer `running`, print that the program is ready.

Only when that answer has ended does the program begin to receive messages and to answer its service. The subscriptions exist since step 3 and hold one message each, so of the words that came during steps 4 to 7 the newest is obeyed then, and the older ones are lost. In yours you may receive from step 6 on; nothing depends on it. If `move` is true, the obeying thread sends the stance once right after its start. The program does not use the lidar, although the maker's public launch file starts it.

### On each message

The receiving thread only notes what has come and gives a short sign. It never moves the robot itself:

- **`/awake_node/angle`:** remember the number.
- **`/asr_node/voice_words`:** with Chinese, take out all blanks. Remember the text as the waiting order; a newer one replaces an older one. If it is the report "wake word heard", play `awake`. If it is "fallen asleep", beep: 1000 Hz, on 0.1 s, off 0.01 s, once. The two reports of failures play nothing.

### The obeying thread

This thread is the one that moves the robot. It repeats three steps without end:

1. If an order waits, obey it, as described below.
2. If none waits, sleep 10 ms.
3. In both cases, look whether a walk must end. If the end of the walk has passed, the stance is owed and `move` is true, publish one stance on `/controller/traveling` and note that it is no longer owed.

To obey an order, set `move` to true and take a velocity of zero in all parts. Then act by the text:

| Order | Answer played | Velocity | Walks for |
|---|---|---|---|
| `go forward` | `go` | linear.x = 0.05 m/s | 4 s |
| `go backward` | `back` | linear.x = -0.05 m/s | 4 s |
| `turn left` | `turn_left` | angular.z = 0.3 rad/s | 4 s |
| `turn right` | `turn_right` | angular.z = -0.3 rad/s | 4 s |
| `move left` | `move_left` | linear.y = 0.05 m/s | 4 s |
| `move right` | `move_right` | linear.y = -0.05 m/s | 4 s |
| `dance` | `dance` | zero; before it the stored motion `twist` is played to its end, about 13 s | end of walk unchanged |
| `come here` | `come` | see [below](#turning-to-the-voice) | see below |
| any other text, also the reports | none | zero | end of walk unchanged |

The sequence matters. The answer is played first. Then the end of the walk is set to now plus the time in the table. Then the waiting order is forgotten and the stance is owed again. Last the velocity is published, once.

The eight Chinese texts of [the number table](#what-the-words-look-like) do the same as the English ones, whatever `ASR_LANGUAGE` says. But with `Chinese` the blanks are gone, so of the English orders only `dance` is still obeyed; `goforward` counts as any other text.

The stance of step 3 is a message with gait -2, stride 30, height 15, direction 0, rotation 0, time 1, steps 0, `relative_height` false and `interrupt` true. With `ControllerClient` that is `traveling(gait=-2, time=1, steps=0)`; the dance is `run_action('twist')`. The gait number -2 asks for a [stance instead of a walk](walking-program-commands.md#take-a-stance): the walking program takes `DEFAULT_POSE` in 1 s.

From these steps follows what happens to an order that comes at a bad moment:

| Moment | What happens to the new order |
|---|---|
| during a walk | its answer is played while the old walk goes on, even past its 4 s; then its velocity replaces the old one and the 4 s begin anew |
| during a walk, `dance` | the robot goes on walking during the answer and the dance, so two programs move the legs at once. Do not say it then. In a rebuild play the answer, send the stance, wait the 1 s that it takes, and then dance. When no walk is under way, dance right after the answer, as the original does |
| while the answer to an order, or the dance, is played | it is lost |
| while the answer to the wake word is played | it waits, and is obeyed when that answer has ended; of several only the newest |
| during a walk, a text that is no order | the robot steps in place until the old 4 s are over, then takes the stance |

These rows rest on one property of `speech.play_audio`, which plays the answers: it [returns only when the sound has ended](speech-package.md#sound-files-and-volume) (inferred for the robot's own build). So the robot begins to walk when the answer ends.

**Never let a stance follow a velocity at once.** The two travel on different topics. If the walking program finds both waiting, it takes the stance first, and the velocity after it can start a walk without end. (The walk is still stopped if both arrive within one round of the walking program's 20 ms loop, so this is rare; inferred.) The original risks it after a dance, after a text that is no order, and after "come here" at 90 degrees. In yours send only the stance after a dance, and also in place of a turn shorter than 0.1 s, a proposal that leaves out less than 2 degrees.

### Turning to the voice

One order needs more than its text. "Come here" turns the robot until it should face the speaker; it does not walk there. With p the last angle received, in degrees, and t the time of the turn:

- If 90 < p < 270, turn right: angular.z = -0.3 rad/s, for t = (p - 90) x pi / 180 / 0.3 seconds.
- Otherwise turn left: angular.z = 0.3 rad/s, for t = d x pi / 180 / 0.3 seconds, where d = 90 - p if p is 90 or less, and d = 450 - p if p is 270 or more.

That is the shorter way round. There is no dead zone, so the original sends the velocity however small the angle is; at p = 90 the stance follows at once, which a copy [should not do](#the-obeying-thread). After a left turn the original stores d in place of p, so a second "come here" without a new wake word would take it for an angle. Do not copy that.

With the WonderEcho Pro no angle ever comes, and the original does not test for that:

<!-- BEGIN GENERATED hazards id=spoken-walk-loses-its-stop -->
- HAZARD: **A spoken walk can lose its stop.** Do not say "come here" to a robot with the WonderEcho Pro, and do not end the program `voice_control_move.py` while the robot walks on a spoken order. The WonderEcho Pro reports no direction. The order "come here" needs one, so the part of the program that obeys and stops ends with an error, while the program itself seems to run on. A walk begun less than 4 seconds before is then never stopped, and later orders do nothing. Ending the program during a walk has the same effect, because it sends no stop. Use the other seven orders, and wait for the end of a walk before you end the program. To recover: End the voice programs, then publish a `Traveling` message on `/controller/traveling` with `gait` -2 and `time` 1.0. Then start the voice programs again. Read from the code; not tried. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

### End and failure

The program catches no errors of its own, so the hazard above also holds when you end it: Ctrl+C sends no stance, and a walk that is under way goes on. While an answer is played, the program may not notice Ctrl+C at all, because the public build of the sound player [holds that signal back](speech-package.md#sound-files-and-volume). Missing files do less harm. Without `twist.d6a` it prints a line and skips the dance. Without a sound file it prints a line and obeys the order.

How this is known: Hiwonder's code on the robot, not tried. The public copy of the program does the same. That `play_audio` waits was read from the public builds of that library and is inferred for the robot's.

## Spoken answers

Before it moves, the walking part tells the person what it understood. These answers are sound files in `feedback_voice` for Chinese and `feedback_voice/english` for every other language, played at 80 percent volume by [voice_play](maker-libraries-voice-helpers.md#spoken-answers-voice_play). All are WAV files with one channel and 16 bits. Record your own: the program needs only the names, and the wording is free. A short sentence that repeats the order does. The length matters only because the walk begins after the answer. The package itself uses ten names:

| File | Length in English | Length in Chinese | When |
|---|---|---|---|
| `running.wav` | 1.70 s | 1.27 s | ready |
| `awake.wav` | 1.66 s | 0.91 s | wake word heard; "I'm here" by the manual |
| `go.wav` | 2.69 s | 2.02 s | "Okay, starting to move forward" by the manual |
| `back.wav` | 2.83 s | 2.04 s | going backward |
| `turn_left.wav`, `turn_right.wav` | 2.71 s, 2.66 s | 2.04 s, 2.04 s | turning |
| `move_left.wav`, `move_right.wav` | 2.25 s, 2.54 s | 2.22 s, 2.19 s | stepping aside |
| `dance.wav` | 2.20 s | 1.93 s | before the dance |
| `come.wav` | 1.80 s | 0.86 s | before the turn to the voice |

The Chinese files have 16000 samples a second. The English ones have 24000, except `dance`, `move_left` and `move_right` with 16000. The other files of the two folders belong to orders for which this robot has no listener, or to the examples that ask for `mission_completed` and `find_target`. What the maker's other answers say was not written down.

The sound goes to the default device of the container's sound system. The WonderEcho Pro has a loudspeaker. The array has none, so it needs a USB sound card with a small loudspeaker beside it; see [voice devices](voice-devices.md#sound-and-place-of-the-array). Without any USB sound card there is no answer and no wait. Setting the volume then [raises an error](speech-package.md#sound-files-and-volume), `voice_play` prints it and skips the sound, and the walk begins at once.

How this is known: the maker's public files, whose sizes equal those on the robot; what two of them say from the [manual](../overview/references.md#maker-manual-chapter-9) section 9.4.4.

## Launch files

Launch files, small Python files that start several ROS programs together, join the parts. One starts a reader. The two others add the walking part, one for the robot's start at power-on and one for starting by hand. All programs print to the screen, keep their own node names and are not started again when they end. No program reads what they print, so the wording is yours.

HAZARD: with `MIC_TYPE` set to match the unit, `startup_test.launch.py` and `voice_control_move.launch.py` make the robot obey spoken orders. Try them on a stand with the feet clear.

### The reader: `mic_init.launch.py`

This file starts the programs for the voice unit that `MIC_TYPE` names. With anything but `xf` it starts only `wonder_echo_pro_node.py`, with `port` = `/dev/ring_mic`, and knows no arguments. With `xf` it starts `awake_node.py`, `voice_control` and `asr_node.py`, in this order. It takes your own application number from iFLYTEK as the argument `appid`, which it hands to `voice_control`, and these further arguments:

| Argument | Default | Goes to |
|---|---|---|
| `enable_setting` | `false` | `awake_node`, `enable_setting` |
| `confidence` | `18` | `asr_node`, `confidence` |
| `seconds_per_order` | `15` | `asr_node`, `seconds_per_order` |
| `chinese_awake_words` | `xiao3 huan4 xiao3 huan4` | `awake_node`, `awake_word`, if `language` is `Chinese` |
| `english_awake_words` | `hello hi wonder` | `awake_node`, `awake_word`, otherwise |
| `language` | the variable `ASR_LANGUAGE` | chooses between the two; the programs themselves read only the variable |

It also gives `awake_node` the values `port` = `/dev/ring_mic` and `mic_type` = `mic6_circle`, and `voice_control` the `source_path` = `/home/ubuntu/ros2_ws/src/xf_mic_asr_offline`. ROS reads launch values as YAML: an application number of digits only would arrive as a number and be refused (inferred). Hand it over as a text. The original declares its arguments only while the file is carried out, because it must read `MIC_TYPE` first. They work as `name:=value`, but `ros2 launch ... --show-args` does not list them (inferred). The same holds for `move` of `voice_control_move.launch.py`. Declare them at the top in yours if you want the list.

### At power-on: `startup_test.launch.py`

The program [`startup_check`](start-up-chain.md#the-program-startup_check) starts this file at power-on when `/dev/ring_mic` exists, that is, when a voice unit is connected. It includes `mic_init.launch.py` with `enable_setting` = `true` and starts `voice_control_move.py` with `delay` = 0. So at each power-on an array gets its wake word written anew. It starts no walking program, because the robot's own runs already.

### By hand: `voice_control_move.launch.py`

This file is for starting by hand after the robot's programs were stopped, so it brings the walking program with it. Its one argument is `move`, default `true`. First it includes `controller.launch.py` and then `mic_init.launch.py`, both without arguments; the public copy has `lidar.launch.py` between them. Third it starts `voice_control_move.py`, with the parameter `move` from the argument. Last it includes `init_pose.launch.py` with `namespace` empty, `use_namespace` = `false` and `action_name` = `init`.

This file and the one before it take the included files from the installed packages if `need_compile` is `True`, otherwise from the source folders, as on the whole robot; see [launch tree](launch-tree.md).

How this is known: Hiwonder's code on the robot, not tried.

## Check your copy

You can test all five programs on a PC, without a voice unit and without a robot. The tests with their expected results have a page of their own, [voice programs: tests](voice-programs-tests.md). They cover the texts for the box's bytes, the angles, the 15 tries after a wake word, the recognizer's replies, and the velocity, time and stance of each order. If you run only one, take the last: `come here` during a walk, when no angle has come. The walk must still end with its stance; in the original it never does. Do not try it on a robot.

## What a rebuild should not copy

The worst fault is a walk that loses its stop; its hazard stands under [turning to the voice](#turning-to-the-voice), and the first two points of the list further down cure it. Most others are silent waits and lost words. Two are also in the list of known problems:

<!-- BEGIN GENERATED problems page=rebuild/voice-programs.md -->
### Every spoken order needs the wake word, although the program says otherwise

- **Affects:** `/asr_node` with the six-microphone array
- **What you see:** The program `voice_control_move.py` prints that no new wake word is needed for 15 seconds. By the code the array's program stops listening after each understood order.
- **Why:** The printed text does not fit the program that listens.
- **What to do:** Say the wake word before each order.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/xf_mic_asr_offline/scripts/voice_control_move.py (inside the container); robot:/home/ubuntu/ros2_ws/src/xf_mic_asr_offline/scripts/asr_node.py, function main (inside the container); [maker-manual-chapter-9](../overview/references.md#maker-manual-chapter-9) page 11

### Every wake word and every unknown word sends a velocity of zero

- **Affects:** `/voice_control_move`, `/controller/cmd_vel`
- **What you see:** By the code the robot takes its standard stance anew at each wake word, and at each word that the program does not know. Said during a walk, such a word makes the robot step in place until the 4 s are over.
- **Why:** The program publishes its velocity after every text, also when the text gave none, and then the stance. The two travel on different topics. If the walking program is busy and finds both waiting, it may take the stance first, and then the robot goes on stepping in place.
- **What to do:** In a rebuild ignore texts that are no order. On the robot, publish a `Traveling` message with `gait` -2 if it goes on stepping.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/xf_mic_asr_offline/scripts/voice_control_move.py, function main (inside the container); robot:/home/ubuntu/ros2_ws/src/driver/controller/controller/move_controller.py, order of the subscriptions (inside the container)
<!-- END GENERATED -->

### Further faults, and what to do instead

These were all read from the code and not tried:

- **"Come here" without an angle.** Let it do nothing, or play an answer, when no angle has come since the program began. Keep the last angle and never clear it: the array sends one with each wake word, and the box never sends any. Do not clear it at the report "wake word heard" either, because that report comes by way of `asr_node` and can arrive after the angle of the same wake word.
- **No stop at the end.** Publish the stance when the program ends or its obeying thread fails, but only if it has sent a velocity or begun a dance since its last stance. A robot that has obeyed nothing then keeps its pose. Plain `rclpy.init()` shuts ROS down at Ctrl+C before your stance can leave, so [take the signals yourself](app-programs-launch-files.md#end-a-program-with-a-stop), SIGINT and SIGTERM. Do not wait for an answer that is being played, and play it with [a call that lets the signal through](speech-package.md#sound-files-and-volume). During a dance call `stop_action_group` first and wait for the row that is under way, at most 1 s. `ros2 launch` sends a harder signal 5 s after Ctrl+C, so be done before.
- **Texts that are no order.** Ignore them, and leave `move` as it is. After the start at power-on the original takes the stance at the first wake word; yours then does so at the first order.
- **Words lost by the box's reader.** It throws away its input before each read and sleeps in between, so about half of the packets can be lost (inferred). Empty the input once at the start, look for `AA 55` and take whole packets of five bytes. Still publish an unknown packet as its hexadecimal text, because that shows you which numbers your box sends; the walking part must ignore it. If `AA 55` comes again before a packet has its five bytes, the first packet is broken: drop it, or publish the short piece, and begin anew at the second `AA 55`.
- **A walk timed by the clock of the day.** The original takes the end of a walk from the computer's date and time, so a correction of the clock during a walk makes it longer or shorter. Use a clock that only runs forward.
- **Frames cut short by the array's reader.** A read of the content gives up after 20 ms, in which the line carries about 230 bytes. A real report has about 400. So unless enough bytes were waiting, the wake word is lost, and the rest is then read at one byte each 20 ms, which can take 3 s (inferred). Read until the length is reached, give up only when nothing comes for 20 ms, and do not sleep between bytes.
- **An endless wait for an array that is not there.** Give each of the two waits of a setting 5 s, print an error, and then go on with step 4 of the start: an array that did not take the setting still knows its old wake word, and `asr_node` waits for `/awake_node/init_finish`. Write the wake word also when `switch_mic` got no answer. If the array confirmed the greeting, so that the wake word was sent, but gave no answer to it, keep the wait until 30 s after the sending, because the array may still be writing. If not even the greeting was confirmed, nothing was sent, and there is nothing to wait for. A setting service answers after such a wait with `success` false and `message` `False`, which is empty for the wake word. The 5 s are a proposal; how long an array takes was never measured.
- **An endless wait for a recognizer that has ended.** If `voice_control` ends during a request, as it does without its sound device, `asr_node` waits for the reply for good, and nothing starts either program again. Every later wake word is then reported and answered, but no order is asked for. Wait at most `seconds_per_order` + 10 s (proposal), then log an error, go back to sleep, and ask again at the next wake word if the service exists.
- **A busy thread.** The thread in `voice_control` that watches the time never really sleeps, so it keeps one processor core busy from the start. Let it sleep 10 ms.
- **Fixed memory in `voice_control`.** Phrases above 31 bytes, a confidence of 100 and the path of the recording are written past the end of their places. Use ordinary C++ strings.
- **Ending the program when the sound device is missing.** Answer with `result` `fail`, one blank as `text`, and any reason of your own; `asr_node` reads only the first two.

## What it must copy to stay compatible

The other, original parts depend on these five points, so keep them as they are:

- The topic names, types and texts under [Interfaces](#interfaces), with the Chinese part of the reports.
- One node name, `/asr_node`, for either reader, and the service `/asr_node/init_finish`, for which the walking part waits.
- The number table of the WonderEcho Pro, unless you make the box's firmware too.
- The angle rule, 90 ahead and rising to the right.
- One velocity, then the stance after 4 s. A velocity is not repeated.

**Next:** [voice programs: tests](voice-programs-tests.md), to check your copy, then [speech and answers](large-model-programs.md), whose programs use the same voice units with services on the internet.

## Open questions

The programs can be written without these answers. They decide whether a copy works with a unit bought today.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Reader for the WonderEcho Pro:** connect the delivered box to a PC, open its serial port at 115200, say the wake word and each of the eight orders, and enter the bytes that come. It shows whether its firmware has the words that the program expects. Also measure how long the box listens after the wake word before it sends `AA 55 02 00 FB`.
- TODO(robot-on): **Reader for the array, first half:** with an array, save the raw bytes of one whole frame of a wake word (its text is known, its bytes 5 and 6 are not), and enter the reported angle for a speaker in front, left, behind and right.
- TODO(robot-on): **The recognizer:** with an array, `arecord -D hw:CARD=XFMDPV0018,DEV=0 --dump-hw-params` shows the sampling rates it offers. Enter them.
- TODO(robot-on): **The package and its files:** in the container, run `ldd` on the installed program `voice_control` and enter where `libmsc.so` and `liboffline_record_lib.so` are found.
- TODO(robot-on): **The walking part:** on a stand, time whether the walk begins during the spoken answer or after it.
- TODO(robot-on): **The walking part:** on a stand with the feet clear, publish a text that is no order on `/asr_node/voice_words` twenty times and count how often the legs go on stepping.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
- [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-9))
  - section 9.4.4
  - section 9.3.1
  - page 11
- [Hiwonder's six-microphone lesson](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#Voice%20Control%20Basic%20Lesson%20%28Ring%20Microphone%20Array%29.pdf) ([details](../overview/references.md#maker-ring-microphone-lesson))
  - section 4.5
  - page 29
  - page 54
- [WonderEcho Pro command words](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#Command%20Word%20Broadcast%20Protocol%20English%20Template.xlsx) ([details](../overview/references.md#maker-wonderecho-pro-command-words))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
