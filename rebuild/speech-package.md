<!--
title: Speech package
description: "How to write the compiled Python package speech again -- every call with its arguments and defaults, what goes to each service, how long listening lasts, which microphone and loudspeaker are used, and tests with expected results."
part: rebuild
status: draft
order: 36
group: The computer and its software base
-->
# Speech package

The Python package `speech`, version 1.1, does everything between a program and a voice: it records, asks services on the internet, and plays sounds. All the robot's programs with speech or a language model call it. It has two modules. `awake` listens for the wake word, is readable, and is on [voice helpers](maker-libraries-voice-helpers.md). `speech.speech`, the file `speech/speech.so`, exists only compiled on the robot, and this page says how to write it again. A [readable version](#the-makers-own-readable-version) for another robot gives you a start. Remember one thing: a call that listens or speaks returns only when it is done, because the programs take the return as the sign to go on.

This page rests on two public builds of the module, one older and one later than the robot's, and on the maker's programs that call it. **The robot's own build was not read,** so that it has the same defaults is inferred. No build was run, and no replacement was tried with a service.

The drawing shows which part of the package talks to which service. A replacement needs only the branch of the services that you use.

```mermaid
flowchart LR
  P["programs with speech<br/>or a language model"]
  P -->|"text, picture"| A["OpenAIAPI"] -->|HTTPS| L["language and<br/>picture models"]
  P -->|"asr()"| R["RealTimeOpenAIASR,<br/>RealTimeASR"]
  M["microphone"] -->|"pieces of sound"| R
  R -->|"sound out, text back"| S["speech recognition"]
  P -->|"tts(text)"| T["RealTimeOpenAITTS,<br/>RealTimeTTS"]
  T -->|"text out, sound back"| V["speech synthesis"]
  T --> K["loudspeaker"]
  P -->|"play_audio, set_volume"| K
```

## How one spoken sentence becomes text

Follow one sentence in English. `vocal_detect`, the program that waits for the wake word, makes one object `RealTimeOpenAIASR` at its start. The object opens a WebSocket, a two-way line over the web, to OpenAI and keeps it open. `update_session` tells the service which model and language to use.

After the wake word the program calls `asr()`. The call reads the microphone in pieces of 32 ms, makes one channel at 24000 Hz of each, and sends it on. The service hears where speech begins and ends. When it has written the sentence down it sends the text, and `asr()` stops the microphone and returns the text.

This has two consequences:

- The service, not the robot, decides when a sentence is over. So a replacement must hand on the pause that ends a sentence, and need not judge sound itself.
- `asr()` returns something false when nobody has spoken, and the programs test for exactly that.

How this is known: the maker's program `vocal_detect.py`, and names, constants and machine code of the later public build.

## What you need

- Python 3.10 with `openai` 1.106.1 and `dashscope` 1.24.3 (Alibaba Cloud), the versions in the container.
- `sounddevice` and `soundfile` for sound, `opencv-python` for pictures, `numpy`, `scipy` 1.8.0 for [changing the sample rate](#from-the-microphones-rate-to-the-services), and `websocket-client` for the line to OpenAI. The commands `aplay`, `arecord` and `amixer` must be there.
- An account of your own at each service that you use ([which service does what](large-model-programs.md#what-goes-to-which-service)).

A compiled Python module must fit the Python version, so the maker ships a file for each kind of computer. A replacement can be a single plain file, `speech/speech.py`, and then runs on all of them.

How this is known: versions from `evidence/2026-12-29-computer-and-container/container-python.txt`; the modules from the import lines of the public builds.

## The maker's own readable version

You need not begin with an empty file, because the maker has written most of the package again in plain Python for PCs. The files are in the folder `large_models/speech_pkg/speech/x86` of [its code for the MicroROS](../overview/references.md#maker-microros-source), under the MIT license. The package calls itself 2.1.0 there. Its `__init__.py` takes the compiled module if it fits the computer, and the readable one if not.

The readable version does not fit the robot's programs as it is. The table says where it differs and what you have to do:

| Call | Readable version | For the robot |
|---|---|---|
| `RealTimeOpenAIASR`, `RealTimeASR` | take no argument `log` | add `log=None` to both, because `vocal_detect` gives it and would end with an error |
| their microphone | the default device at 16000 Hz, one channel | [find the USB microphone](#the-microphone) and convert its rate, because many microphones refuse 16000 Hz |
| `asr()` | records first, then sends a finished file: at most 12 s in all, and an empty text if nobody speaks for 6 s | works, but answers later than the [original's way](#listening-with-openai) |
| `set_volume` | sets the default card | set [the USB card](#sound-files-and-volume) |
| `llm`, `vllm` | leave the message `system` out if the prompt is empty; cut blanks at both ends of the answer | nothing |
| `llm_tools` | needs `prompt`, `model` and `tools`; returns words and `None` for a plain answer | nothing, the programs give all three |
| `tts` | fetches the whole sound before it plays; the first voice for OpenAI is `alloy` | nothing, `tts_node` names the voice |

How this is known: the readable files and the maker's programs on the robot, read; neither was run together with the other.

## The calls that the maker's programs use

Write these calls first, because the maker's programs on the examined robot need no others. Only a robot that shall [choose functions by itself](large-model-programs-functions-and-demonstrations.md#the-calls-into-speech) needs three more. The model names and other values shown are those that the programs pass:

| Call | Used by | What it must do |
|---|---|---|
| `OpenAIAPI(api_key, base_url)` | all language model programs | keep a client for a service with OpenAI's kind of interface |
| `.llm(text, prompt='', model=...)` | `agent_process` | one question with the prompt as the system's message; return the answer as text |
| `.vllm(text, image, prompt='', model=...)` | `agent_process` and the examples | the same with a picture; return the answer as text |
| `.llm_multi_turn(...)` | demonstrations only | the same with earlier messages |
| `RealTimeOpenAIASR(log=None)` | `vocal_detect`, not Chinese | open the line to the service and find the microphone |
| `.update_session(model='whisper-1', language='en')` | the same | set model and language |
| `.asr()` | the same | listen once; return the text, or something that counts as false (the public builds return `False`) |
| `RealTimeASR(log=None)`, `.asr(model='paraformer-realtime-v2')` | `vocal_detect`, Chinese | the same with Alibaba Cloud through `dashscope` |
| `RealTimeOpenAITTS(log=None)`, `.tts(text, model='tts-1', voice='onyx')` | `tts_node`, not Chinese | speak a text; return when it has been spoken |
| `RealTimeTTS(log=None)`, `.tts(text, model='sambert-zhinan-v1', voice='')` | `tts_node`, Chinese | the same with Alibaba Cloud |
| `play_audio(path)` | many programs | play a sound file; return when it has ended |
| `set_volume(percent)` | `tts_node`, `voice_play` | set the volume of the loudspeaker |

`log` is a ROS logger, the object through which a node, a running ROS program, writes its messages. Without it the original prints. The words `text`, `path` and `percent` in this table say what is handed over. As names of arguments take `question`, `file_path` and `volume`, as in the [Reference](#reference).

How this is known: the maker's programs on the robot.

## Asking a model

`llm` and `vllm` pass a question to a service through the package `openai`, by `chat.completions.create`, and return the text of the first answer. The original builds the messages like this:

- `llm` always sends two messages: one of the role `system` with the prompt, also when the prompt is empty, and one of the role `user` with the question.
- `vllm` sends the same two. The user's message is a list of two parts, first the question as `text`, then the picture as `image_url` with the fields `url` and `detail`.
- `llm_multi_turn` and `vllm_multi_turn` send the given `messages` unchanged. The original takes the argument `image` of `vllm_multi_turn` and **ignores it,** so the picture must already be in the messages.

A picture arrives as an array of OpenCV, rows x columns x 3, with blue first. The original turns it into a JPEG with OpenCV's `imencode` at its default quality, 95. It sends it inside the message, as a web address that begins `data:image/jpeg;base64,`.

When the service fails, both public builds let the error of the package `openai` through to the caller. The maker's programs do not catch it, so it ends their thread. A replacement does better to log the error and return an empty text.

How this is known: machine code of `OpenAIAPI` in the later public build; that the programs do not catch the error from the maker's code.

### A talk with functions

`llm_tools` offers the model a list of functions, and the model may ask for one of them instead of answering. The object keeps the messages of the talk itself, so that the result can follow:

1. `llm_tools` throws an earlier talk away and begins with two messages, `system` with the prompt and `user` with the question. It sends them with the list `tools`.
2. It adds the model's whole answer, a message of the role `assistant` with its field `tool_calls`, to the talk.
3. It returns the words and the first call that the model asks for, as `[id, name, arguments]`. Further calls in the same answer are passed over.
4. `llm_tools_result` adds a message of the role `tool` with the fields `tool_call_id` and `content`, the result as text. It sends the whole talk once more, and goes on with step 2.

An error of the service goes to the caller here too, and the messages that were sent stay in the talk. **A plain answer is an error in the public build:** both calls take the first entry of `tool_calls` without looking whether there is one, so words alone end in a TypeError. The programs expect a pair with `None` in the second place, so return that.

**Several calls in one answer** are a second trap. Step 2 keeps all of them in the talk, but only the first gets a result, and OpenAI's interface refuses a talk in which a call has none (inferred, not tried). Whether the public build asks the service for single calls, with the field `parallel_tool_calls`, was not followed. In yours keep only the first call in the message that you add. The model learns its result and can ask for the others again.

How this is known: machine code of `llm_tools` and `llm_tools_result` in the later public build, read and not run.

## The microphone

Both listening classes look for the microphone themselves when they are made. What they do has three steps:

1. **Find the device.** If the argument `device` is given, it is the number of a sound card: take the first recording device whose name holds `hw:<number>,`. Otherwise go through the devices of `sounddevice` that have one input and no output, or two of each, and whose name holds `hw:` with two numbers. Take the one whose name holds `usb` in any case of letters but not `camera`, or holds `XFM-DP`, the name of the six-microphone array.
2. **Find its highest rate.** Run `arecord -D hw:<card>,<device> --dump-hw-params` and take the largest number of the line that begins with `RATE:`. Without a result keep 48000 Hz.
3. **Choose the channels.** Without the argument `channel` take as many as the device has, one or two.

The command of step 2 has no end of its own in the original. It names no length and no format, so `arecord` prints what the device can do and then tries to record 8-bit sound at 8000 Hz. Most USB microphones refuse that, and only therefore the command ends (inferred). A device that accepts it would hold the program up for good. In yours add `-d 1 /dev/null`, or run the command with a time limit, and read both of its outputs.

If no device fits, both classes record one channel from the default device of the sound system at 48000 Hz, and no error comes until the recording fails.

### From the microphone's rate to the service's

Sound is always read at the device's own rate, as 16-bit numbers: 32 ms at a time for OpenAI, 3200 values at a time for Alibaba Cloud. Several channels are averaged. Then each piece is converted by itself to the rate of the service, 24000 Hz for OpenAI and 16000 Hz for Alibaba Cloud:

1. Divide the numbers by 32767, as 32-bit floats.
2. Call `scipy.signal.resample_poly` with `up` as the new rate and `down` as the old one, both divided by their greatest common divisor. From 48000 to 24000 Hz that is 1 and 2. The function filters the sound as well, so no high tones fold back into the speech.
3. Cut the result to -1..1, multiply by 32767 and cut to 16-bit whole numbers.

**The argument `rate` has no effect on this,** so the `rate=16000` that a demonstration names in a comment changes nothing.

How this is known: machine code of the later public build (the constructors of both classes, `get_max_sample_rate`, `downsample_block`); the older one holds the same names. Why `arecord` ends follows from its defaults and was not tried.

## Listening with OpenAI

`RealTimeOpenAIASR` opens `wss://api.openai.com/v1/realtime?intent=transcription` with the header `Authorization: Bearer <key>` when it is made. The key comes from the environment variable `OPENAI_API_KEY`, which the maker's [settings file](maker-libraries-voice-helpers.md#shared-settings-large_modelsconfig) sets. Without a key, or if the line does not open within 10 s, making the object fails with an error. A thread of its own receives what the service sends.

**The line is opened once and never again.** If the service or the network closes it, the thread notes that and closes the microphone. The next `asr()` does not look at the note. It starts the microphone and raises an error when it sends its first message (inferred). In `vocal_detect`, which makes one object for its whole life and does not catch the error, the thread that listens then ends, and the robot hears no word until the program is started again. In yours open the line anew at the beginning of `asr()` if it is closed, send the session message again, and return `False` if that fails.

### The session message

The first message on the line, and one more for each `update_session`, sets up the session:

```json
{"type": "session.update", "session": {"type": "transcription", "audio": {"input": {
  "format": {"type": "audio/pcm", "rate": 24000},
  "transcription": {"model": "whisper-1", "language": "en"},
  "noise_reduction": {"type": "near_field"},
  "turn_detection": {"type": "server_vad", "threshold": 0.2, "prefix_padding_ms": 300, "silence_duration_ms": 800}}}}}
```

Three fields depend on the arguments:

- `language` and `prompt` go into `transcription`, each only if it is not empty.
- With the model `gpt-realtime-whisper` the prompt is left out. In its place `delay` goes into `transcription`, and `turn_detection` is `null`.
- With every other model, also the default `gpt-4o-transcribe`, the message has the form above and `delay` is not used.

### One call of `asr()`, usual way

With `whisper-1` and every other model but one, the service finds the end of the sentence. `asr()` works in this order:

1. Wait up to 5 s for the event `session.updated` or `transcription_session.updated`. If it does not come, log an error and return `False`.
2. Start the microphone and send `{"type": "input_audio_buffer.clear"}`, so that no old sound counts.
3. Send each piece of sound as `{"type": "input_audio_buffer.append", "audio": <base64>}`.
4. Go on until one of these things happens:
   - `conversation.item.input_audio_transcription.completed` brings the text in its field `transcript`;
   - an event ending in `transcription.failed`, or an `error`, comes: log it;
   - nobody has begun to speak for 3 s (`start_timeout`). The service reports a beginning by `input_audio_buffer.speech_started`. The 3 s begin again with every event from the service.
5. Stop the microphone. Return the text, or `False` if there is none.

**There is no longest time for a sentence.** In this way the arguments `silence_timeout`, `max_record_seconds`, `local_vad_threshold`, `commit_interval` and `result_timeout` are not used at all. A person who talks on, or noise that the service takes for speech, keeps the call busy. Your copy may well end it after a time of its own.

### One call of `asr()`, with `gpt-realtime-whisper`

This model does not find the end by itself, so here the robot judges the sound. No program of the maker asks for it, so leave it out unless you want it:

1. A piece counts as speech if its root mean square is above 0.01 of the full range (`local_vad_threshold`).
2. After the first such piece, send `{"type": "input_audio_buffer.commit"}` every second (`commit_interval`). Each one asks for the text so far.
3. Stop after 1.0 s without speech (`silence_timeout`), after 3 s without any beginning (`start_timeout`), or 8 s after the start (`max_record_seconds`).
4. Send a last commit if sound came since the one before. Wait until every commit has its answer, at most 10 s (`result_timeout`).
5. Return the pieces of text joined, or `False`. A piece that came bit by bit (events ending in `.delta`) is added as it comes. A piece that came only as a whole is added with a blank before it, unless it is the first.

If `save_path` is given, both ways write what was recorded as a WAV file, 16-bit, one channel, 24000 Hz.

How this is known: machine code of `RealTimeOpenAIASR` in the later public build, followed step by step; not run against the service.

## Listening with Alibaba Cloud

`RealTimeASR.asr` starts `dashscope.audio.asr.Recognition` with the format `pcm`, 16000 Hz, and an object whose functions the library calls when something arrives. It sends each piece with `send_audio_frame`. The service ends the sentence after the pause `max_sentence_silence`, 1500 ms.

The call then stops recognition and microphone and returns the text. If the service has recognized nothing 3 s after the start, it stops too and returns nothing that counts as true. `save_path` gives a WAV file at 16000 Hz.

How this is known: machine code of both public builds; not run.

## Speaking

The two classes play the sound while it still arrives. They differ in the service and in small habits:

- **`RealTimeOpenAITTS`** makes its client without arguments, so the key is `OPENAI_API_KEY` and the address is that of the package `openai`. `tts` asks for raw sound (`response_format` `pcm`): 24000 Hz, one channel, 16-bit. It takes pieces of 1024 bytes and plays them on the default device of the sound system. After the last piece it waits about 0.3 s, so that the end is not cut off. `instructions` is sent only if it is not empty. An error is logged, and `tts` returns as if it had spoken.
- **`RealTimeTTS`** without a `voice` calls `dashscope.audio.tts.SpeechSynthesizer` with the sample rate of the constructor, 16000 Hz. It plays on `device` if one was given, otherwise on the default device. It leaves out the first hundredth of a second of the sound. It returns after the sound in any case.
- **`RealTimeTTS` with a `voice`,** as the models named `cosyvoice` need, calls the class `SpeechSynthesizer` of `dashscope.audio.tts_v2` with that voice. The sample rate must be 8000, 16000, 22050, 24000, 44100 or 48000. Here `tts` returns at once, unless `block` is true.

`save_audio` writes the answer of the service to `save_path` in the form `audio_format` and plays nothing. With `RealTimeTTS`, `save_path` also writes a 16-bit file whose form follows from the ending of its name.

How this is known: machine code of the later public build; not run.

## Sound files and volume

`play_audio` runs the shell command `aplay -q <path>` and waits for its end; with `block=False` it starts `aplay` and returns at once. It names no device, so the sound goes to the default device of the sound system, not to a card that it looked for. A blank in the path breaks the command.

**While the original waits for the sound, Ctrl+C does not reach the calling program.** It waits with Python's `os.system`, which makes the calling process ignore SIGINT, the signal of Ctrl+C, until the command has ended. Pressed in a terminal, Ctrl+C ends only `aplay`, and the program goes on. This matters for a program that must stop a walk when it ends. In yours use `subprocess.run(['aplay', '-q', path])`, which lets the signal through and also takes a blank in the path. SIGTERM is not held back in either case.

The volume belongs to one sound card, which `set_volume` finds in these steps:

1. Take the first card in `aplay -l` whose line holds `USB Audio`.
2. In the list of `amixer -c <card> controls`, find the first control named `Speaker Playback Volume` or `PCM Playback Volume`, and take the number after `numid=`.
3. Run `amixer -q -c<card> cset numid=<number> <percent>%`.
4. Without such a card print `unable to find playback device` and change nothing.

The original does not reach step 4. It asks `amixer` for the controls before it looks whether a card was found, so without a USB card `amixer` fails and `set_volume` raises `CalledProcessError`. A card with neither of the two controls raises TypeError. This matters, because `tts_node` calls it at its start and does not catch the error, and `voice_play` skips the sound after it. In yours test for the card first, and take a card without a control like no card.

The search for the card is a function of the module too. `get_device(command)` runs `<command> -l`, with `aplay` or `arecord`, and returns the card's number as text and the name `hw:<card>,<device>`, or twice `None`.

How this is known: machine code of `play_audio`, `get_device` and `set_volume` in the later public build. That `play_audio` waits with `os.system` was read in the older one. What `os.system` does to signals is Python's and Linux's own behavior; it was not tried with the module.

## Reference

This list has the arguments in their order, with the defaults of the later public build (for the robot MicroROS). Some of the maker's demonstrations leave `model` and `voice` out, so the defaults count too. The earlier build (for the MentorPi) has the same defaults, but it lacks the OpenAI classes for sound, the calls for functions and the arguments marked with a star.

<details>
<summary>All calls of the speech package with arguments and defaults (18 rows)</summary>

| Call | Notes |
|---|---|
| `llm(question, prompt='', model='qwen-max', enable_search*=None, enable_think*=None, extra_body*=None)` | the answer's text; the two switches become the fields `enable_search` and `enable_thinking` of the request, for Alibaba Cloud |
| `llm_multi_turn(messages, model='qwen-max')` | `messages` as OpenAI's interface has them |
| `vllm(question, image, prompt='', model='qwen-vl-max-latest', detail*='high', enable_think*=None)` | the text |
| `vllm_multi_turn(messages, image, model='qwen-vl-max-latest')` | no program uses it; `image` is ignored |
| `llm_origin(params)`, `vllm_origin(params)` | `params` is a dictionary with the service's own fields; returns the answer object of the package `openai` |
| `llm_tools(message, prompt='', model='qwen3-max', tools=[], enable_search=None, enable_think=None, extra_body=None)` | begins a [talk with functions](#a-talk-with-functions); returns a pair: the words, and `[id, name, arguments]`, the arguments as a dictionary |
| `llm_tools_result(tool_call_id, tools_result)`, `reset_tools()` | hands over a result and returns the same pair; forgets the talk |
| `data_process(data, img_w, img_h)` | an ordinary method, called on an object; four numbers in, four whole numbers out: `int(x * img_w / 999)`, `int(y * img_h / 999)` for both corners. The Chinese picture model gives corners on a scale of 0 to 999 |
| `asr(audio_file, model='whisper-1')` of `OpenAIAPI` | later build only: writes down a sound file with `audio.transcriptions.create`; no program uses it |
| `RealTimeASR(rate=16000, channel=None, device=None, log=None)`; `asr(model='paraformer-realtime-v2', save_path=None, semantic_punctuation_enabled=False, max_sentence_silence=1500)` | the last is the pause in ms that ends the listening |
| `RealTimeOpenAIASR(rate=24000, channel=None, device=None, log=None, model='gpt-4o-transcribe', language='en', prompt='', delay='low', realtime_model=None, stream_output=False, on_transcription_delta=None, on_transcription_completed=None, verbose=False)` | the last five are explained below the table |
| `update_session(model='gpt-4o-transcribe', language='en', prompt='', threshold=0.2, prefix_padding_ms=300, silence_duration_ms=800, delay='low')` | how loud speech must be (0 to 1), how much sound before it is kept, and the pause that ends it |
| its `asr(save_path=None, start_timeout=3, silence_timeout=1.0, max_record_seconds=8, local_vad_threshold=0.01, commit_interval=1.0, result_timeout=10)` | times in s; [most count for one model only](#one-call-of-asr-with-gpt-realtime-whisper) |
| `RealTimeTTS(samplerate=16000, channels=1, device=None, log=None)`; `tts(text='', model='sambert-zhiming-v1', voice*='', save_path='', play=True, block*=False)` | `block` only matters with a `voice` |
| `RealTimeOpenAITTS(log=None)`; `tts(text, model='tts-1', voice='onyx', speed=1.0, instructions='')` | `instructions` is a text on the tone of voice |
| its `save_audio(text, model='tts-1', voice='onyx', speed=1.0, instructions='', audio_format='wav', save_path='speech.wav')` | writes a file and plays nothing |
| `play_audio(file_path, block=True)`; `set_volume(volume)` | percent |
| `Vad(voiced_confidence=0.1, silence_seconds_begin=3, record_seconds=8, silence_ratio=0.8, channel=None, device=None)`; `WebrtcVad(model=0, silence_seconds_begin=3, record_seconds=8, silence_ratio=0.8, channel=2, device=None)` | record one sentence without a service; each has `voice_recording(save_path)` and `interrupt()`. No program uses them, and how they judge a sound was not followed, so leave them out |

</details>

The last five arguments of `RealTimeOpenAIASR` are for watching it at work. `stream_output` prints the text while it comes, and the two functions of yours are given each piece and the whole. `verbose` prints the status lines, such as `Recording......`, when no `log` is given. `realtime_model` has no effect: the object keeps it, or else the variable `OPENAI_REALTIME_MODEL` or `gpt-realtime-1.5`, and never reads it.

The first nine rows are calls of `OpenAIAPI`. The demonstration `interaciton_demo.py` calls `llm_origin` with a dictionary, which only the later build accepts, so the robot's build is nearer to that one (inferred). The builds also hold classes for further services and for recognizers on the computer itself. No program of the maker on the robot names them, so they are left out here.

### Detectors that come with the package

The folder `resources` holds two more closed parts, and no program of the maker needs either:

- `resources/vad.jit` finds speech in a sound. It is Silero's public detector at version 5.1.2; fetch it from [its project](../overview/references.md#silero-vad-source). The class `Vad` uses it.
- `resources/detect_*.so` and `common.res` are [Snowboy](../overview/references.md#kitt-ai-snowboy-source), a detector for spoken wake words, the phrases that make a robot listen. No program loads them: leave them out.

How this is known: names, constants and machine code of two public builds of `speech.so`, [MentorPi](../overview/references.md#maker-mentorpi-source) and [MicroROS](../overview/references.md#maker-microros-source), read and not run. `vad.jit` and `common.res` were compared with the public files by checksum, `vad.jit` in the maker's public copies.

## Check your copy

These tests need no robot. The rows with a stand-in and the first ones run on a bare PC. From the row with the blue picture on you need an account, a microphone or a loudspeaker. None of them moves anything.

| Test | Expected |
|---|---|
| `python3 -c "from speech import speech, awake; speech.OpenAIAPI, speech.RealTimeOpenAIASR, speech.RealTimeASR, speech.RealTimeOpenAITTS, speech.RealTimeTTS, speech.play_audio, speech.set_volume"` | no output, no error |
| `hasattr` for each name of `OpenAIAPI` in the [list](#reference) | true for all |
| `OpenAIAPI('any', 'https://example.com').data_process([100, 100, 500, 500], 640, 400)`, which asks no service | `[64, 40, 320, 200]` |
| with a stand-in client whose answer holds words and one call: `llm_tools('a', 'p', 'm', [])`, then `llm_tools_result('7', 'done')` | the second request holds four messages: `system`, `user`, `assistant` with the call, and `tool` with `7` and `done`. A new `llm_tools` begins with two again |
| the same with an answer of words only | the pair of the words and `None`; the public build raises TypeError here |
| the same with an answer that holds two calls | the first is returned, and the `assistant` message of the second request holds only that one; the public build keeps both |
| convert 480 values of a tone of 10,000 Hz, amplitude 10,000, from 48000 to 16000 Hz | 160 values. All but the first and last ten lie below 20 in size. Without the filter a tone of 6000 Hz with nearly the full 10,000 appears |
| `asr()` with a stand-in for the line that has closed | no error: the line is opened again, or the answer is `False`. The public build raises an error |
| `set_volume(50)` on a computer without a USB sound card | one printed line and no error; the public build raises one |
| put a stand-in in place of the client and call `llm('a')`, then `vllm('b', picture)` | two messages each time, the first `system` with an empty text; in the second call the user's parts are `text`, then `image_url` |
| `vllm` with a picture that is all blue in OpenCV's order (255, 0, 0), question "Which color?" | an answer that says blue |
| `RealTimeOpenAIASR(rate=16000)`, then `asr(save_path='a.wav')` and speak | the file has 24000 Hz, and the sentence sounds at its natural speed |
| the same, speak for 12 s without a pause | the whole sentence comes back; a copy that stops at 8 s cuts it |
| `asr()` of either class, say nothing | a value that counts as false, about 3 s after the start |
| `play_audio` with a file of 2 s, time the call | about 2 s |

How this is known: expected values from the sections above; the tone was converted with `scipy` on a PC. No replacement was run against a service.

## What a rebuild should not copy

- The errors of a service that `llm` and `vllm` pass on to programs which [do not catch them](#asking-a-model).
- The error of `llm_tools` when the model [answers with words alone](#a-talk-with-functions).
- A listening call [without a longest time](#one-call-of-asr-usual-way), and a line that is [never opened again](#listening-with-openai).
- An `arecord` command [without an end of its own](#the-microphone).
- The error of `set_volume` [without a USB sound card](#sound-files-and-volume), and the blank in a path that breaks `play_audio`.

## What it must copy to stay compatible

- The names and the order of the arguments, because the programs give some of them by place.
- That `tts` and `play_audio` return only when the sound is over, because `tts_node` reports the end of speaking from it.
- That `asr` returns something false when nobody has spoken.

**Next:** [large-model programs](large-model-programs.md), which call this package, or [voice helpers](maker-libraries-voice-helpers.md), for the wake word.

## Open questions

One command on the robot would tell whether its own build has the same calls and defaults. Until then this page describes the public builds.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Reference:** in the container, with a headset connected, `python3 -c "from speech import speech; help(speech)"`. It lists the names and arguments of the robot's own build. Look for `llm_tools` first.
- TODO(robot-on): **Listening with OpenAI:** time how long `asr()` waits in silence, and whether a sentence of 12 s comes back whole.
- TODO(robot-on): **Sound files and volume:** time `play_audio` with a file of known length.

</details>

## References

<!-- BEGIN GENERATED references -->
- [MentorPi code](https://github.com/Hiwonder/MentorPi-ROS/tree/MentorPi-M1) ([details](../overview/references.md#maker-mentorpi-source))
- [MicroROS code](https://github.com/Hiwonder/MicroROS/tree/main/large_models/speech_pkg) ([details](../overview/references.md#maker-microros-source))
- [Snowboy](https://github.com/Kitt-AI/snowboy) ([details](../overview/references.md#kitt-ai-snowboy-source))
- [Silero VAD](https://github.com/snakers4/silero-vad/tree/v5.1.2) ([details](../overview/references.md#silero-vad-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
