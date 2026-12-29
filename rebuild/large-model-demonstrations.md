<!--
title: "Large-model programs: the small demonstrations"
description: "How to write the 21 small programs that show the package speech -- models, services, pictures, sounds, the two dialogues, and tests."
part: rebuild
status: draft
order: 96
group: Examples, voice and large models
-->
# Large-model programs: the small demonstrations

Twenty-one small Python programs show what the package `speech` can do: listening, answering, seeing, speaking. Each shows one ability in a few lines, so they are the shortest way to try an account, a microphone
or a loudspeaker before you start the robot's spoken programs. They use no ROS and move nothing, and nothing on the robot depends on them. They stand in the folder `/home/ubuntu/large_models`, beside the workspace in the container.
Remember one thing: most of them send your text, voice or picture to an outside company as soon as they start.

This page rests on the examined robot's files, read completely. None was run, because no account and no voice unit was connected.
Read first: [speech package](speech-package.md), which holds every call that they make.

The drawing shows the two chains that the programs are made of. Only the dialogues use the whole upper one; every other program shows one box of it, or the lower one.

```mermaid
flowchart LR
  W["voice unit:<br/>wake word"] --> L["listen:<br/>text of the sentence"] --> M["ask a<br/>language model"] --> S["speak<br/>the answer"]
  M -->|"dialogue with actions"| A["action_demo.py:<br/>print a word"]
  P["picture file"] --> V["ask a<br/>picture model"] --> D["print the answer,<br/>show the picture"]
```

## How it works

Take `openai_llm_demo.py`. It imports the names of the settings file `config.py`, makes one client object with the key and the address of the service, asks one question and prints the answer. Then it ends.

The others follow the same pattern with another object: a listener, a speaker, or a picture handed to the client. The dialogues join all of them in an endless loop that begins anew with each wake word, the phrase that makes the robot listen.

It follows that a key that is missing in `config.py` shows at once: the program ends with the error of the service. The robot's own spoken programs are harder to read in this respect, because there an error ends a thread and the robot only falls silent.

How this is known: the examined robot's files in that folder; the ends with an error are inferred.

## What you need

- The package [`speech`](speech-package.md), with `openai` and `dashscope`. The folder holds it as `speech_pkg`.
- Accounts of your own; the [table below](#what-each-one-shows) tells which.
- For the dialogues and `wakeup_demo.py` a voice unit, for speaking a loudspeaker, for the picture programs a screen.

Start each in the folder itself with `python3 <file>`, because they open `./resources/...` (not tried on the robot).

## The settings file

All programs read their keys and addresses from one file, `config.py` in the same folder. It has the names `api_key`, `base_url`, `llm_api_key`, `llm_base_url`, `vllm_api_key` and `vllm_base_url`. It sets the key of `dashscope` and `OPENAI_API_KEY`, and it also imports the class `OpenAI`.

The addresses are those of [the package's settings](maker-libraries-voice-helpers.md#shared-settings-large_modelsconfig): Alibaba Cloud for the first pair, OpenAI for the second, OpenRouter for the third. The keys are for you to enter.

How this is known: the names and addresses in the examined robot's `config.py`.

## What each one shows

Most demonstrations exist twice: once with Alibaba Cloud and Chinese texts, once with the international services. The second kind begins with `openai_`, but for one file. The table names each file with its model. Where it says "default", the program names no model, and the default of `speech` counts.

| Shows | With Alibaba Cloud | With the international services |
|---|---|---|
| one question: a text of 50 words on technology and life | `llm_demo.py`: `qwen-max` | `openai_llm_demo.py`: `gpt-4o-mini` |
| a long text about artificial intelligence, to be summed up | `llm_nlu_demo.py`: `qwen-max` | `openai_llm_nlu_demo.py`: `gpt-4o-mini` |
| two turns with a memory: a sad sentence, then a laughing one, with `llm_multi_turn(messages, model=)` | `llm_er_demo.py`: `qwen-plus`, then `qwen-max` | `openai_llm_er_demo.py`: `gpt-4o-mini` |
| describe `resources/pictures/test_image_understand.jpeg` | `vllm_understand.py`: `qwen-vl-max-latest` | `openai_vllm_understand.py`: `gpt-4o-mini` |
| read the words in a picture | `vllm_ocr.py`, `ocr.jpeg`: `qwen-vl-max-latest` | `openai_vllm_ocr.py`, `hello_world.jpg`: `gpt-4o-mini` |
| box all objects in `detect.jpg` and draw the boxes | `vllm_detect_demo.py`: `qwen-vl-max-latest` | `qwen_vllm_detect_demo.py`: `qwen/qwen2.5-vl-72b-instruct:free` |
| listen once and print the text | `asr_demo.py`: default, `paraformer-realtime-v2` | `openai_asr_demo.py`: `whisper-1`, with `threshold` 0.2, `prefix_padding_ms` 300, `silence_duration_ms` 800 |
| speak a greeting that offers help | `tts_demo.py`: default, `sambert-zhiming-v1`, at volume 80 | `openai_tts_demo.py`: `tts-1`, then more as described below |
| a dialogue without end: wake word, listen, ask, speak | `interaciton_demo.py`: `qwen-max`; lets the service search the web | `openai_interaciton_demo.py`: `gpt-4o-mini` |
| the same dialogue with actions | `agent_demo.py`: default, `qwen-max` | `openai_agent_demo.py`: `gpt-4o-mini` |

The spelling `interaciton` is the maker's. All programs that name `gpt-4o-mini` ask OpenAI, also those with a picture. Only `qwen_vllm_detect_demo.py` asks OpenRouter.

`openai_tts_demo.py` speaks its greeting two times, both with `tts-1`. The second time it names the voice `onyx`, speed 1.0 and an instruction to sound cheerful. Then it writes the greeting with `gpt-4o-mini-tts` and the same instruction to `resources/audio/tts_audio.wav`, without playing it.

Two files stand outside the pattern:

- `wakeup_demo.py`, the 21st, uses no model. It prints a line at each wake word of a **WonderEcho Pro**, one of the two voice units, at `/dev/ring_mic`, looking every 20 ms.
- `action_demo.py` is no demonstration. It holds the actions of the last dialogue: `forward`, `back`, `turn_left`, `turn_right` and `track(color)`. Each only prints its name, the last the color.

How this is known: the examined robot's files. The default models come from the public builds of [`speech`](speech-package.md#reference).

## The picture programs

The exact words of the questions do not matter, because nothing compares the answers. Three things do:

- The question about words in a picture asks for the words and nothing else.
- The one about objects goes out as the prompt, and the question itself is empty. It wants every object, corners in whole pixels, and exactly this form without any other text: `{"object1": [name, xmin, ymin, xmax, ymax], ...}`. The boxes are drawn in green, 2 pixels thick.
- All pictures go out in the size of the file.

They print the answer and show the picture in a window named `image` until a key is pressed.

The four pictures come with the container and are not in the maker's public code, so use your own: a scene, one with Chinese and one with English writing, and one with several objects. These files lie in `resources` on the examined robot; their sizes and content were not read:

| Folder | Files |
|---|---|
| `pictures` | `detect.jpg`, `hello_world.jpg`, `ocr.jpeg`, `test_image_understand.jpeg` |
| `audio` | `wakeup.wav`, `start_audio.wav`, `no_voice.wav`, `error.wav`; and `test.wav`, `test_recording.wav`, `tts_audio.wav`, which no demonstration opens to read |
| `audio/en` | `wakeup.wav`, `start_audio.wav`, `no_voice.wav`, `error.wav`, `record_finish.wav`, `start_track.wav`, `track_fail.wav` |

The sounds say the same as [those of the spoken programs](large-model-programs.md#the-sounds).

How this is known: the examined robot's files; the names of pictures and sounds: pending: reading of 2026-12-29, list of the files that the container adds to its image.

## The dialogues

Four programs hold a dialogue: `interaciton_demo.py`, `agent_demo.py` and their two `openai_` forms. They begin alike:

1. Open the voice unit as a WonderEcho Pro at `/dev/ttyUSB0`, not at `/dev/ring_mic`. For the six-microphone array put `CircleMic` in its place.
2. Make the listener, the speaker and the client. The two `openai_` forms call `update_session(model='whisper-1')`.
3. Set the volume to 80, play `start_audio.wav` and print `start...`.
4. Empty the port with `start()`, then look for the wake word every 20 ms.

The two plain dialogues give the model no instructions. After the wake word they play `wakeup.wav`, listen, ask, and speak the answer as it is, or play `no_voice.wav` if nothing was understood. They ask in different ways: `openai_interaciton_demo.py` calls `llm(text, model='gpt-4o-mini')` without a prompt. `interaciton_demo.py` calls `llm_origin` with a dictionary: `model` `qwen-max`, `messages` with the one message of the user, and `extra_body` with `enable_search` true. It speaks the text of the first answer, without the blanks at its ends.

An error in one round is printed, and the next round begins. Ctrl+C closes the voice unit and ends the program.

These four and `wakeup_demo.py` also switch a fan with `pinctrl FAN_PWM op dh` at the start and `pinctrl FAN_PWM a0` at the end. That does nothing on this computer, because the command belongs to the Raspberry Pi; leave it out.

### The dialogue with actions

This is the spoken example of the robot in its smallest form, with printed words in place of movements. The prompt describes a companion robot, the five actions above, a witty `response` of 5 to 20 words, and an empty list if no action fits. Let the model answer in JSON, in the form `{"action": ["forward()", "track('red')"], "response": "..."}`.

1. After the wake word play `wakeup.wav` and listen.
2. If nothing was understood, play `no_voice.wav` and wait for the next wake word.
3. Otherwise ask the model, and read the answer as in [the frame of the examples](large-model-programs.md#what-the-spoken-examples-have-in-common).
4. Speak `response` first, then do the actions in order. Without a `response` play `error.wav` and do nothing. The original hands the missing text to the speaker before it looks, so an error can come before the sound (inferred); look first.

In the original's prompt the second example also names an action `twist()`, which `action_demo.py` does not have. Leave it out, because there is no such action.

How this is known: the examined robot's four dialogue programs.

## Check your copy

The first two tests need neither an account nor a voice unit, because stand-ins answer in their place:

| Test | Expected |
|---|---|
| `openai_agent_demo.py` with a stand-in answer `{"action": ["forward()", "track('red')"], "response": "ok"}` | plays `start_audio.wav`; after the wake word `wakeup.wav`; speaks `ok`, prints `forward`, then `red` |
| the same, and the listener returns `False` | `wakeup.wav`, then `no_voice.wav`; the model is not asked |
| the same with the answer `{"action": ["forward()"]}` | `error.wav`; nothing is spoken and `forward` is not printed |
| `openai_interaciton_demo.py`, the listener returns `hello`, the stand-in answers `hi` | the model gets `hello`, no prompt and the name `gpt-4o-mini`; speaks `hi` |
| with an account: `openai_vllm_ocr.py` and a picture with one word | prints the word; the window closes at a key |

How this is known: worked out from the code, not run.

## What a rebuild should not copy

- The call of `pinctrl`.
- The fixed device `/dev/ttyUSB0`: take [`/dev/ring_mic`](../software/configuration.md#stable-device-names), which keeps its name when other devices are plugged in.

## What it must copy to stay compatible

Nothing on the robot calls these programs, so nothing must stay. Keep the file names if the maker's manual is to be followed.

**Next:** the [tests against the original](acceptance-tests.md) for the whole robot, or [Hiwonder's ready-made programs](../api/maker-applications.md) for how a user starts the spoken programs.

## Open questions

Only the sizes and the content of the pictures and sounds are open. They matter to nobody who uses files of their own.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The picture programs:** in the container, `find /home/ubuntu/large_models/resources -type f -printf '%s %p\n'`, for the sizes of the files.

</details>

## References

<!-- BEGIN GENERATED references -->
_Nothing cited yet._

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
