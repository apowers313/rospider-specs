<!--
title: "Voice programs: tests"
description: "How to check a copy of the voice programs without a voice unit or a robot -- bytes and texts, angles, replies of the recognizer, and which walk each order must send."
part: rebuild
status: draft
order: 90
group: Examples, voice and large models
-->
# Voice programs: tests

These tests tell a wrong copy of the [voice programs](voice-programs.md) from the original. Those programs turn spoken orders into walks, and a walk ends only because the copy ends it.
So test your copy before it meets a robot. You need neither a voice unit nor a robot: small stand-ins of your own take the place of the serial port, the sound and the neighboring programs. Remember that the
original has faults, and that a good copy differs from it where a row says so.

The expected values come from the maker's four Python programs, run on a PC with stand-ins. The recognizer was not run, so its values follow from its code. Nothing here was tried on the robot or with a voice unit.

Read first: [voice programs](voice-programs.md), which holds the rules that are tested here and explains every name.

Do the walking tests with a stand-in for the walking program (`/controller`), **not on a robot**, because each order that they send is a real walking command. The stand-in offers `/controller/set_pose_1` and records the topics.

The drawing shows the set-up for the walking part. You see both ends of your copy, and nothing in it can walk.

```mermaid
flowchart LR
  T[your test] -->|voice_words, angle| M[your copy of<br/>voice_control_move]
  M -->|velocity, stance| C[stand-in for the<br/>walking program]
  M -->|name of an answer| P[stand-in for<br/>voice_play]
  C -->|record with times| T
  P -->|record with times| T
```

## How a test works

Try each program alone, in the order in which an order passes them. Take the order "turn left" at the walking part. The test publishes `turn left` on `/asr_node/voice_words`. The copy must first ask for the answer
`turn_left`, then publish one velocity, and 4.0 s later one stance. The times count as much as the values, because the stance is the only thing that ends the walk. So let every stand-in write down when something came.

## The reader for the box

The first test needs only a serial line. Join a pair of pseudo terminals, two serial ports made of software, and give one end to the program as `port`. Send each packet several times, 65 ms apart, because the original can miss one:

| Bytes sent | Text published with `ASR_LANGUAGE` = `English` |
|---|---|
| `AA 55 00 01 FB` | `go forward` |
| `AA 55 00 08 FB` | `come here` |
| `AA 55 00 09 FB`, a number without a word | `aa550009fb` |
| `AA 55 02 00 FB` | the bytes `E4 BC 91 E7 9C A0 28 53 6C 65 65 70 29` |
| `AA 55 03 00 FB` | the bytes `E5 94 A4 E9 86 92 E6 88 90 E5 8A 9F 28 77 61 6B 65 2D 75 70 2D 73 75 63 63 65 73 73 29` |

The last two are the reports "fallen asleep" and "wake word heard" in UTF-8. Send the numbers `01` to `08` in this way too, once with `Chinese`, and compare with [the number table](voice-programs.md#what-the-words-look-like).

Then send `AA 55 00` and directly after it `AA 55 00 02 FB`. In yours `go backward` must come, whatever you do with the short piece. The original publishes `aa5500aa55` instead and loses the order.

## The three programs for the array

The array's way has three programs, and each has a test of its own.

### `awake_node`: angles and frames

Reported angles 0, 60, 150, 240 and 270 must be published as 240, 180, 90, 0 and 330.

Then feed a whole report in the form that [a real array sends](voice-devices.md#read-the-wake-word-and-its-direction). The text below, on one line and without blanks except in the wake word, has 362 bytes. Its frame begins with `A5 01 04 6A 01 00 00` and ends with the checksum `A7`. True and then 160 must be published:

```
{"content":{"arg1":1,"arg2":0,"eventType":4,"info":"{\"ivw\":{\"start_ms\":1000,\"end_ms\":2000,\"beam\":1,\"physical\":1,\"score\":900.0,\"power\":1000000.0,\"angle\":80.0,\"keyword\":\"hello hi wonder\"},\"gender_age\":{\"child\":\"0.1\",\"middle\":\"0.7\",\"old\":\"0.2\",\"female\":\"0.5\",\"male\":\"0.5\"}}","result":"hello hi wonder"},"type":"aiui_event"}
```

Send the same frame at the speed of the line, a byte every 87 microseconds, ten times and 1 s apart. Your copy must publish ten times. The original can lose some, because it stops reading after 20 ms. Last send the frame without its second half, wait 1 s and send a whole one: the whole one must still count.

Now compare the frame that sets the wake word. For the wake word `hello hi wonder` with the threshold 500 it has 98 bytes, begins with `A5 01 05 5A 00 00 00` and ends with the checksum `F3`. With
`xiao3 huan4 xiao3 huan4` it has 106 bytes, begins with `A5 01 05 62 00 00 00` and ends with `B7`.

### `asr_node`: when it asks again

This test shows whether the copy stops listening at the right moment. Offer your own `/voice_control/get_offline_result` and `/awake_node/init_finish`, and publish true on `/awake_node/awake_flag`. The request must hold 1, 18 and 15 with the launch file's values. What follows depends on the answers of your service:

| Your answers | Expected |
|---|---|
| `ok` with the text `dance` | `dance` is published once, and no further request comes |
| always `fail` | exactly 15 requests come, with the three reports after the 5th, 10th and 15th |
| three times all texts empty, then `ok` | four requests come, and only the last text is published |
| four times `fail`, then `ok`; after a new wake word always `fail` | five requests, then 15 more; the count of failures began anew |
| none at all | in yours an error after the longest wait, and a new request at the next wake word; the original waits for good |

The report "wake word heard" comes before all of these, once for each true on `/awake_node/awake_flag`.

### `voice_control`: how it judges an answer

Feed the part that judges the answer with a text of your own. The phrase `turn|left` with confidence 18, inside more than 250 bytes, gives `ok` and `turn left` at the threshold 18, and `fail` at 19. A text of 250 bytes gives `fail`. With two `<focus>` parts the first counts.

Then make two requests with a stand-in for the wrapper library that answers the first and gives nothing for the second. The second must give `fail`, not the first phrase again.

Let the same stand-in set `whether_finised` to 1 at the third piece of sound, and never set it back, as the original library does. Both requests must then record three pieces. A copy that waits for the library to set it back records only one piece the second time, and understands no order any more.

## The walking part

Both ways end in `voice_control_move`, and here a mistake would move a robot wrongly. Send the text `turn left`. One velocity with angular.z = 0.3 must come, and 4.0 s later one stance with time 1. In 4 s that is 1.2 rad (69 degrees), and 0.2 m for a straight order, as commanded. What the real robot covers was not measured.

Do the same with the other five walks, and compare the name of the answer, the axis and the sign with [the table of orders](voice-programs.md#the-obeying-thread). Compare every field of the stance too, because a stance with another gait number would be a step.

For `come here` the side and the time must fit the angle that came before:

| Angle received | Turns | By | For |
|---|---|---|---|
| 0 | left | 90 degrees | 5.24 s |
| 60 | left | 30 degrees | 1.75 s |
| 90 | left | 0 degrees | 0 s; in the original the velocity 0.3 and the stance at once, in yours better [only the stance](voice-programs.md#turning-to-the-voice) |
| 150 | right | 60 degrees | 3.49 s |
| 269 | right | 179 degrees | 10.41 s |
| 270 | left | 180 degrees | 10.47 s |
| 359 | left | 91 degrees | 5.29 s |

The last cases tell whether the order of the steps is right. Give each sound a length of 0.2 s in a stand-in for `voice_play`:

| Texts sent | Expected |
|---|---|
| `go forward`; 1 s later `move right` | sound `go`, velocity 0.05 ahead, sound `move_right`, 0.2 s later linear.y = -0.05, 4.0 s after that one stance |
| `go forward`; 0.1 s later `turn left` | the second is lost: one velocity, one stance |
| `move left`; 1 s later `aa550009fb` | in the original also a velocity of zero after 1 s; in yours better nothing. The stance comes 4.0 s after the first velocity in both |
| the angle 60, `come here`; after the stance `come here` again, without a new angle | yours turns 1.75 s both times; the original 1.75 s, then 3.49 s |
| `ASR_LANGUAGE` = `English`, the Chinese text for turn left | it is obeyed |
| `ASR_LANGUAGE` = `Chinese`, the text `go backward` | it is not obeyed |
| `go forward`; 1 s later `dance` | in the original sound `dance`, the motion `twist`, a velocity of zero, and a stance once the 4 s of the walk are over; in yours sound `dance`, a stance, 1 s later the motion, then one more stance and no velocity |
| `dance`, when no walk is under way | in yours sound `dance`, the motion, one stance; the original also sends a velocity of zero before the stance |
| the report "wake word heard", when no walk is under way | sound `awake`; in the original also a velocity of zero and a stance, in yours nothing more |
| the report "fallen asleep" | one beep: 1000 Hz, on 0.1 s, off 0.01 s, once; the original also sends a velocity of zero and a stance |
| parameter `move` false, no order | no stance and no velocity, also when you end the program |
| parameter `move` true, no order | one stance right after the start |
| `turn left`, sent while the answer `running` is played at the start | it is obeyed; in the original only when that answer has ended |
| `move left`; 1 s later the program is ended with Ctrl+C | in yours one stance within 1 s; in the original none, so do not try it on a robot |
| the same, but Ctrl+C falls into the answer to a second order | in yours the same; use your real sound player for this one, because [the player](speech-package.md#sound-files-and-volume) can hold the signal back |
| `come here` during a walk, when no angle has come | the walk still ends with its stance; in the original it never does |

The last row matters most: the WonderEcho Pro never sends an angle, so with that unit a copy that fails here [walks on without end](voice-programs.md#turning-to-the-voice).

How this is known: the robot's four Python programs, run on a PC on 2026-12-29 with stand-ins for ROS, the serial port and the sound, gave the values of the box, of `awake_node` and `asr_node`, and of the walking part. Those of the recognizer follow from its code, which was not run. The long report was made for this page after the maker's picture; the original's steps, written again, give 160 for it. The dance was run with a stand-in for the player of motions. The rows on `move` and on Ctrl+C, and the row on a request without a reply, were read from the code.

**Next:** [speech and answers](large-model-programs.md), where a language model takes the place of the fixed orders, or [what a rebuild should not copy](voice-programs.md#what-a-rebuild-should-not-copy), for the faults behind the rows where a good copy differs.

## Open questions

The tests cannot show whether a real voice unit sends what the programs expect. What to measure with one is listed on [voice programs](voice-programs.md#open-questions).

## References

<!-- BEGIN GENERATED references -->
_Nothing cited yet._

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
