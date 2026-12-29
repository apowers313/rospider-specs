<!--
title: Voice helpers
description: "How to write the modules behind the voice programs -- the wake word link of the two voice units byte by byte, the player of spoken answers, and the shared settings of the language model programs."
part: rebuild
status: draft
order: 78
group: The robot programs
-->
# Voice helpers

The voice helpers let the robot's voice programs notice the wake word, the phrase that makes the robot listen, and answer aloud. You write three small Python
modules here. `speech.awake` reads the voice unit, a bought microphone device on a USB cable. `xf_mic_asr_offline.voice_play` plays a recorded answer by its name.
`large_models.config` holds the models, web addresses and sound files that all language model programs share. A fourth module, `speech.speech`, plays the sounds
and is described on [speech package](speech-package.md). The robot walks without all of them. Remember one thing: the voice programs
import these modules and use the names inside them directly, so a copy must keep every name.

This page rests on the examined robot's files, read completely. The expected bytes under [Check your copy](#check-your-copy) come from a run of `awake.py` on a PC with a stand-in for the serial port. No voice unit was connected
to the examined robot, so nothing here was seen working. The description is complete for what the modules do. What a real six-microphone array sends beyond the fields
named here, and how long it takes to answer, a rebuild still cannot know.

Read first: [sound](../hardware/sound.md), for the two voice units.

<!-- BEGIN GENERATED hazards id=voice-device-moves-robot form=short -->
- HAZARD: If the maker's voice device is plugged in, every start of the robot also starts a program that walks on spoken words. ([full text](../api/using-display-and-controls.md#spoken-orders))
<!-- END GENERATED -->

The drawing runs from the voice unit at the top to the loudspeaker at the bottom. The box in the middle holds the three modules of this page. A robot has only one of the two units.

```mermaid
flowchart TB
  W[WonderEcho Pro] -->|5-byte packets| A
  C[six-microphone array] -->|frames with JSON| A
  subgraph page [This page]
    A[speech.awake]
    CF[large_models.config]
    VP[voice_play]
  end
  A -->|packet| N[wonder_echo_pro_node]
  A -->|wake word, direction| V[vocal_detect]
  CF -->|settings| V
  CF -->|settings| G["agent_process,<br/>tts_node, examples"]
  M["voice_control_move,<br/>pick-up programs"] -->|name of an answer| VP
  V --> S[speech.speech]
  G --> S
  VP -->|volume, sound file| S
  S -->|sound| L[loudspeaker]
```

## How it works

Follow one wake word through `vocal_detect`, the program that listens for the language model programs. Somebody says the word to the WonderEcho Pro, a box with a
microphone and a loudspeaker. The box recognizes it by itself and sends five bytes over its serial line, AA 55 03 00 FB. All bytes on this page are hexadecimal.

`vocal_detect` calls `wakeup()` of `speech.awake` again and again. Each call reads up to five bytes and waits at most 20 ms for them. When they are exactly
those five, the call returns true. The program then plays the answer to the wake word, a sound file whose path stands in `large_models.config` under the name `wakeup_audio_path`. After that it
records what you say next.

The six-microphone array, the other voice unit, does the same work with a richer protocol. It sends a frame: a few fixed bytes, a length, a text and a checksum. The text is JSON and also
holds the direction of the voice. So `wakeup()` returns this direction in degrees instead of true.

The third module, `voice_play`, has no part in this. It serves programs that answer with a fixed recording, such as `voice_control_move`, which walks on spoken orders.

This has two consequences. The caller must ask often, because nothing keeps a wake word except the buffer of the serial driver. And a direction of 0 degrees looks
like "nothing heard" to a program that only tests for true, as `vocal_detect` does.

How this is known: the examined robot's `awake.py`, `vocal_detect.py`, `voice_play.py` and `config.py`.

## What you need

The three modules lean on little: two ready-made libraries, one compiled module of the maker, and one environment variable. The voice unit itself is
[bought](voice-devices.md#what-you-need).

| What | Version or value in the container | Used by |
|---|---|---|
| pySerial | 3.5 | `awake` |
| dashscope, Alibaba Cloud's library | 1.24.3 | `config` |
| `speech.speech` | 1.1; see [speech package](speech-package.md) | `voice_play` |
| the environment variable `ASR_LANGUAGE` | `Chinese` or another word, normally `English` | `config` |

Two of the modules lie in ROS packages of the workspace, but `speech.awake` does not. Its package `speech` is an ordinary Python package in
`/home/ubuntu/large_models/speech_pkg` in the container. It is installed with pip under the name `speech`, version 1.1, with every file of the folder. Its list of needed
packages names pyserial, wave, webrtcvad, numpy, sounddevice, openai, librosa and dashscope.

The maker keeps one compiled `speech.so` for each kind of computer, in the folders `jetson_orin`, `jetson_nano`, `rpi5` and `rpi5_docker`. An empty file in each, such as `py3.10`, names the Python version that it fits.
By the maker's own note, you copy the right one into `speech/` and then run `pip3 install .` in `speech_pkg`. With a plain `speech.py` of your own you need none of these folders, only the second step.

The original ties the wake word to all of these, without need. The package's `__init__.py` does one thing: it imports the compiled `speech.speech`. So
`from speech import awake` loads that module too, with all that it needs, and fails if it cannot be loaded. Leave the file empty in yours. Then the wake word needs only pySerial, and
`from speech import speech` still works.

How this is known: `setup.py`, `requirements.txt`, `README.md` and the marker files of that folder; the versions from `evidence/2026-12-29-computer-and-container/container-python.txt`.

## Opening either unit

The first module, `speech.awake`, has one class for each voice unit: `WonderEchoPro` and `CircleMic`. You make an object of one of them, and that opens the port. Both classes do it in the same way:

1. Make pySerial's port object without a device name: 115200 bits per second, 8 data bits, no parity, 1 stop bit, read timeout 0.02 s.
2. Switch the control lines RTS and DTR off.
3. Set the device name and open the port. An error of pySerial goes to the caller.

The port object stands in the attribute `serialHandle`. The maker's ROS programs give the device name `/dev/ring_mic` for both units; see
[device names](../software/configuration.md#stable-device-names). The maker's spoken dialogues among the [demonstrations](large-model-demonstrations.md#the-dialogues) give `/dev/ttyUSB0`.

An object of either class then answers the same three calls. They differ only in what `wakeup()` returns when it heard the word:

| Call | Does |
|---|---|
| `start()` | throws away everything that has arrived; it may be called again before each word |
| `wakeup()` | reads once and says whether the wake word was heard |
| `exit()` | closes the port |

How this is known: the examined robot's `awake.py`, and the calls in the maker's programs.

## The WonderEcho Pro: `WonderEchoPro(port)`

The simpler of the two units sends five bytes for each word it recognizes, and nothing else needs decoding. Three kinds of packet can arrive:

| Bytes | Meaning |
|---|---|
| AA 55 03 00 FB | the wake word was heard |
| AA 55 02 00 FB | the unit went to sleep |
| AA 55 00 nn FB | the fixed command number nn, 01 to 08 |

The class knows only the first two. They are its attributes `WAKEUP` and `SLEEP`, both of Python's type `bytes`. The commands are looked up by the program `wonder_echo_pro_node.py`, whose node (a
running program in ROS) is called `asr_node`; the words are on [voice programs](voice-programs.md#what-the-words-look-like).

Besides the three common calls the class has `detect()`. It reads up to five bytes and returns them as they are. After 20 ms it returns what came, possibly nothing. `wakeup()` calls
`detect()` and returns `True` if the result is the wake packet, otherwise `False`.

The class does not look for the beginning of a packet. If a read begins in the middle of one, that packet is lost. The next ones may be lost too, until a pause or
`start()` puts the reading in step. A better rebuild searches for AA 55; the callers cannot tell.

How this is known: the examined robot's `awake.py` and `wonder_echo_pro_node.py`.

## The six-microphone array: `CircleMic`

The array can do two things that the box cannot: it reports a direction, and it accepts another wake word. So this class has more to do. It is made with
`CircleMic(port='/dev/ttyCH341USB0', awake_word='xiao3 huan4 xiao3 huan4', mic_type='mic6_circle', enable_setting=False)`, which opens the port. With `enable_setting` true it then
calls `switch_mic(mic_type)` and `set_wakeup_word(awake_word)`, which takes more than 30 s.

The wake word is written in Chinese syllables, each with the number of its tone. The program `awake_node.py` holds a class of the same purpose. That is a separate copy, described on
[voice programs](voice-programs.md#reader-for-the-array-first-half-awake_nodepy).

### Frames

Everything that goes over this serial line, in either direction, is packed into frames of one layout. A number of two bytes has its low byte first.

| Byte | Value | Meaning |
|---|---|---|
| 0 | A5 | beginning |
| 1 | 01 | user number, always 1 |
| 2 | see the next table | kind |
| 3, 4 | n | length of the content |
| 5, 6 | 00 00 in what the class sends | number of the message; ignored in what it receives |
| 7 .. 7+n-1 | -- | content |
| 7+n | -- | checksum: the two's complement of the sum of all bytes before it, so that all bytes together add up to 0 in the low byte |

The kind says what the content is. The class uses two kinds and understands two:

| Kind | Direction | Content |
|---|---|---|
| 01 | to the unit | greeting: A5 00 00 00 |
| 05 | to the unit | a setting, as JSON text |
| FF | from the unit | confirmation |
| 04 | from the unit | a report, as JSON text |

The class computes the checksum of what it sends. It reads the checksum of what it receives and does not test it.

The company iFLYTEK describes the unit's own protocol for its AIUI boards. The robot's files name only the fields that the class reads. What else a real report holds is on [voice devices](voice-devices.md#read-the-wake-word-and-its-direction), from a picture in the maker's lesson.

### Changing a setting

To change the kind of microphones or the wake word, the class greets the unit, waits for its confirmation and sends one setting. The method `send(header, args)` does this exchange. `header` is
the list A5, 01, 05 and `args` a dictionary.

1. Send the greeting frame `A5 01 01 04 00 00 00 A5 00 00 00 B0`.
2. Read byte by byte until A5, 01 and a kind have come one after the other. If the kind is FF, read the rest of the frame and go on. If it is another kind, read the
   rest of the frame, wait 0.1 s, send the greeting again and repeat this step.
3. Send the setting frame. The text is that of Python's `json.dumps`: a blank after each comma and colon, plain ASCII. Remember the time as `start_time`.
4. Read until a frame of kind 04 begins, read it, and return its content with the checksum byte, as bytes. Everything that comes before it, also a second FF or a frame of another kind, is passed over byte by byte.

There is **no time limit**: with no unit at the port the call never returns. Silence does not make it greet again either, only a frame of the wrong kind does. A frame that breaks off before its length is complete raises an IndexError, because
each read waits only 20 ms.

Three methods use this exchange. They differ in the text that they send:

| Call | JSON sent | Returns |
|---|---|---|
| `switch_mic(mic='mic6_circle')` | `{"type": "switch_mic", "content": {"mic": "mic6_circle"}}` | the part of the reply from `{"code` to the next `"}`, both included, as text; `False` if the reply has no such part |
| `get_setting()` | `{"type": "version"}` | the same |
| `set_wakeup_word(str_pinyin='xiao3 huan4 xiao3 huan4')` | `{"type": "wakeup_keywords", "content": {"keyword": "xiao3 huan4 xiao3 huan4", "threshold": "400"}}`, the threshold as text | nothing |

For `switch_mic` the maker names three kinds of microphones: `mic4` (line of 4), `mic6` (line of 6) and `mic6_circle` (ring of 6). `set_wakeup_word` prints two lines before it sends. It then waits until 30 s after
`start_time`, because the unit needs that long.

The returned part is cut from the way Python prints the bytes. A real array answers a new wake word with `code` 0, `content` `keyword changed` and `type` `wakeup_keywords`, by a picture in the maker's [microphone lesson](../overview/references.md#maker-ring-microphone-lesson) page 29. So the part is JSON for a plain ASCII reply such as `{"code": "0", "content": "ok"}`, but a character outside ASCII arrives
as `\xe4` and the like. No program of the maker reads the value or the printed lines. So yours may decode the reply as UTF-8 and word the lines freely.

### Hearing the wake word

Without any setting the class only listens. When the array hears its wake word it sends a report, and `wakeup()` takes the direction out of it. The call returns `False` or a whole number of degrees:

1. Read one byte. If it is not A5, or the next not 01, or the next not 04, return `False`. The bytes read so far are gone.
2. Read the length and the message number, then the content with its checksum byte.
3. If the content does not hold the word `content`, return `False`.
4. The content is a JSON text in which the value of `info` is itself a JSON text with backslashes. Take the part from `{"content` to `aiui_event"}`, resolve the
   inner text, and read `content.info.ivw.angle`. If the content has no such part, for example a report of another `type`, return `False`.
5. With A the angle reported, 0 to 360, return `(240 - A) mod 360`, a whole number. A real array sends A with a decimal point, such as `80.0`; cut it to a whole number first.

Step 5 reverses the sense of counting and shifts it by 240 degrees. The maker's comment says only that this makes the angle fit the round unit. Which way 0 points on the robot
is not known. `awake_node.py` computes its angle by the same formula, and the walking program that uses it, `voice_control_move`, takes 90 as straight ahead
([voice programs](voice-programs.md#reader-for-the-array-first-half-awake_nodepy)).

A damaged or unexpected frame raises an error in the original, and none of the maker's programs catches it:

| The frame | What happens |
|---|---|
| ends before both bytes of its length have come | IndexError |
| ends later | returns `False` |
| is a report of the type `aiui_event` without `ivw` or `angle` in its `info` | KeyError |
| holds a part that is not proper JSON | JSONDecodeError |

In `vocal_detect` such an error ends the thread that listens, so the node runs on and hears no word any more. The demonstrations end. Return `False` in all these cases in yours.

The second row can be common. A real report has about 400 bytes, which take 35 ms on the line, but the read of the content gives up after 20 ms. Unless enough bytes were waiting already, the report is cut and the wake word is lost (inferred). In yours read on until the length is reached, and give up only when nothing comes for 20 ms.

How this is known: the examined robot's `awake.py`, for all of this unit. The public copy for another robot, in [MentorPi code](../overview/references.md#maker-mentorpi-source) section
"large_models/large_models/speech_pkg/speech/awake.py", sends the threshold 500 instead of 400, and its `wakeup()` waits without end until a word is heard.

## Spoken answers: `voice_play`

When a word has been heard, a program can answer with a recording. `xf_mic_asr_offline.voice_play` turns a short name into that sound, so the caller needs neither the path nor the
language's folder. The files lie in `/home/ubuntu/ros2_ws/src/xf_mic_asr_offline/feedback_voice` in the container. This path is written into the module as `wav_path`. The module has two functions:

- `get_path(f, language='Chinese')` returns `<folder>/<f>.wav` for `Chinese` and `<folder>/english/<f>.wav` for any other word. It does not look whether the file exists.
- `play(voice, volume=80, language='Chinese')` calls `speech.set_volume(volume)`, in percent, and then `speech.play_audio(path)`. It returns when the sound has ended, because
  `speech.play_audio` waits for it (inferred).

`play` never stops the program that calls it. Every error, even a keyboard interrupt, is caught and printed as `error` and its text. An error of `set_volume` skips the sound as well. The public build of `speech` raises one on a robot
[without a USB sound card](speech-package.md#sound-files-and-volume), so there the robot stays silent although the default device might work (inferred).

Programs ask for these names: `running`, `awake`, `go`, `back`, `turn_left`, `turn_right`, `move_left`, `move_right`, `dance`, `come`, `mission_completed`, `find_target`. Each must exist in both
folders; [voice programs](voice-programs.md#spoken-answers) tells what to record.

Started as a program, the module plays `ok`, then `running` in English, then `running` in Chinese. The sound `ok` exists in Chinese only.

How this is known: the examined robot's `voice_play.py` and the calls in all programs. That `play_audio` waits is inferred from the public builds of the package `speech`. The names of all sound files
are in `evidence/2026-12-29-computer-and-container/workspace-file-sizes.txt`.

## Shared settings: `large_models.config`

The language model programs share one more thing, a list of settings. Each of them begins with `from large_models.config import *` and then uses the names below as its own. The module is
`/home/ubuntu/ros2_ws/src/large_models/large_models/large_models/config.py` in the container, and the sounds lie in the folder `resources/audio` beside it.

The list has one choice in it: the environment variable `ASR_LANGUAGE`. Only the exact word `Chinese` chooses the Chinese values. If the variable is not set, the import fails with KeyError.

### Names that depend on the language

These eight names decide which company a program talks to and which model it asks. Each has one value for Chinese and one for everything else:

| Name | With `Chinese` | With any other word |
|---|---|---|
| `api_key` | your own key for the service of Alibaba Cloud | your own key for the service of OpenAI |
| `base_url` | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `https://api.openai.com/v1` |
| `llm_model` | `qwen-max-latest` | `gpt-4o-mini` |
| `vllm_model` | `qwen-vl-max-latest` | `qwen/qwen2.5-vl-72b-instruct` |
| `asr_model` | `paraformer-realtime-v2` | `whisper-1` |
| `tts_model` | `sambert-zhinan-v1` | `tts-1` |
| `voice_model` | an empty text | `onyx` |
| `audio_path` | `<folder of the module>/resources/audio` | the same with `/en` |

In these names `llm` stands for a language model, `vllm` for one that also sees pictures, `asr` for speech to text and `tts` for text to speech. One row is a trap: without `Chinese`, `vllm_model` is a
model of the company OpenRouter. So a program must use it with `vllm_api_key` and `vllm_base_url`, not with `api_key` and `base_url`.

The import also hands the key on. With `Chinese` it sets `dashscope.api_key`, otherwise the environment variable `OPENAI_API_KEY`.

### Names that are always there

Four names are for your own keys, and nobody can use a service without one: `llm_api_key` (OpenAI), `vllm_api_key` (OpenRouter), `aliyun_api_key` (Alibaba Cloud) and `stepfun_api_key` (StepFun). `api_key` is a
copy of `aliyun_api_key` with `Chinese`, otherwise of `llm_api_key`. There is no `openai_api_key`.

The addresses and models of each company are there under fixed names as well, whichever language is chosen:

| Names | Value |
|---|---|
| `llm_base_url` | `https://api.openai.com/v1` |
| `vllm_base_url` | `https://openrouter.ai/api/v1` |
| `openai_vllm_model`, `openai_tts_model`, `openai_asr_model`, `openai_voice_model` | `gpt-4o`, `tts-1`, `whisper-1`, `onyx` |
| `aliyun_base_url`, `aliyun_llm_model`, `aliyun_vllm_model`, `aliyun_tts_model`, `aliyun_asr_model`, `aliyun_voice_model` | as in the column `Chinese` above |
| `stepfun_base_url` | `https://api.stepfun.com/v1` |
| `stepfun_llm_model`, `stepfun_vllm_model` | `step-1o-vision-32k` |

### Paths of the sounds

The last group are the short sounds that lead a person through a dialogue. Each path is `audio_path` and a file name:

| Name | File | Played |
|---|---|---|
| `start_audio_path` | `start_audio.wav` | when the voice programs are ready |
| `wakeup_audio_path` | `wakeup.wav` | after the wake word |
| `dong_audio_path` | `dong.wav` | when listening has ended |
| `no_voice_audio_path` | `no_voice.wav` | when nothing was understood |
| `error_audio_path` | `error.wav` | when the answer cannot be used |
| `record_finish_audio_path` | `record_finish.wav` | when something was remembered |
| `start_track_audio_path`, `track_fail_audio_path` | `start_track.wav`, `track_fail.wav` | when following begins, or fails |
| `recording_audio_path`, `tts_audio_path` | `recording.wav`, `tts_audio.wav` | places for a recording and for spoken text; the files are not supplied for every language |

### What else the star import brings

A star import hands over everything in the module, not only the settings. So the modules `os` and `dashscope` and the name `code_path` (the folder of the settings file, with links resolved) reach
every program too. Three programs use `os` without importing it themselves: `vocal_detect`, `vllm_navigation_transport` and `vllm_transport_dietitianl`. Keep the star import working, with these names in it.

Two other files look like this one and differ. The public copy has further names for models that run on the computer itself, chosen by the variable `ASR_MODE`, and gives `step-1v-8k`
as `stepfun_llm_model`. The examined robot's copy has neither. The demonstrations in `/home/ubuntu/large_models` import another file `config.py`, of their own folder. It has only the names `api_key`, `base_url`,
`llm_api_key`, `llm_base_url`, `vllm_api_key` and `vllm_base_url`, and does not look at `ASR_LANGUAGE`.

How this is known: the examined robot's `config.py` and the programs that import it, compared with [Hiwonder's code](../overview/references.md#maker-code). What the programs do with these
settings is on [large model programs](large-model-programs.md).

## Check your copy

All these tests run on a PC. Neither a voice unit nor a loudspeaker is needed, because a stand-in takes the place of the serial port or of `speech.speech`.

### Tests of the array's class

First let the stand-in record what the class writes. The frames must be, in hexadecimal:

| Content | Whole frame |
|---|---|
| `{"type": "version"}` | `A5 01 05 13 00 00 00 7B 22 74 79 70 65 22 3A 20 22 76 65 72 73 69 6F 6E 22 7D A0` |
| the setting for `mic6_circle` | 65 bytes, beginning `A5 01 05 39 00 00 00`, checksum 1E |
| the setting for the wake word `xiao3 huan4 xiao3 huan4` | 106 bytes, beginning `A5 01 05 62 00 00 00`, checksum B8 |
| greeting | checksum B0 |

For `switch_mic()` let the stand-in answer the greeting with a frame of kind FF and the setting with a frame of kind 04 that holds `{"code": "0", "content": "ok"}`. The call must return
exactly this text. With `{"other": 1}` it must return `False`. Two frames are written in all, the greeting and the setting.

For `wakeup()` feed a frame of kind 04 with the content `{"content": {"info": "{\"ivw\": {\"angle\": 60}}"}, "type": "aiui_event"}` (73 bytes). It must return 180. Other angles, in degrees, must
give:

| Reported | 0 | 60 | 120 | 239 | 240 | 241 | 300 | 359 | 360 |
|---|---|---|---|---|---|---|---|---|---|
| Returned | 240 | 180 | 120 | 1 | 0 | 359 | 300 | 241 | 240 |

These inputs must give `False`:

- a frame of kind 04 with the content `{"a": 1}`
- a frame of kind 04 with the content `{"content": 1, "type": "wifi"}`
- a frame of kind 01
- a frame of kind 04 that breaks off in the middle of its content
- no byte at all

A frame like the one with the angle, but with an empty `ivw`, raises KeyError in the original and should give `False` in yours.

### Tests of the WonderEcho Pro's class

Feed `wakeup()` one packet at a time. AA 55 03 00 FB gives `True`. AA 55 02 00 FB, AA 55 00 03 FB and a single 55 give `False`.

### Tests of the spoken answers

`get_path('ok')` must end in `feedback_voice/ok.wav`, and `get_path('ok', 'English')` in `feedback_voice/english/ok.wav`.

For `play` put a stand-in for `speech.speech` in place. `play('go', 40, 'English')` must call `set_volume(40)` and then `play_audio` with the path of `english/go.wav`.

If the stand-in raises an error with the text `x`, the call must print `error x` and return. A missing file is no such error: the original's `play_audio` runs the program `aplay` and does not look at its result
([sound files and volume](speech-package.md#sound-files-and-volume)), so a name that does not exist gives silence.

### Tests of the settings

Import the module three times: with `ASR_LANGUAGE` as `English`, as `Chinese`, and not set. The value of `wakeup_audio_path` must end in `resources/audio/en/wakeup.wav` the first time and in
`resources/audio/wakeup.wav` the second. The third import must raise KeyError.

How this is known: the expected results for both voice units come from running the original `awake.py` on 2026-12-29, the others from reading the code. The frame with an angle was made for
the test after what the code reads; a real unit may put more into it.

## What a rebuild should not copy

The original has five weak places. The first two matter most, because they can leave a program hanging or deaf:

- **Do not wait without end for a silent array.** Give `send` a time limit, for example 5 s for each of its two waits, and raise a `TimeoutError`. Count the 5 s of the first wait once, from the first greeting, so that wrong frames cannot stretch it. How long the array really takes to answer was
  never measured. In the maker's programs only `CircleMic(..., enable_setting=True)` runs into this.
- **Do not let a damaged frame raise an error in `wakeup()`.** Return `False`, because the error [makes `vocal_detect` deaf](#hearing-the-wake-word).
- **Do not import `speech.speech` in the package's `__init__.py`.** It ties the wake word to [libraries it does not need](#what-you-need).
- **Do not read the WonderEcho Pro without looking for the beginning of a packet,** because one bad read can lose [several words](#the-wonderecho-pro-wonderechoproport).
- **Do not catch a keyboard interrupt in `voice_play.play`.** Catch `Exception` instead.

## What it must copy to stay compatible

Three things are visible to the programs that call these modules, so keep them as they are:

- **What `wakeup()` returns, and how fast.** It gives `False`, `True` or a number, and never waits longer than a few reads of 20 ms. The callers sleep a moment after a call that heard nothing and then ask again.
- **The turn of the angle by `(240 - A) mod 360`.** `vocal_detect` passes the direction on as it is, and `voice_control_move` is written for an angle made by the same formula.
- **The names of `large_models.config`.** Keep all of them, reachable by a star import.

**Next:** [the package `example` and its walking lessons](example-programs-body-and-vision.md), the first page on the maker's examples, or straight to the
[voice programs](voice-programs.md) that call these modules. This page ends the part on the robot's own programs.

## Open questions

The gaps concern voice units that the examined robot did not have connected. They do not stop you from writing the modules, but only a real unit can show whether the array's direction fits the robot.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The six-microphone array:** with an array connected, record all bytes while the wake word is spoken from four known directions, and enter the full frames and which way 0 points.
- TODO(robot-on): **The WonderEcho Pro:** with the box connected, record the bytes for the wake word, for falling asleep and for each fixed command, and enter the pause between packets.
- TODO(robot-on): **Spoken answers:** enter whether `voice_play.play` returns before the sound has ended.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
- [Hiwonder's six-microphone lesson](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#Voice%20Control%20Basic%20Lesson%20%28Ring%20Microphone%20Array%29.pdf) ([details](../overview/references.md#maker-ring-microphone-lesson)): page 29
- [WonderEcho Pro command words](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#Command%20Word%20Broadcast%20Protocol%20English%20Template.xlsx) ([details](../overview/references.md#maker-wonderecho-pro-command-words))
- [MentorPi code](https://github.com/Hiwonder/MentorPi-ROS/tree/MentorPi-M1) ([details](../overview/references.md#maker-mentorpi-source)): section "large_models/large_models/speech_pkg/speech/awake.py"

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
