<!--
title: Sound
description: "The microphones and loudspeakers of the kits -- which kit has which device, how each connects, what sound a program can get from it, and how it is set up."
part: hardware
status: draft
order: 17
group: Sensors
-->
# Sound

A voice device lets the robot hear, and one of the two kinds also lets it speak. Which one you have depends on the kit: the Advanced kit holds the
WonderEcho Pro, a box with a microphone and a loudspeaker, and the Ultimate kit a ring of six microphones. The other kits have none, and without one
the robot hears nothing and can only beep. The maker's voice control and its spoken language-model programs need the device; walking and seeing do not.
It sits on the top plate and plugs into a USB socket of the [computer](computer.md). Remember one thing: a robot that is started with a voice device
plugged in can walk on words that somebody speaks near it.

This page rests on the maker's documents and on the programs of the examined robot, which were read. No voice device was connected to that robot, so
nothing here was heard, measured on a device or seen working.

<!-- BEGIN GENERATED hazards id=voice-device-moves-robot form=short -->
- HAZARD: If the maker's voice device is plugged in, every start of the robot also starts a program that walks on spoken words. ([full text](../api/using-display-and-controls.md#spoken-orders))
<!-- END GENERATED -->

## How a spoken order reaches the robot

The drawing shows that one voice device appears to the computer as two things: a serial port, which reports what was heard, and a sound card, which
carries the sound itself. A robot has only one of the two devices.

```mermaid
flowchart TB
  you([Spoken order])
  subgraph device [One voice device, on the top plate]
    box["WonderEcho Pro<br/>knows the words itself"]
    array["Six-microphone array<br/>finds the direction"]
  end
  subgraph computer [Computer]
    port["Serial port<br/>/dev/ring_mic"]
    card[Sound card]
    readers["Reader programs<br/>of the maker"]
    obey["Voice walking program<br/>voice_control_move"]
    yours[Your program]
    walk["Walking program<br/>/controller"]
  end
  you --> box
  you --> array
  box -- "5 bytes a word" --> port
  array -- "wake word, angle" --> port
  box <-- "sound, both ways" --> card
  array -- "sound, 1 channel" --> card
  port --> readers
  card -- "array only" --> readers
  readers -- "order as text" --> obey
  readers -- "order as text" --> yours
  card -- "recording" --> yours
  obey -- "walk, then stop" --> walk
```

Follow the order "go forward" with the WonderEcho Pro. You say the wake word first, the phrase that makes a device listen. A speech chip in the box
recognizes it, and then the order, without any help from the computer. For each word the box sends five bytes to the serial port. A reader program
turns them into text and publishes it on `/asr_node/voice_words`, a topic (a named stream of [ROS 2](../api/ros2-basics.md) messages). The voice
walking program takes the text from there and plays a spoken answer, which comes out of the box's loudspeaker. Then it has the walking program (`/controller`), which moves
the legs, walk for about four seconds and stop.

The six-microphone array does less by itself. It recognizes only the wake word, and reports from which direction it came. The order then travels as
sound through the sound card, and a speech library of the company iFLYTEK recognizes it on the computer. From the text on, the way is the same.

This has three consequences:

- Your program can listen to the finished text and need not know which device is fitted.
- The words of the WonderEcho Pro are part of its firmware (the program inside the box), so no setting on the robot changes them.
- Only the array can say where a voice came from.

How this is known: Hiwonder's code, the robot's own copies of the programs in `/home/ubuntu/ros2_ws/src/xf_mic_asr_offline`; not tried. The whole
story, with every text and time, is on [voice programs](../rebuild/voice-programs.md).

## At a glance

The two devices differ in what they can do, so check which one you have before you plan a program. The Starter and the Standard kit hold neither.

| | WonderEcho Pro | Six-microphone array |
|---|---|---|
| Comes with | the Advanced kit, which is the examined robot's | the Ultimate kit |
| What it is | a box with a microphone, a loudspeaker and a speech chip | a ring of six microphones on a processing board; no loudspeaker is listed for it |
| Recognizes the wake word | in the box | in the array |
| Recognizes the orders | in the box, a fixed list | on the computer, by iFLYTEK's library |
| Direction of the speaker | no | yes, once with each wake word |

The computer cannot stand in for either. It has no microphone and no loudspeaker, only sound over its HDMI socket. Any sound that the control board makes
itself comes from its [buzzer](display-and-controls.md#buzzer).

If you have the array and want spoken answers, you need a loudspeaker as well. The maker's
[lesson](../overview/references.md#maker-ring-microphone-lesson) section 7 adds a separate USB sound card with a small loudspeaker on its contacts, and
the maker's [shop](../overview/references.md#maker-six-microphone-product-page) sells the array with or without this pair. A USB sound card with any
small loudspeaker in a free USB socket does the job (not tried on the robot). The robot model of the Ultimate kit draws a
[box under the deck](mechanical.md#size-and-mounting-of-boards-and-parts) that is most likely this loudspeaker (inferred); where its cable goes is not
known.

How this is known: Hiwonder's document, the packing lists in the [manual](../overview/references.md#maker-manual-chapter-1) section 1.1.2. No sound device
was among the [USB devices of the examined robot](../evidence/2026-12-29-computer-and-container/usb-devices.txt) when they were read on 2026-12-29. The
computer's own sound devices were read on the same day.

## Before you use a voice device

Take these steps the first time you connect a device, because the words, the setting and the name of the port can all differ from what the robot's programs
expect. Nobody has tried them on the examined robot. The maker's own instructions are in [chapter 9 of the manual](../overview/references.md#maker-manual-chapter-9).

It matters when you plug the device in. `startup_check`, one of the programs that start with the robot, looks for the port `/dev/ring_mic` once. If the port is
there, it starts `startup_test.launch.py`, a launch file (a list of programs to start), which starts the reader programs and the voice walking program
`voice_control_move.py`. Without the port none of them starts.

With the WonderEcho Pro one order needs special care, also when you only try the words:

<!-- BEGIN GENERATED hazards id=spoken-walk-loses-its-stop form=short -->
- HAZARD: With the WonderEcho Pro, the order "come here" during a spoken walk leaves the robot walking without end. ([full text](../rebuild/voice-programs.md#turning-to-the-voice))
<!-- END GENERATED -->

1. **Put the robot on the floor with room around it, start it, and wait for its [beep](../software/startup.md).** By then the search for the port is over, so a
   device that you plug in now moves nothing until the next start (inferred).
2. **Plug the device into the lower right USB socket of the computer.** On the computer, `ls /dev/ring_mic` should print the name. If it does not, check the
   socket, then read [known limits](#known-limits): another program can take the port.
3. **With the WonderEcho Pro, find out which words it knows.** Open the port with a serial terminal that shows hexadecimal numbers, at 115200 bits a second. Say the wake word, then "go
   forward", and compare the number in the five bytes with the [table of words](#words-of-the-wonderecho-pro). If the numbers do not fit the robot's program,
   unplug the box, because it needs [other firmware](../rebuild/voice-devices.md#make-its-firmware) first. Close the terminal afterwards.
4. **Set `MIC_TYPE` to the device you have,** as [configuration](../software/configuration.md) describes: `xf` for the array, `WonderEchoPro` for the box. The
   examined robot is set to `xf`, although its kit holds the box, and with that setting the box is not obeyed.
5. **[Start the robot's programs again](../software/operations.md#start-the-robots-programs-again).** All joints move, so rest the body and the arm on a support as
   that section says. Voice control runs from this start on, so say no order while the robot stands there.
6. **After the beep, put the robot on the floor with free space on all sides, say the wake word, then "go forward".** By the code the robot answers, walks for about
   four seconds and stops by itself. If nothing happens, check `MIC_TYPE` first. The array also needs an account and a file from the maker of the speech library; see
   [maker applications](../api/maker-applications.md#voice-and-ai-programs).

If a walk does not end, follow the full text of the hazard above these steps, which tells how to stop it. To leave voice control out again, unplug the device; the next
start then does without it. Unplug it also before you put the robot on a table or work on it.

How this is known: [Hiwonder's code](../overview/references.md#maker-code), `src/bringup/bringup/startup_check.py` and
`src/xf_mic_asr_offline/launch/startup_test.launch.py`; the robot's copies do the same. The socket is from the maker's manual. The value of `MIC_TYPE` was
measured.

## Wake word and direction

Which words work depends on the device and on what was loaded into it. Both devices report what they recognize over their serial port at 115200 bits a second, and
the maker's programs expect that port under the name `/dev/ring_mic`.

### Words of the WonderEcho Pro

The wake word of the box, as set, is "hello hiwonder". Every message has five bytes: `AA 55 03 00 FB` for the wake word, `AA 55 02 00 FB` when the box falls
asleep again, and `AA 55 00 <number> FB` for an order.

The English firmware that the maker publishes for the box does not fit the robot's program. Both use the same eight numbers, but with other meanings. The firmware's words
are for a sorting arm:

| Number | The box hears, by the maker's [word list](../overview/references.md#maker-wonderecho-pro-command-words) | The robot's program takes it for |
|---|---|---|
| 1 | start color sorting | go forward |
| 2 | stop color sorting | go backward |
| 3 | track red object | turn left |
| 4 | track green object | turn right |
| 5 | track blue object | move left |
| 6 | stop tracking | move right |
| 7 | sorting red object | dance |
| 8 | sorting green object | come here |

So with this firmware "stop tracking" would make the robot step to the right (inferred). The maker's two [factory files](../rebuild/voice-devices.md#make-its-firmware) have yet other numbers. Which firmware is in the box that comes with the robot is not known. That is why
the steps above have you listen to its serial port before you let it move the robot. To change the words, you make new firmware on the chip maker's web site and write it from a Windows
computer, as the maker's [guide](../overview/references.md#maker-wonderecho-pro-firmware-guide) shows. How to make one with the right words is on
[voice devices](../rebuild/voice-devices.md#make-its-firmware).

### Wake word and angle of the array

The array wakes on "hello hi wonder", the English wake word in the maker's launch file. To write another one into it, start `mic_init.launch.py` with
`enable_setting:=true` and the new word as `english_awake_words` (not tried on the robot). It does not last, because every start of the robot with the array plugged in writes the word of the launch file back.

With each wake word the array also reports an angle. The reader program reverses its sense and shifts it by 240 degrees, as (600 - angle) modulo 360, and publishes
the result once on `/awake_node/angle`. The voice walking program takes 90 as straight ahead and larger numbers as to the right. So the angle is right only if the
array is mounted so that it reports 150 itself for a speaker in front of the robot. Whether the maker's mounting does that has not been tried.

How this is known: Hiwonder's code, the robot's `wonder_echo_pro_node.py` and `awake_node.py`, not tried; the words of the firmware from the maker's word list. The
messages of both devices, byte by byte, are on [voice devices](../rebuild/voice-devices.md).

## Sound in and out

If you want the sound and not the maker's recognition, use the device's sound card. No topic carries sound, so record it with ordinary Linux tools such as `arecord`.
Find the card with `arecord -l` and go by its name, because its number changes from computer to computer. Each row below is one stream of a device:

<!-- BEGIN GENERATED table file=data/hardware/sensor-streams.yaml columns=sensor,stream,read_through,format,known_by where=page:hardware/sound.md notes=no -->
| Sensor | Stream | Read through | Format | Known by |
|---|---|---|---|---|
| wonderecho-pro-microphone | Recorded sound | sound card listed as "USB PnP Audio Device", device 0 (Hiwonder's document) | 16-bit samples, low byte first | Hiwonder's document |
| wonderecho-pro-microphone | Sound played by the loudspeaker of the box | sound card listed as "USB PnP Audio Device", device 0 (inferred) | unknown (read it from the robot while it is switched on) | Hiwonder's document |
| wonderecho-pro-microphone | Wake word and recognized commands | /dev/ring_mic | 5 bytes for each word, at 115200 bit/s: AA 55 03 00 FB for the wake word, AA 55 02 00 FB for falling asleep, AA 55 00 and the number of the command and FB for a command | Hiwonder's code |
| six-microphone-array | Direction of the wake word | `/awake_node/angle` | std_msgs/msg/Int32: whole number | Hiwonder's code |
| six-microphone-array | Sound after noise reduction | sound device hw:CARD=XFMDPV0018,DEV=0 | 16-bit samples, low byte first | Hiwonder's code |
<!-- END GENERATED -->

Record 16000 samples a second from either device: two channels from the WonderEcho Pro, as in the maker's test, and one from the array. That one channel is finished
sound. The array's board has already joined its six microphones and reduced the noise, so this channel does not hold the sound of each microphone. Whether the array gives that in another way
is not known. To play sound on the box, use `aplay` as the maker's test does, because it converts the sound for you. The format that the loudspeaker itself takes is not known.

### Where spoken answers go

The maker's programs name no sound card when they play an answer. The sound goes to the default device of PulseAudio, the sound service of the computer's desktop session, and
nothing in the robot's start chooses that device. So an answer can end up at the HDMI socket, where nobody hears it. If you hear nothing, make the USB sound device the default
one. The maker's script `/home/ubuntu/ros2_ws/.set_default_device.sh`, run by hand in the container, is meant for this. Its choice of the output works by its text, but its choice of
the input is faulty; [the sound device script](../rebuild/helper-scripts-spare-files.md#the-sound-device-script) says what it does and how to repair it.

Two places set the volume. The script sets the output to 80 percent once. The voice programs set 80 percent again before every answer, on the first card whose name holds `USB Audio`
([the steps](../rebuild/speech-package.md#sound-files-and-volume)).

How this is known: the figures of the box from the maker's test on a Raspberry Pi, those of the array from the maker's code; the way of an answer and the volume from the maker's code and
speech package, read; none of it tried on the robot.

## Mounting and cable

Whichever device you use, it is screwed onto the robot's top plate, and each kind has its own four holes. The table gives the place; `base_link` in it is the
[frame of the body](../overview/conventions.md#body-axes), from which positions on the robot are measured.

<!-- BEGIN GENERATED table file=data/hardware/sensors.yaml columns=name,location where=page:hardware/sound.md notes=no -->
| Sensor | Location |
|---|---|
| Microphone of the WonderEcho Pro voice box | In the voice box, which is screwed to the four inner holes of the top metal sheet and has a loudspeaker as well. |
| Six-microphone array | Screwed to the four outer holes of the top metal sheet with four screws. The maker's robot model draws it there, with the middle of the ring 38.4 mm behind the origin of base_link and the ring board 110 mm above it. |
<!-- END GENERATED -->

The array's holes are 100.0 x 48.1 mm apart in the robot model. Those for the WonderEcho Pro are about 32 mm apart along the robot and 64 mm across it, read
off the maker's pictures [within about 1 mm](../rebuild/voice-devices.md#sound-and-place-of-the-box), so measure your box before you drill a plate of your own. The robot model does not tell which device a robot has: it always draws the six-microphone array on the body, whichever kit you have, and never the WonderEcho Pro.

One USB cable joins the device to the lower right socket of the computer and carries supply, sound and messages; [wiring](wiring.md) lists it. The array draws up to
400 mA at 5 V. What the box draws is not stated.

How this is known: Hiwonder's document, namely the [voice course](../overview/references.md#maker-manual-chapter-9) section 9.1, the manual and the lesson on the array;
the distances of the holes are from the maker's robot model.

## The maker's microphone software

Between the device and your program stand the maker's reader programs. They belong to one package of the robot's workspace, `xf_mic_asr_offline`, which holds one
program for the box and three for the array:

| Program | Device | What it does |
|---|---|---|
| `wonder_echo_pro_node.py` | WonderEcho Pro | turns the five bytes into the words of the command and publishes them |
| `awake_node.py` | array | reports the wake word and the angle; can set another wake word |
| `voice_control` | array | records 16 kHz sound with one channel and has it recognized by iFLYTEK's library, which is closed |
| `asr_node.py` | array | passes the recognized phrase on |

`ros2 launch xf_mic_asr_offline mic_init.launch.py`, in the container, starts the programs of one device (not tried on the robot). They publish what was heard and do
not make the robot walk, so this is the start for a program of your own. Use it when the robot was started without the device. If the device was plugged in at the start, the same
programs run already, and the voice walking program with them. The setting `MIC_TYPE` chooses the device: `xf` means the array, any other word the WonderEcho Pro.

How this is known: the package on the examined robot, read. What each program does step by step, with every text, wait and setting, is on
[voice programs](../rebuild/voice-programs.md).

## Settings

Besides `MIC_TYPE`, a few switches and files decide the language, the orders and where the sound goes. Look for your aim in the column "Effect". The two rows to check
first are `MIC_TYPE`, which has to fit your device, and `ASR_LANGUAGE`, which has to fit the language you speak:

<!-- BEGIN GENERATED table file=data/software/settings.yaml columns=name,shipped_value,effect where=subject:sound-and-voice -->
| Setting | Value as shipped | Effect |
|---|---|---|
| ASR_LANGUAGE | English | The language of the wake words, the spoken commands and the answers. Most programs look for the word Chinese only, so any other word acts as English. (Hiwonder's code) |
| ASR_MODE | not set | In the public code: whether speech is handled by services on the internet or on the robot. (Hiwonder's code) |
| MIC_TYPE | xf | Which program listens to the voice module. It has no effect while no voice module is connected. (Hiwonder's code) |
| PULSE_SERVER | unix:/run/user/1000/pulse/native | Sends the container's sound to the PulseAudio of the computer's desktop session. |
| AUDIODRIVER | alsa | Makes sox use the sound system ALSA. (inferred) |
| call.bnf | does not apply | Lists the spoken commands, in Chinese and English, that the offline recognition can understand. |
| config.py (language models) | does not apply | A Python module, not a YAML file. Chooses, by ASR_LANGUAGE, the services, models and voices for language, pictures and speech, and holds the paths of the spoken replies. Every name is on rebuild/maker-libraries-voice-helpers.md. |

- **ASR_MODE:** If you copy the public large-model packages onto the robot, add this switch too.
- **MIC_TYPE:** No voice module was connected on 2026-12-29.
- **PULSE_SERVER:** It works only while the computer's desktop session runs (inferred).
- **call.bnf:** A phrase in it does something only if a program waits for it. The walking program voice_control_move acts on go forward, go backward, turn left, turn right, move left, move right, dance and come here, but not on stop, which is in the list too.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

Another language changes what the robot's programs say and expect, but the WonderEcho Pro needs other firmware for it. Where each switch is set and how to change it is
on [configuration](../software/configuration.md). The ROS 2 parameters of the reader programs are on
[voice programs](../rebuild/voice-programs.md#topics-services-and-parameters-of-the-package).

How this is known: the values were read on the examined robot; the marks in the table say where an effect comes from. The parameters of the reader programs come from
the code, because none of these programs ran when the parameters of the running robot were read.

## Known limits

If spoken orders do nothing, look here. Check the setting first, because a wrong one gives no error message: `MIC_TYPE` names the array while the box is plugged in, and nothing
that you say is obeyed. The examined robot has that setting.

<!-- BEGIN GENERATED problems page=hardware/sound.md -->
### The microphone lesson prints a misspelled argument

- **Affects:** ring microphone, `mic_init.launch.py`
- **What you see:** The command for changing the wake word has no effect as printed: the lesson writes `enable_seting`.
- **What to do:** Write `enable_setting:=true`.
- **Known by:** Hiwonder's document
- **Evidence:** [maker-ring-microphone-lesson](../overview/references.md#maker-ring-microphone-lesson) page 53; robot:/home/ubuntu/ros2_ws/src/xf_mic_asr_offline/launch/mic_init.launch.py, enable_setting

### A program for Braille displays can take the voice device's serial port

- **Affects:** `/dev/ring_mic`, voice device
- **What you see:** After the voice device is plugged in, its port /dev/ttyUSB0 appears and is gone again, `/dev/ring_mic` is missing, and voice control does not start.
- **Why:** The Ubuntu package brltty takes serial chips of the kind that the voice devices use (CH340) for a Braille display. It is installed on the examined robot. (inferred)
- **What to do:** Remove the package brltty from a new system, because Ubuntu's desktop brings it. On a robot that shows this, remove the package, load the device rules again and plug the device in once more. Not tried on the examined robot.
- **Known by:** Hiwonder's document
- **Evidence:** [maker-ring-microphone-lesson](../overview/references.md#maker-ring-microphone-lesson) page 56

### The setting on the examined robot names another voice unit than its kit holds

- **Affects:** WonderEcho Pro, `MIC_TYPE`
- **What you see:** By the code nothing is obeyed after the WonderEcho Pro is plugged in and the robot started again: no spoken answer, no walk, no error message. The programs for the six-microphone array wait without end for an answer that the box does not give.
- **Why:** The robot's settings name the array (`MIC_TYPE` is `xf`), while the Advanced kit holds the WonderEcho Pro. The maker's manual leaves the choice to the owner.
- **What to do:** Choose the WonderEcho Pro in the maker's settings program, or set `MIC_TYPE` to `WonderEchoPro`, and start the robot's programs again. From then on the robot walks on spoken words.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/xf_mic_asr_offline/launch/mic_init.launch.py (inside the container); robot:/home/ubuntu/ros2_ws/src/xf_mic_asr_offline/scripts/awake_node.py, function send (inside the container); robot:/home/ubuntu/ros2_ws/.typerc inside the container; [maker-manual-chapter-11](../overview/references.md#maker-manual-chapter-11) pages 50 and 51
<!-- END GENERATED -->

Some voice programs also need the internet. Which ones use an online service is in the table of
[voice and AI programs](../api/maker-applications.md#voice-and-ai-programs).

## Reference

These are the complete tables behind the sections above, for looking up an exact name or figure.

### Specified performance

The maker states few figures for the two devices, and none was checked. The array's hearing distance is stated only as a maximum, 10 m. The maker's
[shop](../overview/references.md#maker-six-microphone-product-page) names 6 m and another current, 50 mA, for the ring that it sells alone, which may be a later version. The
limits of the array's supply are in the folded table below this one.

<!-- BEGIN GENERATED table file=data/hardware/sensor-specifications.yaml columns=sensor,quantity,typical,unit where=page:hardware/sound.md,kind:specified notes=no -->
| Sensor | Quantity | Typical or stated | Unit |
|---|---|---|---|
| wonderecho-pro-microphone | Loudspeaker power | 3.0 per channel into 4 ohms | W |
| wonderecho-pro-microphone | Supply voltage | 5 | V |
| wonderecho-pro-microphone | Connection | USB 2.0, works without a special driver | does not apply |
| six-microphone-array | Directions it hears | 360, with six microphones in one plane | degrees |
| six-microphone-array | Distance from which it picks up speech | does not apply | m |
| six-microphone-array | Supply voltage | 5 | V |
| six-microphone-array | Supply current | 300 | mA |
| six-microphone-array | Signal-to-noise ratio of a microphone | 65 | dB |
<!-- END GENERATED -->

<details>
<summary>All 8 figures with minimum and maximum, conditions, and where each is stated</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensor-specifications.yaml columns=sensor,quantity,minimum,typical,maximum,unit,known_by where=page:hardware/sound.md,kind:specified -->
| Sensor | Quantity | Minimum | Typical or stated | Maximum | Unit | Known by |
|---|---|---|---|---|---|---|
| wonderecho-pro-microphone | Loudspeaker power | does not apply | 3.0 per channel into 4 ohms | does not apply | W | Hiwonder's document |
| wonderecho-pro-microphone | Supply voltage | does not apply | 5 | does not apply | V | Hiwonder's document |
| wonderecho-pro-microphone | Connection | does not apply | USB 2.0, works without a special driver | does not apply | does not apply | Hiwonder's document |
| six-microphone-array | Directions it hears | does not apply | 360, with six microphones in one plane | does not apply | degrees | Hiwonder's document |
| six-microphone-array | Distance from which it picks up speech | does not apply | does not apply | 10 | m | Hiwonder's document |
| six-microphone-array | Supply voltage | 4.75 | 5 | 5.25 | V | Hiwonder's document |
| six-microphone-array | Supply current | 250 | 300 | 400 | mA | Hiwonder's document |
| six-microphone-array | Signal-to-noise ratio of a microphone | does not apply | 65 | does not apply | dB | Hiwonder's document |

- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/sensor-specifications.yaml columns=sensor,quantity,part_model,conditions,evidence where=page:hardware/sound.md,kind:specified notes=no -->
| Sensor | Quantity | Model the figure is for | Conditions | Evidence |
|---|---|---|---|---|
| wonderecho-pro-microphone | Loudspeaker power | WonderEcho Pro | does not apply | [maker-wonderecho-pro-overview](../overview/references.md#maker-wonderecho-pro-overview) section 10.1.2; [maker-wonderecho-pro-introduction](../overview/references.md#maker-wonderecho-pro-introduction) page 2 |
| wonderecho-pro-microphone | Supply voltage | WonderEcho Pro | does not apply | [maker-wonderecho-pro-overview](../overview/references.md#maker-wonderecho-pro-overview) section 10.1.2; [maker-wonderecho-pro-introduction](../overview/references.md#maker-wonderecho-pro-introduction) page 2 |
| wonderecho-pro-microphone | Connection | WonderEcho Pro | does not apply | [maker-wonderecho-pro-overview](../overview/references.md#maker-wonderecho-pro-overview) section 10.1.2; [maker-wonderecho-pro-introduction](../overview/references.md#maker-wonderecho-pro-introduction) page 1 |
| six-microphone-array | Directions it hears | does not apply | does not apply | [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.8.2.5, page 99 |
| six-microphone-array | Distance from which it picks up speech | R818 board with ring of six microphones | does not apply | [maker-ring-microphone-lesson](../overview/references.md#maker-ring-microphone-lesson) page 9 |
| six-microphone-array | Supply voltage | R818 board with ring of six microphones | does not apply | [maker-ring-microphone-lesson](../overview/references.md#maker-ring-microphone-lesson) page 7 |
| six-microphone-array | Supply current | R818 board with ring of six microphones | does not apply | [maker-ring-microphone-lesson](../overview/references.md#maker-ring-microphone-lesson) page 7 |
| six-microphone-array | Signal-to-noise ratio of a microphone | SPA1687LR5H-1, the microphone on the ring | does not apply | [maker-ring-microphone-lesson](../overview/references.md#maker-ring-microphone-lesson) page 10 |
<!-- END GENERATED -->

</details>

### Documents and full records

For the WonderEcho Pro, read the maker's [introduction](../overview/references.md#maker-wonderecho-pro-introduction), its
[overview](../overview/references.md#maker-wonderecho-pro-overview) section 10.1 and, for the speech chip, the
[CI1302 data sheet](../overview/references.md#chipintelli-ci1302-data-sheet). The array is described in the maker's
[ring microphone lesson](../overview/references.md#maker-ring-microphone-lesson), which lies in the robot's download folder.

<details>
<summary>The 2 devices as sensors: what each measures, documents and origin</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensors.yaml columns=name,measures,fitted,component,references,origin,known_by where=page:hardware/sound.md -->
| Sensor | Measures | On the examined robot | Part | Documents | Origin | Known by |
|---|---|---|---|---|---|---|
| Microphone of the WonderEcho Pro voice box | Sound, and by itself the wake word and fixed spoken commands. | in-kit-not-connected (measured) | wonderecho-pro | [WonderEcho Pro introduction](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#01%20Introduction%20to%20WonderEcho%20Pro.pdf) ([entry](../overview/references.md#maker-wonderecho-pro-introduction)); [WonderEcho Pro overview](https://wiki.hiwonder.com/projects/rosorin-pro/en/latest/docs/10_Voice_Control_Course.html) ([entry](../overview/references.md#maker-wonderecho-pro-overview)); [CI1302 data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20250312/A2B8D7B94FED1AA041D797E19C07503C.pdf) ([entry](../overview/references.md#chipintelli-ci1302-data-sheet)); [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([entry](../overview/references.md#maker-manual-chapter-9)) | off the shelf | Hiwonder's document |
| Six-microphone array | Sound from all directions, and the direction from which the wake word was spoken. | other-kit | six-microphone-array | [Hiwonder's six-microphone lesson](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#Voice%20Control%20Basic%20Lesson%20%28Ring%20Microphone%20Array%29.pdf) ([entry](../overview/references.md#maker-ring-microphone-lesson)); [Hiwonder's six-microphone package](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#xf_mic.zip) ([entry](../overview/references.md#maker-ring-microphone-package)); [JetRover voice chapter](https://wiki.hiwonder.com/projects/JetRover/en/jetson-orin-nano/docs/9.Voice_Control_Course.html) ([entry](../overview/references.md#maker-jetrover-voice-course)); [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([entry](../overview/references.md#maker-manual-chapter-9)) | unknown | Hiwonder's document |

- **Microphone of the WonderEcho Pro voice box:** Packed with the Advanced kit, which is the examined robot's kit. The computer's own sound devices are HDMI output and unused internal links; the computer has no microphone or loudspeaker.
- **Six-microphone array:** Packed with the Ultimate kit. It is made of two boards, a ring with six microphones and a processing board named R818 with software of iFLYTEK. The bare boards connect with two USB cables, one for sound and one for commands. In the robot's housing the manual shows only one cable, from a USB-C socket underneath to the lower right USB socket of the computer, so a hub probably sits inside (inferred). The maker does not name the manufacturer of the boards.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>The 2 devices as parts to buy: maker, model, documents and origin</summary>

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,made_by,model,references,origin,known_by where=page:hardware/sound.md -->
| Name | Made by | Model | Documents | Origin | Known by |
|---|---|---|---|---|---|
| WonderEcho Pro voice box | Hiwonder | WonderEcho Pro, speech chip CI1302 | [WonderEcho Pro introduction](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#01%20Introduction%20to%20WonderEcho%20Pro.pdf) ([entry](../overview/references.md#maker-wonderecho-pro-introduction)); [WonderEcho Pro overview](https://wiki.hiwonder.com/projects/rosorin-pro/en/latest/docs/10_Voice_Control_Course.html) ([entry](../overview/references.md#maker-wonderecho-pro-overview)); [CI1302 data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20250312/A2B8D7B94FED1AA041D797E19C07503C.pdf) ([entry](../overview/references.md#chipintelli-ci1302-data-sheet)); [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([entry](../overview/references.md#maker-manual-chapter-9)) | off the shelf | Hiwonder's document |
| Six-microphone array | unknown (photograph it during the teardown) | ring of six microphones with a processing board named R818 | [Hiwonder's six-microphone array](https://www.hiwonder.com/products/6-microphone) ([entry](../overview/references.md#maker-six-microphone-product-page)); [Hiwonder's six-microphone lesson](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#Voice%20Control%20Basic%20Lesson%20%28Ring%20Microphone%20Array%29.pdf) ([entry](../overview/references.md#maker-ring-microphone-lesson)); [Hiwonder's six-microphone package](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#xf_mic.zip) ([entry](../overview/references.md#maker-ring-microphone-package)); [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([entry](../overview/references.md#maker-manual-chapter-9)); [iFLYTEK speech library manual](https://www.xfyun.cn/doc/mscapi/Windows&Linux/wlapi.html) ([entry](../overview/references.md#iflytek-msc-api-documentation)) | unknown | Hiwonder's document |

- **WonderEcho Pro voice box:** Comes with the Advanced kit, the kit of the examined robot, but was not plugged in when the robot was read. The maker's introduction prints the chip as CL1302; its other documents and firmware names say CI1302.
- **Six-microphone array:** Comes only with the Ultimate kit; the examined robot has none. The maker's shop sells such a ring alone as order number 21090477, and as 21090478 with a USB sound card and loudspeaker. Its sizes are those of the lesson; its microphone type and current differ from the lesson's, so it may be a later version.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>The 5 streams: size, rate, range and the value for a missing reading</summary>

For sound, the rate is the number of samples per second.

<!-- BEGIN GENERATED table file=data/hardware/sensor-streams.yaml columns=sensor,stream,size,unit,rate_hz,no_reading_value,range where=page:hardware/sound.md -->
| Sensor | Stream | Size | Unit | Rate at the sensor (Hz) | Value for no reading | Range as delivered |
|---|---|---|---|---|---|---|
| wonderecho-pro-microphone | Recorded sound | 2 channels (Hiwonder's document) | does not apply | 16000 (Hiwonder's document) | none | unknown (read it from the robot while it is switched on) |
| wonderecho-pro-microphone | Sound played by the loudspeaker of the box | unknown (read it from the robot while it is switched on) | does not apply | unknown (read it from the robot while it is switched on) | does not apply | unknown (read it from the robot while it is switched on) |
| wonderecho-pro-microphone | Wake word and recognized commands | does not apply | does not apply | does not apply | none (Hiwonder's code) | the wake word, falling asleep, and 8 commands for moving |
| six-microphone-array | Direction of the wake word | does not apply | degrees | does not apply | none (Hiwonder's code) | 0 to 359 (Hiwonder's code) |
| six-microphone-array | Sound after noise reduction | 1 channel | does not apply | 16000 | none | unknown (read it from the robot while it is switched on) |

- **wonderecho-pro-microphone:** The box is a standard USB sound device. The figures come from the maker's test on a Raspberry Pi; the maker says that the same steps hold for its robots with a Jetson computer.
- **wonderecho-pro-microphone:** Sent when a word is heard. When the maker's voice program runs, it publishes the word as text on `/asr_node/voice_words`; that program does not run after a normal start. Read from the code; not tried, because no voice box was connected.
- **six-microphone-array:** Sent once for each time the wake word is heard, together with a true on `/awake_node/awake_flag`. Only when the maker's voice program runs with the array chosen. The maker's voice walking program takes 90 as straight ahead and larger numbers as to the right; with an array it has not been tried.
- **six-microphone-array:** One channel and 16 bits are what the maker's speech program asks of the sound device. It hands the recognizer the sound as 16000 samples a second, but by a slip in its code it asks the device for the lowest rate that it has, so it relies on a device that offers only 16000. It takes one channel, in which the array's own board has already joined the six microphones; whether the single microphones can be had is not known. Read from the code; the examined robot's kit does not have the array.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>The 7 switches and files for sound: allowed values and when a change takes effect</summary>

<!-- BEGIN GENERATED table file=data/software/settings.yaml columns=name,allowed_values,takes_effect,known_by where=subject:sound-and-voice notes=no -->
| Setting | Allowed values | Takes effect | Known by |
|---|---|---|---|
| ASR_LANGUAGE | Chinese, English | start the robot's programs again; a shell that is already open keeps the old value | measured |
| ASR_MODE | online, offline (Hiwonder's code) | start the robot's programs again; a shell that is already open keeps the old value | measured |
| MIC_TYPE | xf: the six-microphone ring. WonderEchoPro, or any other word: the maker's voice module WonderEcho Pro | start the robot's programs again; a shell that is already open keeps the old value | measured |
| PULSE_SERVER | does not apply | making the container again | measured |
| AUDIODRIVER | does not apply | opening a new shell | measured |
| call.bnf | does not apply | at the next start of the program voice_control, which reads the file and builds the recognition from it each time (Hiwonder's code) | measured |
| config.py (language models) | does not apply | starting the program again | measured |
<!-- END GENERATED -->

</details>

<details>
<summary>The correction of the array's angle: value, place and when a change takes effect</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensor-settings.yaml columns=sensor,setting,value,unit,part_default,effect,known_by where=page:hardware/sound.md -->
| Sensor | Setting | Value as shipped | Unit | Default without it | Effect | Known by |
|---|---|---|---|---|---|---|
| six-microphone-array | Reported direction | (600 - angle) modulo 360 | degrees | does not apply | Reverses the sense of rotation of the direction that the array reports and shifts it by 240 degrees. | Hiwonder's code |

- **six-microphone-array:** Read from the code; the examined robot's kit does not have the array.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/sensor-settings.yaml columns=sensor,setting,kind,set_in,applied_by,takes_effect,one_unit_only where=page:hardware/sound.md notes=no -->
| Sensor | Setting | Kind | Set in | Applied by | Takes effect | For one unit only |
|---|---|---|---|---|---|---|
| six-microphone-array | Reported direction | scale-factor | src/xf_mic_asr_offline/scripts/awake_node.py | node `/awake_node` | driver-restart | no |
<!-- END GENERATED -->

</details>

### Downloads that the robot does not need

Two files in the maker's download folder look useful for the array but are not. Its package ([xf_mic.zip](../overview/references.md#maker-ring-microphone-package)) is for
a separate Linux PC, so do not copy it over the robot's own. The driver beside it, [CH341SER_LINUX](../overview/references.md#wch-ch341ser-linux-source), is not needed,
because the robot's kernel already has a driver for the array's serial chip.

How this is known: that the kernel has the driver was measured; it was not tried with an array.

**Next:** [sensor interfaces](../api/sensor-interfaces.md#sound-and-wake-word), to receive the wake word and the orders in a program of your own, or
[maker applications](../api/maker-applications.md), to run the maker's voice programs.

## Open questions

The gap that matters most is the firmware of a delivered WonderEcho Pro: until somebody listens to one, nobody can say which words move the robot. How well either device
hears while the robot walks is not known either.

<details>
<summary>Values that are not known yet</summary>

<!-- BEGIN GENERATED unknowns files=data/components.yaml,data/hardware/sensors.yaml,data/hardware/sensor-streams.yaml,data/hardware/sensor-specifications.yaml,data/hardware/sensor-settings.yaml where=page:hardware/sound.md -->
**Photograph it during the teardown** (1)

- `data/components.yaml` six-microphone-array, made by: not part of the examined kit; Hiwonder sells it, and its lesson says that the processing board runs software of iFLYTEK

**Read it from the robot while it is switched on** (6)

- `data/hardware/sensor-streams.yaml` wonderecho-pro-recording, wonderecho-pro-playback, six-microphone-array-recording, range
- `data/hardware/sensor-streams.yaml` wonderecho-pro-playback, size
- `data/hardware/sensor-streams.yaml` wonderecho-pro-playback, format
- `data/hardware/sensor-streams.yaml` wonderecho-pro-playback, rate hz
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **At a glance:** connect the device that belongs to the examined robot's kit and check that the system sees it.
- TODO(teardown-photo): **At a glance:** each device at hand from all sides, with its label, sockets, buttons and lights legible; leave out the serial number.
- TODO(teardown-photo): **At a glance:** the chips of each device at hand, if its case opens with screws; otherwise enter them as not findable.
- TODO(teardown-photo): **Mounting and cable:** show both ends of each device's cable and name the plug types.
- TODO(robot-on): **At a glance:** enter the vendor and product number of each device at hand in `data/hardware/bus-devices.yaml`, with this page in its page field and without the serial number.
- TODO(robot-on): **Mounting and cable:** measure the current each device draws while listening and while playing at full volume.
- TODO(robot-on): **Sound in and out:** check these on each device at hand.
- TODO(robot-on): **Sound in and out:** find out whether a program gets the plain microphone sound or sound that the device has already processed, and whether it can record while it plays.
- TODO(ask-maker): **Sound in and out:** ask, for a device with several microphones, whether the plain sound of each one can be recorded.
- TODO(teardown-measure): **Mounting and cable:** measure the position of the device on the body once it is mounted.
- TODO(part-document): **Specified performance:** look for the document of the microphones themselves and enter frequency range, sensitivity and noise.
- TODO(robot-on): **Sound in and out:** record silence with the robot's programs stopped, standing and walking, and enter the noise level of each.
- TODO(robot-on): **Sound in and out:** measure the delay from a sound to the program that receives it.
- TODO(robot-on): **Wake word and direction:** measure the accuracy of any reported direction, and the distance at which the wake word is recognized, in quiet and while walking.
- TODO(saved-files): **Settings:** enter the parameters of the programs that read the devices in `data/api/parameters.yaml`, with this page in their page field; link settings go in `data/hardware/buses.yaml`.
- TODO(robot-on): **Where spoken answers go:** with a device plugged in, and the robot on a stand with the feet clear, because a start with the maker's voice device also starts the program that walks on spoken words, open a session of the desktop, note which output `pactl info` in the container names as the default, and whether a choice made with the script and its volume are still there in a later session.
- TODO(robot-on): **At a glance:** enter each button and light of the devices and what it does.
- TODO(robot-on): **Known limits:** say how the noise of the servos and the fan affects recordings and the wake word.
- TODO(not-findable): describe how any processing inside each device changes the sound, if no document or recording settles it.
- TODO(robot-on): **Wake word and direction:** if a WonderEcho Pro is at hand, listen to its serial port at 115200 baud, with none of the robot's programs running, while you say "go forward" and "stop tracking". This settles which words the box knows.
- TODO(robot-on): **Wake word and direction:** with an array on the robot, say the wake word from known directions and watch `/awake_node/angle`. The maker's walking program expects 90 straight ahead. This settles whether that holds.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>16 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>8 places cited</summary>

  - src/xf_mic_asr_offline/scripts/awake_node.py class CircleMic
  - src/xf_mic_asr_offline/include/record_param.h RECORD_DEVICE_NAME and params
  - src/xf_mic_asr_offline/src/voice_control.cpp SND_PCM_FORMAT_S16_LE
  - src/large_models/large_models/large_models/agent_process.py ASR_LANGUAGE
  - src/large_models/large_models/large_models/tts_node.py ASR_MODE
  - src/large_models/large_models/launch/vocal_detect.launch.py ASR_MODE
  - src/xf_mic_asr_offline/lib/x64/liboffline_record_lib.so, function initial_asr_paramers
  - src/xf_mic_asr_offline/scripts/awake_node.py function get_awake_result

  </details>

- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - section 1.1.2
  - section 1.8.2.6
  - section 1.2.1
  - section 1.8.2.5, page 99
  - section 1.8.2.5
- [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-9)): section 9.1
- [Hiwonder's manual, chapter 11](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/11_Large_AI_Model_Course.html) ([details](../overview/references.md#maker-manual-chapter-11)): pages 50 and 51
- [Hiwonder's published .typerc](https://drive.google.com/drive/folders/14vpqxGBRmrJOEMnqXS1iwp8ipDndMqwE#.typerc) ([details](../overview/references.md#maker-simulation-settings-file)): line 22
- [Hiwonder's six-microphone lesson](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#Voice%20Control%20Basic%20Lesson%20%28Ring%20Microphone%20Array%29.pdf) ([details](../overview/references.md#maker-ring-microphone-lesson))

  <details>
  <summary>9 places cited</summary>

  - section 7
  - page 5
  - pages 5 to 17
  - page 53
  - page 56
  - page 9
  - page 7
  - page 10
  - pages 5 to 11

  </details>

- [Hiwonder's six-microphone package](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#xf_mic.zip) ([details](../overview/references.md#maker-ring-microphone-package))
- [CH341 Linux driver](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#CH341SER_LINUX.ZIP) ([details](../overview/references.md#wch-ch341ser-linux-source))
- [WonderEcho Pro introduction](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#01%20Introduction%20to%20WonderEcho%20Pro.pdf) ([details](../overview/references.md#maker-wonderecho-pro-introduction))
  - page 3
  - pages 3 and 4
  - page 2
  - page 1
  - pages 1 and 2
- [WonderEcho Pro: making its firmware](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#03%20Firmware%20Creation.pdf) ([details](../overview/references.md#maker-wonderecho-pro-firmware-guide))
- [WonderEcho Pro command words](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#Command%20Word%20Broadcast%20Protocol%20English%20Template.xlsx) ([details](../overview/references.md#maker-wonderecho-pro-command-words))
- [WonderEcho Pro overview](https://wiki.hiwonder.com/projects/rosorin-pro/en/latest/docs/10_Voice_Control_Course.html) ([details](../overview/references.md#maker-wonderecho-pro-overview))
  - section 10.1
  - section 10.1.3.2
  - section 10.1.2
- [JetRover voice chapter](https://wiki.hiwonder.com/projects/JetRover/en/jetson-orin-nano/docs/9.Voice_Control_Course.html) ([details](../overview/references.md#maker-jetrover-voice-course))
- [CI1302 data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20250312/A2B8D7B94FED1AA041D797E19C07503C.pdf) ([details](../overview/references.md#chipintelli-ci1302-data-sheet))
- [iFLYTEK speech library manual](https://www.xfyun.cn/doc/mscapi/Windows&Linux/wlapi.html) ([details](../overview/references.md#iflytek-msc-api-documentation))
- [Hiwonder's six-microphone array](https://www.hiwonder.com/products/6-microphone) ([details](../overview/references.md#maker-six-microphone-product-page))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
