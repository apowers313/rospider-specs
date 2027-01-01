<!--
title: Display, buzzer, lights, buttons and gamepad from a program
description: "Write a text, beep, blink a light, read the buttons and the gamepad -- the command to type, the same from Python without ROS, the bytes on the serial link, the limits, and which of the maker's programs use the same thing."
part: api
status: draft
order: 8
group: Use the robot
-->
# Display, buzzer, lights, buttons and gamepad from a program

The display, the buzzer and one light let your program tell a person something, and two buttons and the gamepad let that person
answer. All five belong to the control board, the maker's board between the
battery, the servos and the computer. Your program reaches them through one program on the computer, the board driver. The maker's
start-up programs and gamepad program use the same path, so you share these parts with them. Remember one thing: every servo command
also passes the board driver, so a wrong number in a simple beep can end the program on which the legs depend.

This page rests on the maker's programs and on the published
[firmware file](../overview/references.md#maker-control-board-firmware), the program inside the control board. On the examined robot only the
names of the topics and the gamepad's messages at rest were read; no command on this page has been tried there. But another program, which wrote to the serial line itself, made the buzzer sound and received a press of K1. The examined board probably runs
another version than the published file (inferred; [comparison](../software/control-board-firmware.md#the-published-file-and-the-examined-board)).

Read first: [ROS 2 basics](ros2-basics.md#get-a-shell), for the shell in the container in which you type the commands.

<!-- BEGIN GENERATED hazards page=api/using-display-and-controls.md form=short -->
- HAZARD: The gamepad is live whenever the robot's programs run; a touched stick makes the robot walk. ([full text](#gamepad))
- HAZARD: A time below 0 or above 65.535 seconds sent to the buzzer or the light ends the program that drives every servo. ([full text](#buzzer))
- HAZARD: If the maker's voice device is plugged in, every start of the robot also starts a program that walks on spoken words. ([full text](#spoken-orders))
<!-- END GENERATED -->

The drawing shows the board driver in the middle: your messages, those of the maker's programs and all servo commands pass through it. It also shows that the gamepad program gets the same gamepad messages as you do.

```mermaid
flowchart TB
  start["Start-up programs,<br/>/oled_show and /startup"] -->|"text, beep"| drv
  you(["Your program"]) <-->|"text, beep, light out;<br/>buttons, gamepad in"| drv["Board driver,<br/>/ros_robot_controller"]
  pad["Gamepad program,<br/>/joystick_control"] <-->|"beep out;<br/>gamepad in"| drv
  pad -->|"walking and<br/>arm commands"| motion["Walking program,<br/>servo program"]
  motion -->|servo commands| drv
  drv <-->|USB data cable| fw[Control board firmware]
  fw --> out["Display, buzzer,<br/>light LED1"]
  fw --> servos["24 servos of<br/>legs and arm"]
  parts["Buttons K1 and K2,<br/>gamepad receiver"] --> fw
```

## How a pressed button becomes a beep

Suppose your program is to beep when somebody presses the button K1. The firmware, the program inside the control board, notices the press and sends a small packet over the USB data
cable to the computer. There the board driver (`/ros_robot_controller`) receives it and publishes, that is sends out, a message on the
[topic](ros2-basics.md#how-a-reading-reaches-your-program) `/ros_robot_controller/button`. A topic is a named channel that any number of programs can read.

Your program has subscribed to this topic, that is, it has asked for the messages. It sees that button 1 was pressed, and publishes a message of its own on
`/ros_robot_controller/set_buzzer` with a pitch, a length, a pause and a number of beeps. The board driver turns the seconds into milliseconds, packs each time into
two bytes and sends the packet to the board. The firmware then drives the buzzer.

This has four consequences:

- **Nothing answers.** A message that was published is all you get. Your program cannot tell whether a display is there or a beep was heard.
- **The board driver does not check your numbers.** A time that does not fit into two bytes ends it. Then no servo can be commanded, because the walking program (`/controller`)
  and the servo program (`/controller_manager`) reach the servos only through it.
- **You share the parts.** The buzzer and the display show whatever was sent last, and a gamepad message goes to the maker's gamepad program
  as well as to yours.
- **The firmware also acts by itself.** It writes the battery voltage on the display and beeps at a low battery or a clicked button.

How this is known: Hiwonder's code (`ros_robot_controller_node.py` and `ros_robot_controller_sdk.py`) and firmware file, read; the names and types of the
topics measured (`evidence/2026-12-29-computer-and-container/ros-graph.json`).

## Choose what you need

The other parts work like the button and the buzzer: each has one topic. Find your purpose in the first column; the link leads to the command and its limits. The robot's programs must be running,
because the board driver is one of them. The commands on this page are typed in a shell, and a [program of your own](ros2-basics.md#start-a-program-of-your-own) uses the same topic, message type and fields.

| You want to | Do this | How to end it |
|---|---|---|
| Show a text | publish on [`/ros_robot_controller/set_oled`](#display) | send an empty text |
| Beep | publish on [`/ros_robot_controller/set_buzzer`](#buzzer) with `repeat` 1 | it ends by itself |
| Switch or blink a light | publish on [`/ros_robot_controller/set_led`](#lights) with `id` 1 | send `on_time` 0 |
| Notice a pressed button | subscribe to [`/ros_robot_controller/button`](#buttons) | nothing to end |
| Read the gamepad | subscribe to [`/ros_robot_controller/joy`](#gamepad) | nothing to end |

If the robot's programs are stopped, use the maker's Python library instead: [the same without ROS](#the-same-without-ros).

## Display

To tell a person something in words, use the display. It has three lines, and lines 1 and 2 are free for your text. Line 3 is the battery voltage in millivolts, which the control board
writes itself. You cannot draw, or choose size, font or brightness.

This command writes on line 1 (not tried on the robot). By the firmware file the text appears after about half a second at most, because the board draws the display anew about twice a second:

```sh
ros2 topic pub --once /ros_robot_controller/set_oled ros_robot_controller_msgs/msg/OLEDState "{index: 1, text: 'HELLO'}"
```

To clear the line, send the command again with `text: ''`. For two lines, wait 0.2 seconds between the messages, as
the maker's programs do. If nothing appears, no error tells you why: the robot may have no display, or the text may have been replaced.

The message `ros_robot_controller_msgs/msg/OLEDState` has two fields:

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=field,allowed,meaning where=interface:/ros_robot_controller/set_oled notes=no -->
| Field | Values | Meaning |
|---|---|---|
| index | 1 or 2; other numbers are ignored (Hiwonder's firmware file) | The line of the display: 1 the first, 2 the second. The third line, the battery voltage, belongs to the firmware. |
| text | plain ASCII, never more than 23 characters; an empty text clears the line (Hiwonder's firmware file) | What the line shows. |
<!-- END GENERATED -->

**Never send more than 23 characters.** The firmware keeps 24 bytes for a line, end mark included, and does not check the length, so a
longer text overwrites the memory behind the line. About 18 characters fit in the width (inferred: 128 pixels, and each character of the font is 7 pixels
wide). Keep to plain ASCII, because the library counts characters but sends bytes: any other letter makes the length wrong.

**Send your text after the start beep,** about 100 seconds after the robot's programs start, or it is overwritten. Until then two of the maker's programs write both
lines with the name of the robot's own hotspot and its wireless network address. `/oled_show` does so once when the servo program (`/controller_manager`) is ready, and
`/startup` once with the beep. A later text stays until it is replaced or the control board restarts. After a restart lines 1 and 2 read
`---.---.---.---`.

Do not run the maker's example `ros2 launch example oled.launch.py` beside the robot's programs. It writes two lines of greeting, but it also starts the
servo and walking programs a second time.

Before you photograph the display, cover lines 1 and 2 or write a text of your own, because they show part of the computer's serial number and its network address.

How this is known: Hiwonder's firmware file for the limits, the redrawing and the restart; [Hiwonder's code](../overview/references.md#maker-code) for the characters (`ros_robot_controller_sdk.py`, function `set_oled_text`)
and for the maker's programs (`oled_show.py`, `oled.launch.py`, and the robot's own file
`/home/ubuntu/ros2_ws/src/bringup/bringup/startup_check.py`; the public copy waits 50 seconds). The example is explained in the
[motion control course](../overview/references.md#maker-manual-chapter-2) section 2.10. The maker's pictures, robot model and programs all have the display, and
the examined robot has one that shows three lines (reported by its owner; no text on it has been read for this spec).

## Buzzer

Where the display must be looked at, the buzzer is heard. It plays one tone at a time. You choose pitch, length, pause and number of repeats, but there is no volume and
it plays no sound files. Keep both times in range, because this is the message that can end the board driver:

<!-- BEGIN GENERATED hazards id=beep-time-out-of-range -->
- HAZARD: **A beep or light time out of range can end the servo driver.** Do not publish on `/ros_robot_controller/set_buzzer` or `/ros_robot_controller/set_led` with an `on_time` or `off_time` below 0 or above 65.535. The time is packed as milliseconds into two bytes; a number that does not fit raises an error that nothing catches, and the error ends the node through which all 24 servos are commanded. Keep both times between 0 and 65 seconds. For a longer signal send `repeat` with a larger count. To recover: Rest the body and the arm on a support, not in your hands, then start the robot's programs again; legs and arm then move to the start pose within one second. Read from the code; not tried on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

This command gives one beep of 0.2 seconds, the same as the maker's start beep (not tried as a command on the robot; the buzzer itself works, and it is very loud, reported by its owner):

```sh
ros2 topic pub --once /ros_robot_controller/set_buzzer ros_robot_controller_msgs/msg/BuzzerState "{freq: 1900, on_time: 0.2, off_time: 0.01, repeat: 1}"
```

This one silences the buzzer, whatever it is doing (not tried on the robot):

```sh
ros2 topic pub --once /ros_robot_controller/set_buzzer ros_robot_controller_msgs/msg/BuzzerState "{freq: 0, on_time: 0.0, off_time: 0.0, repeat: 1}"
```

The message `ros_robot_controller_msgs/msg/BuzzerState` has four fields. Look at `off_time` and `repeat` before you change them:

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=field,unit,allowed,meaning where=interface:/ros_robot_controller/set_buzzer notes=no -->
| Field | Unit | Values | Meaning |
|---|---|---|---|
| freq | Hz | 10 to 20000; below 10 is silence, above 20000 is cut to 20000 (Hiwonder's firmware file) | Pitch of the sound. |
| on_time | s | 0 to 65.535; 0 is silence and stops a sound under way. By the code a value outside raises an error that ends the node that drives the servos. | Length of each sound. |
| off_time | s | above 0 to 65.535; 0 gives one unbroken tone without end. By the code a value outside raises an error that ends the node that drives the servos. | Pause after each sound. |
| repeat | count | 1 and up: that many sounds. 0: without end. (Hiwonder's firmware file) | Number of sounds. |
<!-- END GENERATED -->

Two values make a sound without end: `repeat` 0 beeps on and on, and an `off_time` of 0 gives one unbroken tone, whatever `repeat` says. Send the second command
to stop either. A new command replaces the sound that is playing, and times count in steps of 30 ms.

For a melody send one message for each tone, and the next one when the tone is over. Another program did this on the serial line, with four tones of 0.09 to 0.27 seconds, and the melody was heard (reported by its owner).

Yours is not the only sound, and each of the others can cut yours off. The robot's own beeps lie between 1900 and 2500 Hz, and
the maker's programs altogether use 1000 to 2500. The one to know is five beeps of 0.8 seconds: they mean a low battery, so charge it.

<details>
<summary>The robot's own beeps: pitch, sender and meaning (6 sounds)</summary>

| Sound | From | Meaning |
|---|---|---|
| 1900 Hz, one beep, about 100 seconds after the robot's programs start | `/startup` | none: the program only waits; it tests nothing |
| 1900 Hz, five beeps of 0.8 seconds, again about every 10 seconds | the control board itself | the supply has been below 9.6 V for about 10 seconds: charge the battery |
| 2000 Hz, very short | the control board itself | button K1 or K2 was clicked |
| 2100 Hz, one or two beeps | `/joystick_control` | gamepad: one for START or for body mode, two for arm mode |
| 1900 Hz, one beep | the computer's button program | KEY1 was pressed: the network choice made in the phone app ends |
| 2500 Hz, one long beep | the computer's button program | KEY2 was held: the computer shuts down |

The gesture modes of the phone app and several examples beep too.

</details>

How this is known: Hiwonder's firmware file for the limits and the control board's own sounds, Hiwonder's code for the others. The owner of the examined robot heard the beep on 2026-12-30 and the melody on 2026-12-31; neither went through this topic, and no pitch was measured.

## Lights

A beep is over in a moment, but a light can show a state for as long as it lasts. Your program can use one light: LED1 of the control board. The board has two more, LED2 and LED3, which the
published firmware never drives, and two supply lights that no program can switch. None of the maker's programs on the robot uses LED1. By the firmware file it is lit from
power-on until the first command, so a lit LED1 says nothing yet.

The time limits of the [buzzer](#buzzer) hold here too: a time below 0 or above 65.535 seconds ends the board driver. This command gives three short blinks
(not tried on the robot):

```sh
ros2 topic pub --once /ros_robot_controller/set_led ros_robot_controller_msgs/msg/LedState "{id: 1, on_time: 0.1, off_time: 0.9, repeat: 3}"
```

Steady on is `on_time: 1.0, off_time: 0.0`; off is `on_time: 0.0, off_time: 0.0`. The message `ros_robot_controller_msgs/msg/LedState` has the same pattern as the
buzzer's, with the number of the light in place of the pitch:

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=field,unit,allowed,meaning where=interface:/ros_robot_controller/set_led notes=no -->
| Field | Unit | Values | Meaning |
|---|---|---|---|
| id | does not apply | only 1, the light LED1 of the control board; other numbers are ignored (Hiwonder's firmware file) | Which light. |
| on_time | s | 0 to 65.535; 0 switches the light off. By the code a value outside raises an error that ends the node that drives the servos. | Time lit in each blink. |
| off_time | s | 0 to 65.535; 0 keeps the light on. By the code a value outside raises an error that ends the node that drives the servos. | Time dark in each blink. |
| repeat | count | 1 and up: that many blinks, after which the light is off. 0: without end. (Hiwonder's firmware file) | Number of blinks. |
<!-- END GENERATED -->

Here too `repeat` 0 goes on without end and times count in steps of 30 ms.

**If the light blinks wrongly, your board probably holds the published firmware file.** That file, which the maker offers for download, reads the three numbers one byte later than the maker's library sends
them. The three blinks would become about 34 seconds lit and 0.8 seconds dark, over and over, while "steady on" and "off" as given above would still work. Then do not use the light,
and read [what that means for the move commands](control-board-serial-protocol.md#which-commands-do-something-on-this-robot) before you move a servo.
The examined board probably reads the numbers as sent (inferred: it reads the library's move commands correctly).

Two other kinds of light look usable and are not. The computer's expansion board, a small board on the computer's pins, has a light that is also printed LED1. The maker's Wi-Fi program sets it
again about a hundred times a second, so a value of yours does not last; see [what the network light shows](../software/network.md#what-the-network-light-shows). The lights
in the servos cannot be reached through the control board. All lights and their places are on [control board](../hardware/control-board.md) and
[expansion board](../hardware/expansion-board.md#buttons-and-lights).

How this is known: Hiwonder's firmware file for what the light does; the wrong blinking was worked out from its bytes, not tried ([comparison](../software/control-board-firmware.md#the-published-file-and-the-examined-board)). Hiwonder's code for the rest.

## Buttons

So far your program spoke. With the button K1 on the control board a person can answer it. K1 and its neighbor K2 are free, because none of the maker's programs listens to them. But use K1 only, because holding K2 moved the legs of the examined robot. And use it only on a robot at rest: K1 is tiny and sits back inside the chassis, [no emergency stop](../hardware/display-and-controls.md#buttons-and-switches). Two other buttons have similar names, sit on the expansion board and act on the
computer, so make sure which pair you press:

| Button | Board | What it does as shipped | How a program reads it |
|---|---|---|---|
| K1 | control board | A click beeps; nothing else | topic `/ros_robot_controller/button` |
| K2 | control board | A click beeps. **Held for about 2 seconds it made the legs move** | the same topic |
| KEY1 | the computer's expansion board | **A press of about 0.1 seconds ends the network choice made in the phone app;** the robot goes back to what its settings file says, as shipped its own hotspot | a pin of the computer, not from the container |
| KEY2 | the computer's expansion board | Held for about 1.5 seconds it shuts the computer down | the same |

<!-- BEGIN GENERATED hazards id=button-k2-moves-legs form=short -->
- HAZARD: On the examined robot the legs moved for about 7 seconds after button `K2` of the control board was held for about 2 seconds; no program had ordered it. ([full text](../software/control-board-firmware.md#what-the-board-does-by-itself))
<!-- END GENERATED -->

Watch the topic while you press K1. Each press should print one message with `state` 1 (not tried on the robot; a short press did reach another program that read the serial line). End the command with Ctrl+C:

```sh
ros2 topic echo /ros_robot_controller/button
```

The message `ros_robot_controller_msgs/msg/ButtonState` says which button and what happened:

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=field,allowed,meaning where=interface:/ros_robot_controller/button notes=no -->
| Field | Values | Meaning |
|---|---|---|
| id | 1 or 2 | The button of the control board: 1 is K1, 2 is K2. |
| state | 1: pressed. 0: clicked, sent when a short press is over, but nearly always lost. | What happened. |
<!-- END GENERATED -->

**Act on `state` 1, not on 0.** At the end of a click the board sends two events at once, "released" and "clicked". The library keeps only the
first of two that arrive together, and it does not pass "released" on, so the 0 for a click should almost never arrive (inferred). A
comment in the library describes 0 and 1 the wrong way round.

A long press sends 1 and nothing when it ends. The board does report long, double and triple presses, but the board driver drops
them. A program that needs them must read the serial link itself; the eight events of a button, with their numbers and times, are on
[control board reports](control-board-reports.md#buttons-0x06).

### KEY1 and KEY2 from a program

KEY1 and KEY2 are on no topic. They hang on pins of the computer, so a program reads them there and not in the container. They are pins 25 and 4 in the BCM numbering of the library
[Jetson.GPIO](../overview/references.md#nvidia-jetson-gpio-source), and 0 means pressed. The library is installed on the computer's own system and not in the container, so the maker's helper
modules `sdk/button.py` and `sdk/led.py` cannot be imported there.

The computer's service `button_scan.service` acts on both buttons. To use them for something else you must [stop it](../software/operations.md#free-the-control-boards-port-as-well), and then neither the return to the hotspot nor the shutdown by button
works.

How this is known: Hiwonder's firmware file for the events; Hiwonder's code for what is passed on (`ros_robot_controller_sdk.py`, class `PacketReportKeyEvents`). KEY1 and
KEY2 from the robot's own file `/home/ubuntu/wifi_manager/button_scan.py`, the place of the library measured. No button was pressed on the examined robot.

## Gamepad

The gamepad gives your program two sticks and many more buttons, but it already has a job: it drives the robot. Its receiver plugs into the control board, not into the computer,
so its state arrives through the board driver like that of the buttons. Know this before you touch it:

<!-- BEGIN GENERATED hazards id=gamepad-moves-robot -->
- HAZARD: **Touching the gamepad moves the robot.** Do not handle the gamepad, or leave it where something can press it, while the robot stands on a table or somebody works on it. The program `/joystick_control` starts with the robot. The left stick, and the right stick to the sides, make it walk or turn, in the arm mode too; the right stick up and down changes the body height, and the buttons walk, turn and tilt the body or move the arm. Letting go of the stick sends a velocity of zero, which by the code does not end the walk; the robot goes on stepping. Keep the gamepad switched off while you work on the robot, and put the robot on the floor before you use it. To recover: Press START alone, without SELECT. By the code it sends the default stance and also moves the arm to its start position within a second, so keep hands clear of the arm. Read from the code; the sticks and buttons were not tried on the examined robot. The maker's manual (chapter 1, section 1.3.5) describes the controls. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

This command only listens and moves nothing; end it with Ctrl+C. But a control that you touch to see its value also moves the robot, as long as the maker's gamepad program runs. The message is the standard type `sensor_msgs/msg/Joy`:

```sh
ros2 topic echo /ros_robot_controller/joy
```

About 21 messages a second arrive, also while nobody uses the pad; then all values are 0. (The control board itself sends about 20 reports a second, counted twice over 3.5 seconds.)
A message holds two lists of numbers, and the place in the list says which control it is, counted from 0:

| Place in `axes` | Control | Place in `buttons` | Control |
|---|---|---|---|
| 0 | left stick; to the left is above 0 | 0 | A (cross) |
| 1 | left stick; up is above 0 | 1 | B (circle) |
| 2 | right stick; to the left is above 0 | 3 | X (square) |
| 3 | right stick; up is above 0 | 4 | Y (triangle) |
| 4 | R2, 0 or 1 | 6 | L1 |
| 5 | L2, 0 or 1 | 7 | R1 |
| 6 | arrow keys: left 1, right -1 | 10 | SELECT |
| 7 | arrow keys: up 1, down -1 | 11 | START |

The sticks run from -1 to 1. R2 and L2 stand among the sticks although they are plain buttons. The other places stay 0. Pressing a stick down is not passed on, and two arrow keys at once give nothing.

How this is known: the rates and the zeros at rest measured on 2026-12-28; the places from Hiwonder's code (`ros_robot_controller_sdk.py`, function `get_gamepad`; the shapes are its names). The letters are those of the
[manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.3.5.3. That each letter is the shape beside it is inferred from what the two sources say the control does. No control was moved.

### What the robot does with the gamepad

The gamepad program (`/joystick_control`) runs after every start and acts on the same topic. It has two modes: in body mode the buttons move the body, in arm mode they
move the arm's servos, 19 to 24. The first row matters most: the left stick walks in both.

| Control | Body mode (after the start) | Arm mode |
|---|---|---|
| Left stick | walks that way; how far the stick is pushed makes no difference | the same: the legs still walk |
| Right stick, sideways | turns | the same |
| Right stick, up and down | raises and lowers the body | the same |
| Arrow keys | walk with small steps, ripple gait (one foot after the other) | up and down: servo 20; left and right: servo 19 |
| X, B | turn left, right by small steps | servo 23 |
| Y, A | tilt the body | open, close the gripper (servo 24) |
| L1, L2 | time for one step 0.1 seconds shorter, longer; from 0.8 to 3.0 | servo 21 |
| R1, R2 | lift the feet 2 mm higher, lower; from 14 to 80 | servo 22 |
| START | stops, takes the standard stance and puts the arm in its rest pose; one beep | the same |
| SELECT held, then START | changes to arm mode; two beeps | changes to body mode; one beep |

**Letting go does not stop the legs.** The program then sends a velocity of zero, and the robot goes on stepping on the
spot until START is pressed. In body mode L1, L2, R1 and R2 can start this stepping too, although they only change a setting. Before START was pressed for the first time, one press sends a velocity of zero with
the new setting, and the robot begins to step. After START it needs a stick, an arrow key or a letter first.

**A held control acts again and again,** about 21 times a second, in both modes. In arm mode each time moves the servo by 10 counts; a count is the servo's unit of position,
and [1000 counts are 240 degrees](manipulator.md). A button held for a second therefore moves its servo by about 210 counts, which is about 50 degrees, so tap it for a small change.

**The step time sets the speed.** At the start the left stick commands 0.075 m/s, the arrow keys 0.04 m/s, the right stick 0.22 rad/s, X and B 0.13 rad/s. L1 shortens the time for one step and makes all of them
faster, L2 makes them slower. Every message and time is on [gamepad and keyboard programs](../rebuild/gamepad-and-keyboard-programs.md).

How this is known: Hiwonder's code (`src/peripherals/peripherals/joystick_control.py`; the robot's copy does the same) and the manual, chapter 1. Its section 1.3.5.3 also says that the robot goes on stepping. The controls were not tried.

### Use the gamepad for something else

If the sticks and buttons are to serve your own program, end the program `/joystick_control` first, or every control also moves the robot. It starts with the robot's programs, and no switch for it alone is known;
[operations](../software/operations.md#see-what-is-running) shows how to find a program and
[how to end one](../software/operations.md#restart-one-program). Stop a walk before you end it, because by the maker's code the robot walks on without it. The program comes back
when the robot's programs start again.

Do not publish on this topic yourself while `/joystick_control` runs. It takes your message for the pad, and the robot can walk. Take care also when two robots stand in one room, because two gamepads near each other
can connect to the wrong robot.

How this is known: Hiwonder's code; the two gamepads from the manual, section 1.3.5.1. Not tried.

## Spoken orders

Like the gamepad, the maker's voice device can make the robot walk without any program of yours, so its hazards stand here. It plugs into the computer and not into the control board;
[sound](../hardware/sound.md) describes it.

<!-- BEGIN GENERATED hazards id=voice-device-moves-robot -->
- HAZARD: **With a voice device plugged in the robot walks on spoken words.** Do not leave the maker's voice device plugged in while the robot stands on a table or somebody works on it. The start-up program looks for the device `/dev/ring_mic` and, if it is there, starts the voice control for walking. An order makes the robot walk or turn for about 4 seconds, or dance. With the English firmware that the maker publishes for the WonderEcho Pro the words may not match: by the maker's table "stop tracking" sends the number that this program takes for "move right". Unplug the voice device when you do not use it. Try each word first with free floor on all sides. To recover: Unplug the device. By the code a walk ends by itself after about 4 seconds; a `Traveling` message on `/controller/traveling` with `gait` -2 and `time` 1.0 ends it sooner. Read from the code and the maker's table; the examined robot has no voice device. Which voice programs start depends on the setting `MIC_TYPE`. Which firmware a delivered WonderEcho Pro holds is not known. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

One order can leave the robot walking:

<!-- BEGIN GENERATED hazards id=spoken-walk-loses-its-stop form=short -->
- HAZARD: With the WonderEcho Pro, the order "come here" during a spoken walk leaves the robot walking without end. ([full text](../rebuild/voice-programs.md#turning-to-the-voice))
<!-- END GENERATED -->

What each word does, with speeds and times, is on [voice programs](../rebuild/voice-programs.md#the-obeying-thread).

## The same without ROS

When the robot's programs are stopped, no topic exists, but the maker's library `ros_robot_controller_sdk` still talks to the control board directly. You want this for a test of
the board alone. The board driver uses the same library, so the numbers and limits above hold here too.

<!-- BEGIN GENERATED hazards id=serial-port-reset-lines form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](control-board-serial-protocol.md#link-settings))
<!-- END GENERATED -->

1. Free the port, because two programs that read it take bytes from each other. With the body and the arm supported,
   [stop the robot's programs](../software/operations.md#stop-the-robots-programs). On the computer, [stop
   `button_scan.service`](../software/operations.md#free-the-control-boards-port-as-well) too, because it holds the same port.
2. In a shell in the container, start Python and send a text and a beep (not tried on the robot). HELLO should appear on line 1, and you should hear one short beep:

   ```python
   from ros_robot_controller.ros_robot_controller_sdk import Board
   board = Board()                      # opens /dev/rrc at 1000000 baud with RTS and DTR off
   board.set_oled_text(1, 'HELLO')
   board.set_buzzer(1900, 0.2, 0.01, 1)
   ```

3. To receive, call `board.enable_reception()` once, then `get_button()`, `get_gamepad()`, `get_battery()` or
   `get_imu()` again and again. Ask often: the library keeps one event and drops those that come while it waits.
4. To go back, end your Python program and [start the robot's programs](../software/operations.md#start-the-robots-programs-again) and the service. The legs and the arm then move to the start pose, so leave the
   supports in place.

Each part has one call. The first three send and the last two receive:

| Call | What you give or get |
|---|---|
| `board.set_oled_text(1, 'HELLO')` | line, text |
| `board.set_buzzer(1900, 0.2, 0.01, 1)` | pitch in Hz, sound and pause in seconds, repeats |
| `board.set_led(0.1, 0.9, 3, led_id=1)` | time on, time off, repeats, light |
| `board.get_button()` | `(id, state)`, or `None` if nothing is new |
| `board.get_gamepad()` | the two lists `axes` and `buttons`, or `None` if nothing is new |

The library's other calls are on [Python libraries](python-libraries.md#control-board-library). To send the bytes without the library, see
[packets of the examples](#packets-of-the-examples).

How this is known: Hiwonder's code, read; none of these steps was run.

## Limits and known problems

The light is the least certain part, because the maker's library and the published firmware disagree about its message. The other two problems have a simple way around them: act on the press, and write after the start beep.

<!-- BEGIN GENERATED problems page=api/using-display-and-controls.md -->
### Button messages seldom report the click

- **Affects:** `/ros_robot_controller/button`
- **What you see:** A press of K1 or K2 gives state 1. State 0, the click, should reach the topic only now and then.
- **Why:** The board sends the release and the click right after each other; the library keeps only the first and passes on only the second. (inferred)
- **What to do:** Build on state 1.
- **Known by:** inferred
- **Evidence:** [maker-control-board-firmware](../overview/references.md#maker-control-board-firmware) address 0x0800F5A8; [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions packet_report_key and get_button

### A text on the display stays, or is overwritten once

- **Affects:** display, `/ros_robot_controller/set_oled`
- **What you see:** A text written in the first 100 seconds after the start is overwritten with the network name and address. A text written later stays until it is replaced or the control board restarts, also when your program has ended.
- **Why:** Two of the maker's programs write both lines, one when the servo program is ready and one after 100 seconds. The published firmware keeps the last text.
- **What to do:** Write after the start beep. To clear a line, send an empty text to it.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/bringup/bringup/startup_check.py, function main; [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/oled_show.py; [maker-control-board-firmware](../overview/references.md#maker-control-board-firmware) address 0x080114B0

### The light may blink with other times than you ask for

- **Affects:** `/ros_robot_controller/set_led`
- **What you see:** The maker's library writes the three numbers of a light command one byte earlier than the published firmware reads them, so with that firmware the times and the count would come out wrong. The examined board probably runs another version than the published file (inferred), so which of the two holds for it is open.
- **What to do:** Do not use the light as the only sign for something that matters until you have seen it blink as asked. Test: 0.1 seconds on, 0.9 seconds off, 3 times.
- **Known by:** inferred
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function set_led; [maker-control-board-firmware](../overview/references.md#maker-control-board-firmware) address 0x0801146C
<!-- END GENERATED -->

## Reference

Everything below is for looking up: the gamepad's exact amounts, the bytes, the places in the firmware file, and the topics that do nothing on this robot.

### Every value of the gamepad message

Use this table to find by how much a control changes something in each mode. All rows are from Hiwonder's code; the signs follow it, and none has been tried.

<details>
<summary>Each place in <code>axes</code> and <code>buttons</code>, with its values and its effect in both modes</summary>

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=field,allowed,meaning where=interface:/ros_robot_controller/joy notes=no -->
| Field | Values | Meaning |
|---|---|---|
| axes | 8 numbers, each -1 to 1 | Sticks, L2, R2 and direction pad; the following rows name each number, counted from 0. |
| axes[0] | -1 to 1; 0 at rest | Left stick: left +, right -. The robot walks to that side, in both modes. |
| axes[1] | -1 to 1; 0 at rest | Left stick: up +, down -. The robot walks ahead or back, in both modes. How far the stick is pushed does not change the speed; below 0.1 counts as 0. |
| axes[2] | -1 to 1; 0 at rest | Right stick: left +, right -. The robot turns to that side, in both modes. |
| axes[3] | -1 to 1; 0 at rest | Right stick: up +, down -. Raises or lowers the body by 5 mm at each message, in both modes. |
| axes[4] | 0 or 1 | R2, a button in spite of its place. Body mode: step height 2 mm less, not below 14. It also makes a standing robot step in place, unless START was the last command. Arm mode: servo 22 by -10 counts. |
| axes[5] | 0 or 1 | L2, a button in spite of its place. Body mode: step time 0.1 s longer, up to 3.0. It also makes a standing robot step in place, unless START was the last command. Arm mode: servo 21 by +10 counts. |
| axes[6] | -1, 0 or 1 | Direction pad: left 1, right -1. Body mode: small steps to that side. Arm mode: servo 19 by +10 or -10 counts. |
| axes[7] | -1, 0 or 1 | Direction pad: up 1, down -1. Body mode: small steps ahead or back. Arm mode: servo 20 by -10 or +10 counts. |
| buttons | 16 numbers, 0 or 1 | The buttons; the following rows name each place that is used, counted from 0. The other places are always 0. |
| buttons[0] | 0 or 1 | Cross (A). Body mode: pitch by -2 degrees. Arm mode: servo 24, the gripper, by -10 counts. |
| buttons[1] | 0 or 1 | Circle (B). Body mode: turn right. Arm mode: servo 23 by +10 counts. |
| buttons[3] | 0 or 1 | Square (X). Body mode: turn left. Arm mode: servo 23 by -10 counts. |
| buttons[4] | 0 or 1 | Triangle (Y). Body mode: pitch by +2 degrees. Arm mode: servo 24, the gripper, by +10 counts. |
| buttons[6] | 0 or 1 | L1. Body mode: step time 0.1 s shorter, not below 0.8. It also makes a standing robot step in place, unless START was the last command. Arm mode: servo 21 by -10 counts. |
| buttons[7] | 0 or 1 | R1. Body mode: step height 2 mm more, up to 80. It also makes a standing robot step in place, unless START was the last command. Arm mode: servo 22 by +10 counts. |
| buttons[10] | 0 or 1 | SELECT. Nothing by itself; held while START is pressed, it switches between body mode and arm mode. |
| buttons[11] | 0 or 1 | START. Takes the standard stance, which ends a walk, puts the arm in its rest pose and beeps once. |
<!-- END GENERATED -->

</details>

### Packets of the examples

You need the bytes only if you write to the control board without the maker's library, or want to check such a program. What each byte means is on [control board serial protocol](control-board-serial-protocol.md#light-0x01) for the light (function `0x01`),
the buzzer (`0x02`) and the display (`0x0A`), and on [control board reports](control-board-reports.md#buttons-0x06) for the buttons (`0x06`) and the gamepad (`0x08`). The folded table has the examples of this page as bytes.

On the link the sticks are positive to the right and up. The library divides positive values by 127 and negative ones by 128, and turns the two sideways sticks round, so left is above 0 on
the topic. The bit of each button and the numbers of the arrow keys are on [small devices](../rebuild/small-devices-integration.md#what-must-arrive-at-the-computer).

<details>
<summary>The bytes of 10 example packets</summary>

| Meaning | Packet |
|---|---|
| Line 1 shows HELLO | `AA 55 0A 07 01 05 48 45 4C 4C 4F E7` |
| Line 2 shows WORLD | `AA 55 0A 07 02 05 57 4F 52 4C 44 36` |
| Line 1 is cleared | `AA 55 0A 02 01 00 90` |
| One beep of 1900 Hz, 0.2 s | `AA 55 02 08 6C 07 C8 00 0A 00 01 00 54` |
| Silence | `AA 55 02 08 00 00 00 00 00 00 00 00 D8` |
| Three blinks, 0.1 s on, 0.9 s off | `AA 55 01 07 01 64 00 84 03 03 00 30` |
| Light steady on, with a time on of 1 ms | `AA 55 01 07 01 01 00 00 00 00 00 7E` |
| Light off | `AA 55 01 07 01 00 00 00 00 00 00 49` |
| K1 pressed | `AA 55 06 02 01 01 DC` |
| Gamepad at rest, all seven data bytes 0 | `AA 55 08 07 00 00 00 00 00 00 00 8D` |

</details>

With the published firmware file the packet for "steady on" in this list would switch the light off, because that file reads the numbers one byte late. How to calculate the checksum is on
[control board serial protocol](control-board-serial-protocol.md#checksum).

How this is known: Hiwonder's code; the gamepad's zeros at rest were measured. The packets were worked out with the checksum table of the maker's library, which is byte for byte in the firmware file as well. None was sent to the robot for this page.

### Places in the firmware file

Go here to check a statement of this page that rests on the [published file](../overview/references.md#maker-control-board-firmware). The addresses are those of the microcontroller's memory.

<details>
<summary>Addresses of the display, buzzer, light and button code</summary>

| What stands there | Address |
|---|---|
| Display: the command; the drawing; the rows of dashes | `0x080114B0`; `0x080106A0`; `0x08019A98` |
| Buzzer: pitch limits; times and repeats | `0x0800F6C0`; `0x0800F7E4` |
| The board's own sounds: low battery; button click | `0x0800F17A`; `0x0800F38C` |
| Light: the command; where it reads the numbers one byte late; the blinking | `0x0801146C`; `0x0801149E`; `0x0800FBA4` |
| Buttons: the events | `0x0800F484`; `0x0800F694` |
| Which functions the board takes: only 1, 2, 5 and 10 | `0x080113C0` |
| Checksum table | `0x08019585` |

</details>

The display code is written for a display of 128 x 32 pixels with an SSD1306 driver chip, on the control board's I2C bus. How it is wired is on [display and controls](../hardware/display-and-controls.md#where-it-hangs).

### What looks usable and is not

The board driver offers four more names beside the five topics above, and none does anything useful here. The topics `/ros_robot_controller/set_motor`, `/ros_robot_controller/pwm_servo/set_state` and
`/ros_robot_controller/sbus` [lead nowhere](ros2-topics.md#topics-that-look-useful-and-do-nothing), because the board has no circuit or socket for them. **Never call** the service `/ros_robot_controller/pwm_servo/get_state`, because every call
[ends the board driver](servo-control.md#ask-a-servo-where-it-really-is).

How this is known: [Hiwonder's schematic](../overview/references.md#maker-schematic) for the missing circuits, Hiwonder's code (`ros_robot_controller_node.py`) for the error.

**Next:** [maker applications](maker-applications.md), for the ready-made programs that use the camera, the gamepad and the voice, or [display and controls](../hardware/display-and-controls.md), to learn where each part sits and what its signals mean.

## Open questions

You can write a program with this page, but test each part on your robot before you rely on it. It is open which module the examined robot's display is, whether its light blinks as asked, and what stops the legs when the
gamepad is switched off. Tests that settle what is fitted (the display's type, lights at the start, KEY2, the gamepad's receiver) are listed on
[display and controls](../hardware/display-and-controls.md#open-questions).

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Display:** publish texts of 18, 20 and 23 characters on line 1 and count the characters that show; then send an empty text and see whether the line goes blank. It settles the line length and the clearing.
- TODO(robot-on): **Buzzer:** with the robot's programs running, send the one beep of that section on the topic and record its sound; never send `repeat` 0. That the buzzer works is reported by the robot's owner; this settles whether the topic reaches it, and with which pitch and length.
- TODO(robot-on): **Lights:** send the three blinks and watch which light blinks and how long; then send light 2 and see that nothing happens. It settles which light is LED1 and which byte order the board expects.
- TODO(robot-on): **Buttons:** echo the topic and click K1 twenty times; count how often `state` 1 and `state` 0 arrive, and listen for the board's own beep. Then hold K1 for 3 seconds with the robot on a stand and hands away. It settles whether clicks and long presses reach ROS. Leave K2 alone, because the legs can move.
- TODO(robot-on): **Gamepad:** with `/joystick_control` ended and the robot supported, echo the topic and move every control of the pad. It settles the order, the signs and which letter is which shape. Then switch the pad off and say what the topic does.
- TODO(robot-on): **Gamepad:** with the robot on a stand, walk with the left stick, let go, and see whether the legs go on stepping; then switch the pad off during a walk. It settles what stops the robot.
- TODO(ask-maker): **Display:** the type of the display, and whether every kit has one.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>16 places cited</summary>

  - src/bringup/launch/bringup.launch.py, joystick_control_launch
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions set_buzzer and set_led
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions set_buzzer_state and main
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_oled_state
  - src/example/example/body_control/include/oled.py
  - src/driver/controller/controller/oled_show.py
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function set_oled_text
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_buzzer_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function set_buzzer
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_led_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function set_led
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_button
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function packet_report_key
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions packet_report_key and get_button
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_gamepad

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 1, buttons K1 and K2
  - sheet 1, serial download circuit and buttons
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): section 1.3.5.3
- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2)): section 2.10
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))

  <details>
  <summary>10 places cited</summary>

  - address 0x080106A0
  - address 0x080114B0
  - address 0x0800F6C0
  - address 0x0800F7E4
  - address 0x080086F0
  - address 0x0801146C
  - address 0x0800FBA4
  - address 0x0800F418
  - address 0x0800F38C
  - address 0x0800F5A8

  </details>

- [WonderEcho Pro command words](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#Command%20Word%20Broadcast%20Protocol%20English%20Template.xlsx) ([details](../overview/references.md#maker-wonderecho-pro-command-words))
- [Jetson.GPIO](https://github.com/NVIDIA/jetson-gpio) ([details](../overview/references.md#nvidia-jetson-gpio-source))
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source)): rclpy/rclpy/executors.py, class SingleThreadedExecutor

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
