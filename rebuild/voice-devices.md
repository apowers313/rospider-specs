<!--
title: Voice devices
description: "Buy or replace, mount and connect the voice box or the microphone array -- the port name, every message byte by byte, the box's own firmware, sound, holes and tests."
part: rebuild
status: draft
order: 23
group: Hardware
-->
# Voice devices

A voice device lets a person walk the robot with spoken orders. It hears the wake word, the phrase that makes it listen, and reports to the computer over USB. Two kinds exist, and the robot takes one of them. The WonderEcho Pro, a box, recognizes the orders itself and sends numbers. The six-microphone array sends sound, and the computer recognizes the words in it. You buy the device; for the box you also make firmware with the right words. The [voice programs](voice-programs.md) depend on its messages. Nothing else needs it, so leave it out of the first robot.

This page rests on the robot's own programs and rule file and on the maker's documents, all of them read. No voice device was connected to the examined robot, so nothing here was tried. Sizes marked "(model)" were worked out from the drawing of the body in the maker's robot model.

Read first: [small devices](small-devices-integration.md), which shows this device among the others.

<!-- BEGIN GENERATED hazards id=voice-device-moves-robot form=short -->
- HAZARD: If the maker's voice device is plugged in, every start of the robot also starts a program that walks on spoken words. ([full text](../api/using-display-and-controls.md#spoken-orders))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=spoken-walk-loses-its-stop form=short -->
- HAZARD: With the WonderEcho Pro, the order "come here" during a spoken walk leaves the robot walking without end. ([full text](voice-programs.md#turning-to-the-voice))
<!-- END GENERATED -->

The drawing shows what each kind sends. Both use a serial line. An order to the box arrives there as a number, while an order to the array arrives as sound.

```mermaid
flowchart TB
  BOX["WonderEcho Pro"]
  ARR["Six-microphone array"]
  PORT["Serial port<br/>/dev/ring_mic"]
  CARD["Sound card<br/>XFMDPV0018"]
  READ["Reader programs"]
  REC["Recognition of<br/>the words"]
  WALK["Voice walking program"]
  BOX -->|"5 bytes for<br/>each word"| PORT
  ARR <-->|"frames: wake word,<br/>direction, commands"| PORT
  ARR -->|"sound"| CARD
  PORT --> READ
  CARD --> REC
  REC -->|"text"| READ
  READ -->|"text, direction"| WALK
```

## How it works: the order "go forward"

You say the wake word and then "go forward" to the WonderEcho Pro. The box recognizes both by itself. For the order it sends the five bytes `AA 55 00 01 FB` over its serial line, and `01` stands for "go forward". A reader program on the computer finds the port under the name `/dev/ring_mic`, looks the number up and passes the text on. The voice walking program makes a walk of it.

The array does less by itself. It recognizes only the wake word, and reports it together with the direction of the voice. The order then travels as sound through the sound card, and a closed library on the computer recognizes it. From the text on, the way is the same.

This has three consequences. Without the name `/dev/ring_mic` the robot's programs do not find the device at all. With the box, its firmware and the robot's program must agree on the numbers, or the robot does something other than what you said. And only the array can say where a voice came from.

How this is known: the robot's own programs, read, not tried.

## What you need

Choose one of the two devices. The examined robot's kit, the Advanced kit, holds the box.

| Part | What to get | How sure |
|---|---|---|
| Voice box | WonderEcho Pro (Advanced kit) with USB-C cable of 280 mm and four M4 x 10 screws | the maker's document |
| Or: microphone array | ring of six microphones (Ultimate kit) with four M4 x 16 screws, sold as [6-Microphone Far-Field Array Module](../overview/references.md#maker-six-microphone-product-page) with its housing: order number 21090477 without, 21090478 with a USB sound card and loudspeaker | the maker's document; that the shop's ring is the kit's is inferred from the same sizes |

Do not take the maker's [WonderEcho](../overview/references.md#maker-wonderecho-product-page) without "Pro" (order number 21090150) for the box: it has the same speech chip, but it is a small module of 48 x 24 mm that speaks over I2C through four wires. A search of the maker's shop on 2026-12-29 did not show the Pro alone, so ask the maker for it.

Sound card and loudspeaker of the array you need only for [spoken answers](#sound-and-place-of-the-array). To write firmware into the box you need a Windows computer.

Either device appears to the computer as two things, a sound card and a serial port. In its housing it needs one USB socket. The bare boards of the array need two, one for each.

How this is known: the maker's [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) pages 24 to 27, and the shop's page.

## The name `/dev/ring_mic`

The first thing to get right is the name of the port, because the robot's programs look for `/dev/ring_mic` once, at the start.

HAZARD: with that name present, every start of the robot also starts a program that walks on spoken words. Do not create it for tests on a standing robot.

The name comes from `/etc/udev/rules.d/xf_mic.rules` on the examined robot, a rule file that tells Linux how to name a device. It does three things: it gives the name to any serial port behind a further hub in USB socket `1-2.3`, the same for `1-2.4`, and it opens every port `ttyUSB*` to all users (mode 0666, group `dialout`). Socket `1-2.3` is the upper right one with the control board; by the manual the voice device goes into the lower right one.

A port directly in the socket does not match, because the pattern asks for one more dot and number. A box with a sound card and a serial chip on one cable needs a hub inside, so it should match (inferred, not tried). If the name does not appear, or if you connect a plain USB serial adapter as a substitute, match the serial chip's number instead: `1a86:7523` for a CH340. By the maker's guides both devices have a CH340 (the number for the box is inferred).

Leave the Ubuntu package `brltty` out of your system. It takes such serial chips for Braille displays, and the maker's microphone lesson names it as the cause when the port vanishes. It is installed on the examined robot.

The serial line runs at 115200 bits a second, 8 data bits, no parity, 1 stop bit, opened with its control lines RTS and DTR off.

How this is known: the rule file and the programs, read; the rest from the maker's guides and [microphone lesson](../overview/references.md#maker-ring-microphone-lesson).

## WonderEcho Pro: five bytes for each word

Once the port is found, the box is the simpler of the two devices to read. It sends one of these messages for each word heard:

| Bytes | Meaning |
|---|---|
| `AA 55 03 00 FB` | the wake word; this code is fixed |
| `AA 55 02 00 FB` | fallen asleep again |
| `AA 55 00 nn FB` | command number `nn`, from `01` |

The line works both ways. When the box **receives** one of the codes that its firmware holds, it speaks the phrase stored with it. On hearing a word it speaks only if the firmware was made so. The published English word list has every phrase set to speak on receipt only. The robot's programs send nothing.

The robot's program expects these numbers:

| `nn` | Word (English) | `nn` | Word (English) |
|---|---|---|---|
| `01` | go forward | `05` | move left |
| `02` | go backward | `06` | move right |
| `03` | turn left | `07` | dance |
| `04` | turn right | `08` | come here |

### Make its firmware

The published English firmware gives the numbers [other words](../hardware/sound.md#words-of-the-wonderecho-pro), so for spoken walking you make your own. The two files in the maker's [factory folder](../overview/references.md#maker-wonderecho-pro-factory-firmware-folder) do not fit either, because their walking words have other numbers.

They know 31 orders, from "pick a carrot" as `01` to "navigate and transport" as `1F`. The words for walking are the same in the English and in the Chinese file:

| `nn`, hexadecimal | Word | `nn`, hexadecimal | Word |
|---|---|---|---|
| `14` | go forward | `17` | turn right |
| `15` | go backward | `18` | stop |
| `16` | turn left | `1A` | come here |

With such a file in the box the robot's program would take "pick a carrot" for "go forward" (inferred). If you write the reader yourself, you can also go the other way: leave the factory file in the box and let your program translate these numbers. Moving sideways and dancing are then not among the words. In the English file "come here" most likely arrives as `18`, like "stop", because the word list gives both the same number of the meaning, and the file does not hold the bytes with `1A`. So test it before you use it.

To make your own firmware, follow the steps below, which nobody has tried for this robot. Use the chip maker's [web site](../overview/references.md#chipintelli-voice-platform) with an account of your own, as the maker's [guide](../overview/references.md#maker-wonderecho-pro-firmware-guide) shows. Under the platform's functions open "In-depth development of product firmware and SDK", make a new project and choose:

1. Product type "General", then "Smart Control Hub"; the solution "Single microphone offline serial port transparent transmission"; chip CI1302; language English.
2. Echo cancellation on. Clock from the internal oscillator. Baud rate calibration off.
3. UART1 (its printed messages) and UART0 (the words) as open drain with an outside pull-up to 5 V; UART0 at 115200. Then an English voice for the phrases.
4. Upload the word list, submit, wait some minutes and download the file.

Make the word list from the maker's [spreadsheet](../overview/references.md#maker-wonderecho-pro-command-words), because its heads and some cells are Chinese and must stay so. It has one row for each word and seven columns:

| Column | Holds | For "go forward" |
|---|---|---|
| A | number of the meaning, from 1; two wordings of one meaning share it | 2 |
| B | the word, capitals joined by hyphens | `GO-FORWARD` |
| C | kind, picked from the cell's list: the first entry is "wake word", the second "command word" | second entry |
| D | the phrase to speak | your choice; the maker repeats the word in small letters |
| E | when to speak: the first entry of the cell's list is "when heard", the second "only when the bytes of column G arrive" | second entry, as in the maker's list |
| F, G | bytes to send, bytes to obey | `AA 55 00 01 FB` in both |

Row 1 is the wake word with `AA 55 03 00 FB`; the sheet spells it `HELLO-HI-WONDER`, the guide `HELLO-HIWONDER`. A longer list in the guide's picture also has `01 00` for a greeting and `02 00` for going to rest.

HAZARD: Writing replaces the program in the box, and a wrong file or a broken-off write can leave the box silent. Whether the program that it came with can be read out and saved is not known, so do it only if you can do without the box as delivered. Do it at a PC, with the box unplugged from the robot and no other device with a serial port plugged in, so that nothing else can be written, and leave the cable alone until the program has ended.

Write the file with the Windows program `PACK_UPDATE_TOOL.exe` of the maker's [flashing guide](../overview/references.md#maker-wonderecho-pro-flashing-guide): choose the chip and the file, choose the port (CH340), press the button `RST` on the module (not tried). If it fails, write again. The nearest way back is a file that the maker publishes, which may not be the one that your box held.

### Sound and place of the box

The box's sound card is listed as `USB PnP Audio Device`. The maker's test records 16-bit samples, low byte first, at 16000 a second with two channels straight from the card, so the microphone has that format itself. It plays the file back with plain `aplay`, which converts, so the loudspeaker's own format is not known.

The robot's programs play their answers to the default device of the sound service, and nothing at the start makes the box that device. After you plug it in for the first time, run the [sound device script](helper-scripts-spare-files.md#the-sound-device-script) once and play a file with `aplay`. If you hear nothing, look at [where spoken answers go](../hardware/sound.md#where-spoken-answers-go).

The box is screwed to the four inner M4 holes of the top plate. The robot model has no such holes. Their places were [read off the maker's pictures](frame-body-parts.md#top-plate-as-the-robot-model-draws-it), within about 1 mm: 32 mm apart along the robot and 64 mm across it, over an opening in the plate for the cable. That is a rectangle about twice as long as wide. Measure the holes of your box before you drill.

How this is known: the robot's program `wonder_echo_pro_node.py` and the class `WonderEchoPro` of the maker's speech package, read; the maker's [WonderEcho Pro introduction](../overview/references.md#maker-wonderecho-pro-introduction) page 3, word list and guides. The numbers of the factory files are from the two word lists in their folder; the English list agrees with the words and bytes found in its firmware file, the Chinese one with the bytes.

## Six-microphone array: framed messages

The array is a ring with six microphones and a processing board named R818. Its serial line carries more than the box's: the direction of the wake word, and commands to the array. So every message, in both directions, has a frame:

| Byte | Content |
|---|---|
| 0, 1 | `A5 01` |
| 2 | kind: `01` greeting, `05` command to the array, `04` message from the array, `FF` "received" |
| 3, 4 | number of data bytes, low byte first |
| 5, 6 | the programs send `00 00`; meaning not known |
| from 7 | data; JSON text for kinds `04` and `05` |
| last | the number that makes the sum of all bytes, this one included, a multiple of 256 |

### Send a command

A command always follows a greeting:

1. Send the greeting `A5 01 01 04 00 00 00 A5 00 00 00 B0`.
2. Wait for a frame of kind `FF`. If another kind comes, read it to its end, wait 0.1 s and greet again.
3. Send the command, and take the next frame of kind `04` as the answer.

Three commands are known:

| Data of a command | Effect |
|---|---|
| `{"type": "version"}` | asks for the version |
| `{"type": "switch_mic", "content": {"mic": "mic6_circle"}}` | sets the kind of array; also `mic6` and `mic4` for straight ones |
| `{"type": "wakeup_keywords", "content": {"keyword": "...", "threshold": "500"}}` | sets the wake word. The program then waits 30 s |

### Read the wake word and its direction

When the array hears the wake word, it sends a frame of kind `04`. Its JSON has a field `content`, in which a field `info` holds JSON again, as text; there `ivw`, `angle` is the direction `a` in degrees. The program cuts `a` to a whole number, then publishes true on `/awake_node/awake_flag` and `p = (600 - a) mod 360` on `/awake_node/angle`.

A picture in the maker's lesson shows a report of a real array, so its form is known. The table lists the fields in their order. Only `angle` matters to the robot's programs:

| Where | Fields, in order |
|---|---|
| outermost | `content`, then `type` with the text `aiui_event` |
| in `content` | the numbers `arg1` (1), `arg2` (0) and `eventType` (4); `info`, a text; `result`, the wake word |
| in `info` | `ivw` and `gender_age` |
| in `ivw` | the numbers `start_ms`, `end_ms`, `beam`, `physical`, `score`, `power` and `angle`, the last three with a decimal point (`80.0`); then `keyword`, the wake word |
| in `gender_age` | `child`, `middle`, `old`, `female`, `male`: shares from 0 to 1, each as a text |

There are no blanks after commas and colons. Such a report has about 400 bytes, 35 ms on the line. The picture shows the text only, so the bytes 5 and 6 of a real frame are still not known. A command is answered in the same way, with the fields `code` (0 for success), `content` (a text such as `keyword changed`) and `type` (the type of the command).

The voice walking program takes `p` = 90 as straight ahead and larger numbers as to the right. So mount or number a substitute so that it reports `a` = 150 for a speaker in front of the robot.

A substitute must also keep the order of the text, because the maker's program does not read it as JSON at once. It first cuts out the part from `{"content` to `aiui_event"}` and undoes the inner quotes. So `content` must be the first field and `"type": "aiui_event"` the last, and `info` must be text with its quotes escaped, as in this example for 60 degrees: `{"content": {"info": "{\"ivw\": {\"angle\": 60}}"}, "type": "aiui_event"}`. The program must publish 180 for it.

### Sound and place of the array

The orders after the wake word arrive as sound. The array's card is named `XFMDPV0018`, device 0: one channel, 16-bit, 16000 a second. The recognition of the words runs on the computer in a closed library, see [software without source](software-without-source.md).

The array has no loudspeaker. For spoken answers add a driver-free USB sound card with a small loudspeaker on its two contacts, as the maker's lesson (section 7) and shop have it.

Its housing goes on the four outer holes of the top plate, 100.0 x 48.1 mm apart, at x = -89.7 and 10.3, y = -24.0 and 24.1 in `base_link`, the [frame of the body](../overview/conventions.md#body-axes) (model). Those holes are 3.4 mm in the model, the core size of an M4 thread.

How this is known: the robot's programs `awake_node.py` and `voice_control_move.py`, read; the maker's [microphone lesson](../overview/references.md#maker-ring-microphone-lesson) pages 5 to 29 and 56; the form of a report and of an answer from its pictures on page 29.

## Check your copy

These tests show whether the port, the bytes and the angle are right before any program walks on them. Put the robot on a stand and stop its programs. The version frame and the angles were worked out from the rules above; nothing was sent to a device.

| Test | Expected |
|---|---|
| WonderEcho Pro: open its serial port at 115200 and say the wake word | `AA 55 03 00 FB` |
| Array: build the frame of the version question | `A5 01 05 13 00 00 00 7B 22 74 79 70 65 22 3A 20 22 76 65 72 73 69 6F 6E 22 7D A0` |
| Array: raw angles 0, 60, 150 and 270 | published angles 240, 180, 90 and 330 |

## What to copy and what not

Copy the eight numbers of the words and the sense of the angle, because the voice walking program counts on both.

Do not copy the way the box is read, because **half of the spoken words can get lost.** The program for the WonderEcho Pro empties its input, listens for 20 ms and, if nothing came, sleeps 20 ms. A word that arrives during the sleep is thrown away by the next emptying (inferred from the code, not tried). Empty the input once at the start, and then read without a sleep.

**Next:** [voice programs](voice-programs.md), to write the programs that obey the words, or [wiring harness](wiring-harness.md), for the cable.

## Open questions

These gaps matter if you mount an original box on a plate of your own, or make a device that the examined robot's rule file shall recognize.

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-measure): **WonderEcho Pro:** size of the WonderEcho Pro, the spacing of its four holes and of the inner holes in the top plate.
- TODO(robot-on): **The name `/dev/ring_mic`:** with the robot on a stand and its programs stopped, plug the WonderEcho Pro in and save `lsusb -t`, `arecord -l`, `aplay --dump-hw-params` and whether `/dev/ring_mic` appears. This settles its USB numbers, whether it has a hub, and its sound formats.
- TODO(ask-maker): **What you need:** the order number of the WonderEcho Pro, and which words the firmware of a delivered box holds.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): pages 24 to 27
- [Hiwonder's six-microphone lesson](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#Voice%20Control%20Basic%20Lesson%20%28Ring%20Microphone%20Array%29.pdf) ([details](../overview/references.md#maker-ring-microphone-lesson)): pages 5 to 29 and 56
- [WonderEcho Pro introduction](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#01%20Introduction%20to%20WonderEcho%20Pro.pdf) ([details](../overview/references.md#maker-wonderecho-pro-introduction)): page 3
- [WonderEcho Pro: writing its firmware](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#02%20Firmware%20Flashing.pdf) ([details](../overview/references.md#maker-wonderecho-pro-flashing-guide))
- [WonderEcho Pro: making its firmware](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#03%20Firmware%20Creation.pdf) ([details](../overview/references.md#maker-wonderecho-pro-firmware-guide))
- [WonderEcho Pro command words](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#Command%20Word%20Broadcast%20Protocol%20English%20Template.xlsx) ([details](../overview/references.md#maker-wonderecho-pro-command-words))
- [WonderEcho Pro factory firmware folder](https://drive.google.com/drive/folders/1Na86By9er9Jj1_1YXz3sxAwePrIgSUcN) ([details](../overview/references.md#maker-wonderecho-pro-factory-firmware-folder))
- [Hiwonder's small voice module](https://www.hiwonder.com/products/wonderecho) ([details](../overview/references.md#maker-wonderecho-product-page))
- [Hiwonder's six-microphone array](https://www.hiwonder.com/products/6-microphone) ([details](../overview/references.md#maker-six-microphone-product-page))
- [Chipintelli's firmware web site](https://aiplatform.chipintelli.com/home/index.html) ([details](../overview/references.md#chipintelli-voice-platform))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
