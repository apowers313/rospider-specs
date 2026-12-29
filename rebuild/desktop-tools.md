<!--
title: Desktop tools
description: "How to write the maker's five window programs again -- what they share, the way to the servos, then the settings program and the motion editor with each control, step, wait, message and file, and tests."
part: rebuild
status: draft
order: 43
group: Settings, files and tools
-->
# Desktop tools

The desktop tools are five small window programs with which a person prepares the robot for work. The settings program says which hardware the robot has, and the motion editor makes its stored motions. The servo tool sets up single servos, the color tool tunes the color limits, and the picture collector saves training pictures. No robot program calls them, so the robot walks without them. They meet the rest of the robot in the files they leave behind and in the packets that two of them send to the servos; a rewrite must match those and little else. Remember one thing before you open any of them: in the motion editor and the servo tool, a position slider moves a joint the moment you drag it.

This page rests on the programs as they lie on the examined robot, read completely, and on the maker's manual. Nobody ran the tools for it, so every step here is the maker's code, not tried on the robot. The maker's public code does not contain these programs. Labels and short messages are given as the English windows show them. Long questions are given by their sense and places only roughly, because no program reads them and a rebuild need not look the same. The [servo tool](desktop-tools-servo-tool.md) has a page of its own, and so have [the color tool and the picture collector](desktop-tools-camera-programs.md). Read first: [servos](../hardware/servos.md), for the numbers of the servos and what an offset is, and [file formats](file-formats.md), for the files that these programs share with the robot's.

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servo-id-write-reaches-all form=short -->
- HAZARD: Writing a servo ID to the broadcast address 254 gives every connected servo that ID. ([full text](../hardware/servos.md#replace-a-servo))
<!-- END GENERATED -->

The drawing shows what each tool reads and writes, and who uses the result. Only the motion editor and the servo tool reach the servos, and both do it in the same way.

```mermaid
flowchart LR
  V(["camera pictures"]) --> K["picture collector"] -->|writes| J[("training pictures")]
  V --> L["color tool"] -->|"reads, writes"| C[("lab_config.yaml")]
  T["settings program"] -->|"reads, writes"| R[(".typerc")]
  C --> P["robot's programs,<br/>at their next start"]
  R --> P
  E["motion editor"] -->|"reads, writes, deletes"| D[("*.d6a files")]
  D --> W["walking program,<br/>when it plays a motion"]
  E --> X["the way to the servos,<br/>shared by both tools"]
  S["servo tool"] --> X
  X -->|"servo packets"| B["control board"] --> M["servos"]
  X -->|"stop or go on<br/>receiving"| N["board driver"]
```

## How a tool's work reaches the robot

Follow one new motion. You start the motion editor in the container, the Docker container in which the robot's programs run. The editor finds the board driver (`/ros_robot_controller`), the program that normally talks to the control board. It asks the driver to stop receiving, because two programs that read one serial port steal each other's bytes. About 5 s later the window opens.

You drag the slider of servo 7 to 612. The editor writes a packet to `/dev/rrc`, the serial port of the control board. The board passes the position on, and the joint moves at once. When the pose is right you press "Add action", and the 24 slider values become a row of a table, with a time. More poses make more rows. "Save action file" writes the table to a file with the ending `.d6a`. You close the window, and the editor asks the driver to receive again. From now on the motion belongs to the robot. When a program asks for it by name, the walking program (`/controller`) finds the file and [plays it row by row](stored-motion-files.md#how-it-works).

The other tools are simpler, because they leave out the serial port or the file. The settings program and the color tool rewrite a text file, which the robot's programs read at their next start. The servo tool writes into the servo itself, which keeps the values without power.

This has three consequences:

- A rewritten tool works with the original robot if its files have the right format and its packets the right bytes.
- The settings program and the color tool write their file in place, and the motion editor deletes the old one first, so a crash during writing can cost you the file.
- A tool cleans up only when its window is closed. If it is killed, the board driver stays silenced.

How this is known: Hiwonder's code.

## What you need

All of the software is part of Ubuntu or ROS; nothing here comes from the maker. The versions are those in the container. A sixth window program, for marking pictures, is public and need not be written again; see [marking program](desktop-tools-camera-programs.md#marking-program).

| What | Version in the container | Used by |
|---|---|---|
| Python | 3.10 | all |
| PyQt5, the library that draws the windows (`python3-pyqt5`) | 5.15.6 | all |
| Qt's database part (`python3-pyqt5.qtsql`, `libqt5sql5-sqlite`) | 5.15.6, 5.15.3 | motion editor, to read files |
| `python3-psutil` | 5.9.0 | settings program, color tool |
| OpenCV, NumPy, PyYAML, `rclpy`, `cv_bridge` | those of the [container](../software/container.md) | color tool, picture collector |
| A Chinese font on the desktop | any | the Chinese texts |

### Where the tools lie and what they leave behind

The maker's scripts start each tool by the path of its `main.py`, so keep the folder names. All folders lie in `/home/ubuntu/software`. The files of the last column must match exactly, because other programs read most of them; the links lead to their formats. A file without a path lies in the tool's own folder.

| Tool | Folder | Window title | Size in pixels | Files |
|---|---|---|---|---|
| settings program | `tool` | `setup tool 1.0` | 750 x 350 | [`/home/ubuntu/ros2_ws/.typerc`](file-formats.md#switches-file) |
| motion editor | `actionset_editor` | `ROSpider 1.0` | 1467 x 904 | [`ActionGroups/*.d6a`](stored-motion-files.md#file-format) |
| servo tool | `servo_tool` | `Servo Tool` | 1200 x 620 | none |
| color tool | `lab_tool` | `LAB_Tool 1.0` | 1370 x 680 | [`lab_config.yaml`](file-formats.md#color-limits) |
| picture collector | `collect_picture` | `collection 1.0` | 700 x 650 | [`config.ini`](file-formats.md#settings-of-the-picture-collector), and [`JPEGImages/*.jpg`](file-formats.md#training-pictures) in the folder that you choose |

The color tool and the picture collector take their pictures from the topic `/depth_cam/rgb/image_raw`; a topic is a named channel on which ROS programs send messages. The computer and the [container](../software/container.md) share `/home/ubuntu/software`. The tools run in the container, because they need its Python and ROS 2, but their windows appear on the computer's screen; the [start-up chain](start-up-chain.md) tells how. The one-line starters and the icons are on [helper scripts](helper-scripts.md#the-starters-of-the-windows).

How this is known: Hiwonder's code (`main.py` and the generated window files of each folder); versions from the package list of the container.

## Behavior that all tools share

Inside the windows much is alike, so build these parts once. The last one matters most: an error that you do not catch ends the program.

### Language

Each window has two round buttons, Chinese (written in Chinese) and `English`, which change all texts at once. This page gives the English texts. The Chinese ones say the same, and no program reads them, so translate them yourself.

Four tools choose the first language by the switch `ASR_LANGUAGE`. They treat an unknown word differently: the settings program takes English only for the word `English`, while the other three take Chinese only for `Chinese` and English for any other word. If the variable is not set, all open in Chinese. The motion editor ignores the switch and always opens in Chinese.

### Window, buttons and messages

All windows but the motion editor's open in the middle of the screen. The settings program, the color tool and the picture collector have a fixed size. The other two can be made smaller, and the motion editor also up to 96 pixels higher.

Buttons act when the mouse button goes down, not when it is let go. Only Run and the arrow of a row in the motion editor, and Add, Delete and the camera button of the color tool, wait for the whole click. The window's own close button asks `quit?` (motion editor `Quit?`, servo tool `exit?`) with Yes and No, No being the default. No leaves the window open. A Quit button in the window, where there is one, does not ask.

A notice has a text and one button OK, and it waits for you. A question has OK and Cancel. The settings program and the color tool also have a tip: a small frameless window of 300 x 100 pixels that opens 50 ms after the action and closes by itself.

### Files and errors

The starters run the tools in the container as the account `ubuntu`, which owns the files they write. Because the text files are written in place, their owner and mode stay as they were.

An error that nobody caught ends the program, because PyQt5 ends the whole process when a function called by a button raises one (inferred). Where this page says "ends the program", that is meant. Catch such errors in yours.

How this is known: Hiwonder's code; the ending of the program follows from PyQt5's rule since version 5.5.

## Settings program

The simplest of the five shows what robot this is and changes five switches in `/home/ubuntu/ros2_ws/.typerc`. That file tells the robot's programs which camera, lidar and microphone they have; [configuration](../software/configuration.md) says what each switch does. The tool's icon on the desktop is called Tool.

### What it shows

The upper half of the window holds the five switches in two columns, each as a list of choices:

| Label | Choices, in this order | Switch |
|---|---|---|
| Depth Camera | `aurora`, `usb_cam` | `DEPTH_CAMERA_TYPE` |
| Lidar | `LD19` | `LIDAR_TYPE` |
| Machine | `ROSpider` | `MACHINE_TYPE` |
| ASR | `Chinese`, `English` | `ASR_LANGUAGE` |
| Mic Type | `xf`, `WonderEchoPro` | `MIC_TYPE` |

Lidar and robot have one choice each, so only camera, language and microphone can really be changed here. ASR is speech recognition.

The lower half only informs, and at the lower right stand the buttons Save, Apply and Quit. Each line of information is made in this way:

| Label | What stands beside it |
|---|---|
| AP Name | the name of the robot's hotspot, in a field that can be typed into without effect; see below |
| Version | first and third part of `VERSION`, two blanks between; cannot be selected |
| Operating System | `NAME`, one blank and `VERSION` of `/etc/os-release`, with each round bracket of `VERSION` turned into a blank, and directly after it `+ ROS2 Humble`. For example `Ubuntu 22.04 LTS  Jammy Jellyfish + ROS2 Humble` |
| Kernel Version | system, release and machine type of the kernel, joined by `_` |
| Disk Capacity | `Total:<t>G  Free:<f>G` of the file system `/`, in units of 1024^3 bytes, rounded to two decimals without a closing zero (`57.1`, not `57.10`) |
| Memory | the same form, for memory; free means available |
| `Ethemet` (spelled so) | the first address with a network mask of an interface whose name contains `eth`, but not 127.0.0.1; else `Wired network not connected` |
| WLAN | the first address with a network mask of an interface whose name contains `wlan0`; if it has none, `Not connected to wireless network`; if there is no such interface, `Wireless card not detected` |

If several interfaces fit, the two lines choose differently. For `eth` the first one that has an address counts, also one of Docker's own whose name begins with `veth`. For `wlan0` the last one counts, even if it has no address. IPv4 stands before IPv6, so an IPv6 address appears only where there is no other. "Free" of the disk is what an ordinary account may still fill, without the reserve for root.

Because the program runs in the container, the operating system is the container's Ubuntu 22.04. The kernel, the memory and the addresses are the computer's, because the container shares them. The disk line shows the storage that holds the container, which is the computer's too.

The hotspot name is `WN-` and up to eight characters of the computer's serial number, chosen [as the start-up check does it](start-up-chain.md#the-program-startup_check) but not filled up when the number is short. If `/proc/device-tree/serial-number` is missing, the tool ends before its window opens. The line shows this built-in name even after you have [changed the name](../software/network.md), for two reasons. The settings file `/home/ubuntu/wifi_manager/wifi_conf.py` is not visible in the container. And the tool would look in it for a variable `HW_WIFI_AP_SSID`, while the Wi-Fi program uses `WIFI_AP_SSID`. Use the second name in yours.

### What it does at the start

The tool collects all that it shows before the window opens, in four steps:

1. Read the whole of `.typerc`. For each of the five switches and for `VERSION` find the first line that contains `export`, one blank and the name. The value is the text between the first and the second `=` of that match, without the end of line. No quotation mark is removed. A last line without an end of line is not found.
2. Split `VERSION` at `|`.
3. Fill the choices and select the present values. A missing line, or a value that is not among the choices, raises an error, and no window opens.
4. Fill in the information. It is read once and not refreshed, except the two addresses, which are read again when you change the language.

### What Save, Apply and Quit do

**Save** changes the file in two steps:

1. Read `.typerc` again. In the order camera, lidar, robot, language, microphone replace **every** `=<old value>` in the whole text by `=<new value>`.
2. Write the file. Show the tip `Save Success` for 0.5 s.

The old value is the one read at the start of the program; only for the robot is it read anew. So a second Save in the same session that changes the same switch again finds nothing to replace and still reports success. In yours read the old values anew, and replace only the line of the switch.

**Apply** is meant to bring the new settings into use:

1. If Save was not pressed since the start, do the same writing first.
2. Beside the window, run `systemctl restart start_app_node.service` and, when it has returned, `systemctl restart find_device.service`. The tool does not look at the results.
3. Show the tip `Restart Service...` for 15 s, whatever happens. A second press while the two commands still run starts no further ones.

In the container the restart most likely reaches nothing ([known problem](../software/configuration.md#the-apply-button-of-the-makers-settings-program-probably-does-nothing)). Apply has a second fault. It does not count as Save, so each Apply writes until Save was pressed once. From then on no Apply writes any more, and a change made after the Save is lost. Write at every Apply in yours.

**Quit** ends the program at once.

### A copy that works

A copy can stay in the container, where the file is an ordinary file. Then let Apply write the file and tell the owner which command to run on the computer: `sudo systemctl restart start_app_node.service`. Do not run it from the window, because the restart makes the robot take its start pose. Legs and arm move, so the robot must first stand on the floor or on a support.

If your copy shall run on the computer instead, it reaches the file through Docker. Call `sh` and not the usual zsh, because zsh reads the file `.typerc` at its start and prints nine lines before yours. These two calls read the file and write it from the standard input; the second keeps owner and mode, and puts the new file in place only when it is whole (not tried on the robot):

```sh
docker exec -u ubuntu rospider cat /home/ubuntu/ros2_ws/.typerc
docker exec -i -u ubuntu rospider sh -c 'f=/home/ubuntu/ros2_ws/.typerc; cp -p $f $f.new && cat > $f.new && mv $f.new $f' < new.typerc
```

Read the file once more afterwards and compare, because a broken pipe looks like the end of the text.

How this is known: Hiwonder's code (`tool/main.py`, `message_main.py`, `ui.py`); the choice of the addresses and the free space from the rules of psutil. That Apply reaches nothing is inferred. The two commands are this spec's own.

## Reaching the servos

The settings program never touches a servo, but the next two tools do, and they share the way to it. Both open `/dev/rrc` themselves with a private copy of the [board driver library](board-driver-library.md). The copy sends the same bytes but differs in one point that matters: it does not stop receiving after five quiet seconds.

### Silencing the board driver

If the robot's programs run, the board driver already reads that port, and the two readers would take each other's answers. So at its start, before the window shows, each tool does the three steps below. The servo tool first shows a notice and waits for its OK.

1. Run `ros2 topic info /ros_robot_controller/enable_reception` and look for the word `Subscription` in the answer. It stands there whenever the topic exists, so it means "the driver runs".
2. If it runs: publish one `std_msgs/msg/Bool` with `data: false` on that topic with `ros2 topic pub --once`, in the background, and wait 4 s.
3. Start reading the port itself, and wait 1 s.

The way back comes at closing with Yes, or with Quit in the servo tool. Ask as in step 1 whether the driver runs **now**, and stop reading. If it runs, wait 1 s, publish `data: true` and wait 2 s. Asking again matters, because the robot's programs may have been stopped or started while the window was open. A driver started in that time reads the port beside the tool, so close the tool before you start them.

So the maker lets you open these tools while the robot's programs run, and the manual tells you to. But while a tool is open, ROS gets no battery, motion sensor, button or gamepad reports. Servo commands of the robot's programs still go out and mix with the tool's. And if the tool is killed, reception stays off until somebody sends `true`. The program behind `button_scan.service` on the computer is not told to stop. By its code it holds the port open but never reads from it, so it takes no answer away. It only adds a beep when somebody presses KEY1 or KEY2.

### Asking a servo

Once the port is its own, a tool can ask a servo for a value. Each question is asked again, up to 31 times with 10 ms between, while the board answers "no answer from the servo". After that the tool gives up and has no value. If the board itself sends nothing, the library waits without end and the window hangs. Give yours a limit of 0.1 s for each question. Why so much, and what else a safe reading does, is told with [the board driver library](board-driver-library.md#a-servo-read-that-cannot-hang).

So yours must tell two silences apart. A packet with a status other than 0 comes from the board and means that the servo is silent; ask again, up to the 31 times. No packet at all within 0.1 s means that the board is silent. After three such questions in a row stop the whole action, not only this servo, and say that the control board does not answer. Otherwise "Read angle" with a dead board would ask for more than a minute (the three are this spec's choice).

This is one exchange, the position of servo 1; all [other questions and answers](../api/control-board-serial-protocol.md#reading-a-servo) have the same shape. How to open the port, with 1000000 bit/s and the lines RTS and DTR off, is on the [library's page](board-driver-library.md#opening-the-port).

| Packet | Meaning |
|---|---|
| `AA 55 05 02 05 01 6F` | question: function 5, two bytes, subcommand 5 (position), servo 1 |
| `AA 55 05 05 01 05 00 64 02 B3` | answer: servo 1, subcommand 5, status 0, position 612, low byte first |
| `AA 55 05 05 01 05 FF 00 00 BC` | status not 0: the servo did not answer, and the value means nothing |

### Moving a servo

Every move is a packet of its own for one servo. The tool holds the position to 0 to 1000 counts (one count is 0.24 degrees) and the time to 0 to 30000 ms. Neither tool looks at the limits stored in a servo. The tool divides the time by 1000, and the library multiplies it again and drops the fraction. So 187 of the times up to 30000 go out 1 ms shorter; the first of them is 1001 ms, which is sent as 1000. Nobody can notice this; keep whole milliseconds in yours.

### The packets

The bytes follow the [serial protocol](../api/control-board-serial-protocol.md). Compare yours with these examples, one for each action. After each packet but a move, a question or its answer, the library waits 20 ms.

| Action | Packet for servo 1 |
|---|---|
| slider of the motion editor to 612, 20 ms | `AA 55 05 07 01 14 00 01 01 64 02 95` |
| Reset servo, 500 in 1000 ms | `AA 55 05 07 01 E8 03 01 01 F4 01 F5` |
| release (Manual) | `AA 55 05 02 0B 01 B3` |
| try an offset of -7 | `AA 55 05 03 20 01 F9 E2` |
| store the offset | `AA 55 05 02 24 01 6A` |
| move at full speed to 500 | `AA 55 05 07 01 00 00 01 01 F4 01 33` |

An offset is a small correction that shifts the zero of one servo. It takes two packets, because the first only tries it and the second makes the servo keep it.

How this is known: Hiwonder's code (`servo_controller.py`, `bus_servo_control.py` and the library in both folders); the packets were computed with the checksum of the serial protocol page; that the manual opens the editor on a running robot: [the motion control course](../overview/references.md#maker-manual-chapter-2) section 2.11.

## Motion editor

The motion editor makes the [stored motion files](stored-motion-files.md). It shows the robot from above with one group of controls for each servo, and below it a table in which each row is a step of the motion. You make a pose with the sliders or by hand, add it as a row, play the table to see it, and save it.

**HAZARD:** hang the robot up or rest its body on a support before you open the editor. "Manual" releases all 24 servos at once and the robot drops. "Reset servo", a slider, a step or a motion moves the joints at once, and nobody checks whether the robot can stand in that pose. To recover from "Manual", support the body and the arm, then press "Reset servo" or run a step with a time of some seconds.

### Servo controls

The robot is drawn with its front at the bottom, so the odd (left) servos stand on the right. The arm stands in the middle, with servo 24 at the top and 19 at the bottom. Each servo has three controls:

1. **Position slider,** 0 to 1000, at first 500. For every new value that **you** give it the editor sends a move of 20 ms to that servo and writes the value into the field, so the joint follows the drag at once. The mouse wheel and the arrow keys change a slider too, by one count at a time (from Qt's rule).
2. **Number field,** 0 to 1000. Typing does nothing until you press Return, the large key. Then for each of the 24 servos in order the slider takes the value of the field and a move of 500 ms goes out. An empty field ends the program, after the servos before it were sent. The field also lets you type 1001 to 9999, although its range ends at 1000; slider and move then stop at 1000.
3. **Offset slider,** -125 to 125, with its value beside it. It is locked until you [read the offsets](#offsets). Once unlocked, it sends the offset to the servo for every new value. The joint moves; nothing is stored yet.

When the **program** sets sliders, no packet of 20 ms goes out. Return, "Reset servo" and the arrow of a row set the 24 sliders and send exactly one move for each servo, with 500 ms, 1000 ms or the time of the row. "Read deviation" sets the offset sliders without a packet. So in yours switch the slider's own sending off while the program sets it, or a slow move becomes a jump.

Return works for the whole window, not for one field. If you type a duration and press Return, all 24 joints go to the values of their number fields (inferred from Qt, which hands on a key that a field does not use). In yours let Return act only in the number fields.

A letter at each side of the number field says where the joint goes: the left one toward the lower end, the right one toward the higher end. The right letter is thus the direction of rising counts, as listed on [servo set-up](servo-setup.md#build-the-servo-in). In English a small list beside the robot explains the letters: U up, D down, F front, B back, L left, R right, O open, C close. For servos 1 to 6 the pairs are U D, D U, U D, D U, B F, F B, and the same for 7 to 12 and 13 to 18, because the three pairs of legs are alike. For the arm, 19 to 24, they are R L, F B, F B, F B, R L, C O.

### The table of steps

The poses are collected in the table. Its columns are an empty one, `Index`, `Time` (ms), and `ID:1` to `ID:24`. A click selects a whole row and puts a small button with an arrow into its first column. A double click on a servo's number lets you type another; it is not checked. The time cannot be typed in the table.

Beside the table stand a field "Duration" (at first 1000), a small box beside it that locks the duration, and "Total duration" in seconds, the sum of all times / 1000. The duration field is meant for 20 to 30000 but lets you type any whole number up to 99999. Add, Update, Insert and Read angle look at it when they are pressed: under 20 they say `Run time must be greater than 20ms` and change nothing, and an empty field ends the program. A time above 30000 goes into the table and the file as it is. The moves are then sent with 30000, but the player waits the full time.

Every button also leaves one row selected. The last column says which, because Run begins there.

| Button | What it does | Selected afterwards |
|---|---|---|
| Add action | new last row: the duration and the 24 **slider** values. A number typed into a field but not sent with Return is not taken | the new row |
| Update action | replaces the time and all positions of the selected row by the duration and the slider values | the same row |
| Insert action | the same as a new row above the selected one | the new row |
| Delete action | removes the selected row | the row above the removed one; row 1 if the first was removed (from Qt's rule) |
| Action upward, Action down | exchange the row with its neighbor, time included; at the first or the last row nothing happens | the row that was moved |
| Manual | sends "release" to servos 1 to 24, then says `success` | the same row |
| Read angle | new last row with the duration and the positions read from servos 1 to 24, in order, as they come. The sliders do not move | the new row |
| right click on the table, `Delect all action` | asks, then empties the table | none |
| arrow in the row | sends the 24 moves with the row's time, sets sliders and fields to them, and writes the time into the duration field unless it is locked | the same row |

After each button the rows are numbered anew from 1. "Manual" and "Read angle" belong together: release the servos, pose the robot by hand, then read the pose. A position read by hand can lie below 0 or above 1000; it is stored so and held to the range only when it is played.

Two cases go wrong in the original, and both need a message in yours:

- **A servo gives no position.** "Read angle" stops and leaves an empty row without a message; with a duration under 20 it leaves one too, after its message. The next button then ends the program (inferred). Read all positions first, and add the row only if all came.
- **No row is selected.** In a table with rows this is rare, because every way of filling it selects one. Then Update, Insert and "Action upward" do nothing, and Delete and "Action down" end the program. Run says `Running error`, and its button goes on reading "Stop" until you press it again. On an empty table none of them does anything, only Run gives its [message](#playing-the-table).

### Playing the table

**Run** plays from the selected row to the last, so that you can see the motion before you save it. The button then reads "Stop".

1. Send the 24 moves of the selected row, servo 1 first, each with the row's time.
2. Wait. Select the next row, send it, and so on.
3. After the wait of the last row: with "Loop" ticked when Run was pressed, begin again at the row where Run began. Otherwise say `Run over!` and select row 1.

"Stop" stops the waiting, says `Run over!`, and leaves the servos moving to the last row sent, which stays selected. With an empty table Run says `Please add action first!`. If a cell of a row is empty or no whole number, the servos before it are sent, and the program says `Running error`. The run does not end there: it goes on with the next row, even while the message still stands on the screen.

**While a run plays, everything else stays usable,** and nothing is locked. The player holds only the list of waits from the start; the positions come from the table at the moment when their row is due, so a changed cell is played. The next row is always the one after the **selected** row, so a click on another row makes the run go on from there. If the list of waits runs out by that, the program ends. Sliders and the other buttons send their packets between those of the run.

The waits come from Qt's usual timer, which may be up to 5 percent off (from Qt's rule), so do not use a run in the editor to measure a time.

The waits have a fault: they are taken from the table beginning with row 1, not with the row where Run began. If Run begins at row s, the wait after row s + j is the time of row 1 + j. Started at row 1 all is right. In yours take the time of the row that was sent.

Run and "Run action" leave sliders, fields and duration as they are; only the arrow in a row sets them. So "Add action" after a run stores the sliders, not the pose in which the robot stands. Press the arrow first, or use "Read angle".

### Opening and joining files

A finished table becomes a file, and a file can come back into the table. The folder is `/home/ubuntu/software/actionset_editor/ActionGroups`; it is made if it is missing. "Action list" holds the names of all `.d6a` files in it, sorted, without those that begin with a dot.

**Open action file** asks for a file with the ending `.d6a`, replaces the table by its rows, selects row 1 and shows the path above the table. Its window begins in the folder above but can go to any other. Cancel changes nothing but empties the path shown. The columns are taken by their **place**, whatever their names: the first is the number, the second the time, the next 24 the servos. The file's own numbers are shown until the next button numbers the rows anew. Three kinds of bad file are treated differently:

- A file that is not a database, or has no table `ActionGroup`, leaves the old table and gives no message, but its path is shown all the same.
- A row whose time is no number stops the loading with `Wrong action group format`.
- For a column that the file lacks, the cells hold the word `None` (inferred). Among the robot's files this concerns only `wave_and_grip`, with 23 servo columns: `ID:24` shows `None`. Such a table cannot be saved, and a run sends servos 1 to 23 of each row and then says `Running error`.

**Integrate file** appends the rows of a second file, numbered on, adds its time, and selects row 1. The path shown stays that of the first file.

### Saving

**Save action file** can lose an old motion, so do not copy its order of steps:

1. Refuse an empty table with `The action list is empty, nothing to save`.
2. Ask for a name with the usual window for saving a file. It begins in the folder of the motions, but any other folder can be chosen; only a file in the folder of the motions is found by the players. Then delete a file of exactly the path that came back. Cancel ends here.
3. Add `.d6a` if it is missing, and write a [new database](stored-motion-files.md#file-format).
4. Read the list of motions again.

Each fault below passes without a message:

- You type the name of an existing motion **without** the ending. The old file is not deleted, making the table fails, and nothing is saved.
- The name holds a blank or a sign that a shell understands. The old file is not deleted right either.
- A cell is empty or holds a word. The old file is already gone when the writing fails, and a file with the table but without rows is left.

In yours check all cells first, write to a new file, and rename it.

### Playing and deleting files

These buttons work on the file chosen in "Action list", not on the table.

**Run action** plays the file from the disk with a player of its own. It takes the steps of [the player](stored-motion-files.md#the-player), but each position goes out as one packet to the control board, and nothing is published. A second motion is ignored while one plays. **Stop** acts before the next row.

This player and [the one of the table](#playing-the-table) do not know each other. Each has its own Stop: the button "Stop" here ends only the file, and the button "Run", which reads "Stop" during a run, ends only the table. If both play, their packets mix, and each servo follows the last one. Three more cases need care in yours:

- **A name that does not exist,** or an empty list, prints a line in the terminal. It also makes the player forget that another motion is playing, so a second one can start beside it.
- **A file that is no motion** leaves the player "playing" for ever: no further motion starts until the editor is opened again.
- **Closing the window during a motion** does not end the motion. It is played to its last row, while the board driver already receives again (inferred from Python's rule for threads). Stop it before you close.

**Erase single** asks and deletes the chosen file. **All erase** asks and deletes **every** motion in the folder, among them `init` and `01`, without which the robot does not take its start pose. Keep a copy of the folder, because the manual says that this cannot be undone.

No name is refused when you save, also not `stop`, `dance_1`, `dance_2` and `dance_3`, which the [walking program](../api/walking.md#controllerrun_actionset-topic) never plays as files.

### Offsets

The editor can also trim the joints, one [offset](servo-setup.md#trim-the-zero) for each servo. The work has three steps:

1. **Read deviation** unlocks the 24 offset sliders, asks each servo for its stored offset and shows it. It says `success!`.
2. Drag an offset slider: the joint moves to its trimmed place.
3. **Download deviation** sends "store" to servos 1 to 24, says `success!` and locks the sliders. Without step 1 it says `Please read the deviation first!`.

If one servo does not answer in step 1, the reading stops with an error in the terminal and no message. The sliders are then unlocked but do nothing until a reading succeeds, while "Download deviation" already works. The program holds a sentence for this case that names the failed servos, but it can never appear. Use it in yours.

**Reset servo** stands beside these buttons but does not touch the offsets. It sends all 24 servos to 500 in 1000 ms and sets sliders and fields to 500.

### Two files to leave out

Two more programs lie in the folder, and a rebuild needs neither. `action_change.py` is run by hand and was used once by the maker, to bring motions with 18 servos to 24. It reads every file of `ActionGroups`, takes the time and 18 servo columns, adds 500, 720, 130, 150, 500, 500 for servos 19 to 24, and writes the result into a subfolder `new`. On files that already have 24 servos it would overwrite the arm. `control_demo.py` calls a function that does not exist, and so does nothing.

How this is known: Hiwonder's code (`actionset_editor/main.py`, `servo_controller.py`, `action_group_controller.py`, `action_change.py`, `Ui.py`); purpose of the areas: [the motion control course](../overview/references.md#maker-manual-chapter-2) section 2.11; what a number field accepts and which row is selected after Delete, from the source of [Qt](../overview/references.md#qt-qtbase-source) (files `qvalidator.cpp`, `qitemselectionmodel.cpp`).

## Servo tool

While the motion editor works with all 24 servos, the servo tool is made for **one** servo connected alone. It reads and writes what a servo keeps after power-off: its ID, offset and limits. It takes the same way to the servos as the motion editor, but everything else about it stands on [a page of its own](desktop-tools-servo-tool.md), with its tests.

## The tools with a camera picture

The last two tools never touch a servo; they look through the camera. The color tool (`lab_tool`), the picture collector (`collect_picture`) and the marking program (`roLabelImg`) have [a page of their own](desktop-tools-camera-programs.md), also with their tests and with a clash of two libraries that both windows must get round.

## Check your copy

None of these tests needs a robot, and none should be made on one. For the motion editor and the servo tool use a serial port made by a program, for example a pair of `socat` terminals, and read what arrives at its other end.

### Test the settings program

Give it this file as `.typerc`. Its last line has nothing to do with the robot; it shows whether a Save changes more than it should.

```sh
export VERSION="|V9|test|2030-01-02|"
export LIDAR_TYPE=LD19
export DEPTH_CAMERA_TYPE=aurora
export MACHINE_TYPE=ROSpider
export ASR_LANGUAGE=English
export MIC_TYPE=xf
export OTHER=xfce
```

Where a good copy should differ from the original, the table says so:

| Do | The original gives |
|---|---|
| Open it | Version `V9  2030-01-02`; `aurora`, `LD19`, `ROSpider`, `English`, `xf` |
| Choose `WonderEchoPro`, Save | `MIC_TYPE=WonderEchoPro`, but also `OTHER=WonderEchoProce`; a good copy changes only the first |
| Choose `usb_cam`, Save, then `aurora`, Save | the file still says `usb_cam`; a good copy says `aurora` |
| Open it with a fresh file, choose `WonderEchoPro`, press Apply without Save | the switch is written, then a restart of the two services is asked for, in their order. A good copy writes at every Apply and names the command to the owner instead of running it |
| Put `LIDAR_TYPE=MS200` into the file and open it | it ends with an error |

### Test the motion editor

These tests go from the start of the program over the packets and the table to the files. The tests of the servo tool are on [its own page](desktop-tools-servo-tool.md#check-your-copy). Where only one result is given, original and good copy agree.

| Do | Expected |
|---|---|
| Open it while something subscribes to `/ros_robot_controller/enable_reception` | one message false about 5 s before the window shows; after closing with Yes, one message true |
| Move slider 7 to 612 | the last packet is `AA 55 05 07 01 14 00 01 07 64 02 44` |
| Type 500 for all, press Return | 24 packets with servos 1 to 24 in order; the last is `AA 55 05 07 01 F4 01 01 18 F4 01 94` |
| Slider 7 at 612; press "Reset servo" | exactly 24 packets, all with 1000 ms (`E8 03`); a packet with 20 ms (`14 00`) among them means that the slider sent one of its own |
| Four rows of 1000 ms, Run from row 1; during row 1 change `ID:1` of row 2 to 600 | row 2 sends 600 for servo 1; a copy that locks the table refuses the change |
| Open `wave_and_grip` | 41 rows, `ID:24` without a number; a good copy says so and refuses to play it |
| Manual | 24 packets from `AA 55 05 02 0B 01 B3` to `AA 55 05 02 0B 18 B2` |
| Rows with 100, 200, 300 and 400 ms; Run from row 1 | rows begin at 0, 100, 300 and 600 ms; "Run over!" at 1000 ms; each wait within 5 percent |
| The same rows; Run from row 3 | original: rows 3 and 4 begin at 0 and 100 ms, end at 300 ms. Good copy: 0 and 300 ms, end at 700 ms |
| Type 300 into a field without Return, Add action | the row holds the slider's value, not 300 |
| Four rows, row 3 selected, Delete action; then Run | row 2 is selected, and the run begins there |
| Sliders at 500, a table whose last row has 600 for servo 1; Run, then Add action | the new row has 500 for servo 1 |
| Integrate file on a table with row 3 selected | the new rows stand last, and row 1 is selected |
| Save three rows, open the file with `sqlite3` | `Index` 1 to 3, 26 columns, whole numbers |
| Type `abc` into a cell, save under the name of an existing motion | original: the old motion is lost, the file has no rows. Good copy: a message, and the old file as it was |

How this is known: worked out from the maker's code; packets computed on 2026-12-29; the tools were not run.

## What a rebuild should not copy

The worst faults are those that lose your work without a message. Three faults are listed as known problems, because they also reach the owner of an original robot:

<!-- BEGIN GENERATED problems page=rebuild/desktop-tools.md -->
### The maker's settings program saves the same switch only once

- **Affects:** the maker's settings program (Tool), `.typerc`
- **What you see:** By the code a second change of the same switch in one session is not written, although the window says that it was saved.
- **Why:** The program replaces the value that it read at its start. After the first Save that value is no longer in the file, so nothing is found to replace.
- **What to do:** Close the program and open it again after each Save, or check the file with `grep export ~/ros2_ws/.typerc` in the container.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/software/tool/main.py, functions get_typerc and set_typerc

### The motion editor waits wrongly when a run begins in the middle of the table

- **Affects:** the motion editor (actionset_editor), button Run
- **What you see:** By the code a run that begins at a later row uses the times of the first rows as its pauses. The next step can begin before the servos have finished the last one, or too late.
- **Why:** The list of pauses is always read from the first row on.
- **What to do:** Select the first row before you press Run, or save the motion and play it with Run action.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/software/actionset_editor/main.py, functions button_run and runOline

### The motion editor does not replace a motion whose name is typed without its ending

- **Affects:** the motion editor (actionset_editor), stored motion files
- **What you see:** By the code the old motion stays as it was, and no message says so.
- **Why:** The program looks for a file of exactly the typed name, adds the ending afterwards, and then fails to make a table that is already there.
- **What to do:** Type the ending `.d6a`, or choose the old file in the list. Open the file again to see that the change is in it.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/software/actionset_editor/main.py, function button_flie_operate
<!-- END GENERATED -->

These others matter only to someone who writes the tools again:

- The settings program replaces `=<old>` in the whole file. Replace only the line of the switch.
- The motion editor is silent when a servo does not answer, and when a file is no motion. Give a message.
- The motion editor deletes an old motion before the new one is known to be whole. Write the new file first.
- The motion editor lets you change the table, move sliders and start a second motion while one plays. Lock them, and keep one Stop that ends everything.

## What it must copy to stay compatible

Little is fixed, because the robot's programs never see the windows:

- The files keep their names, places and [formats](file-formats.md). `.typerc` keeps its lines and comments.
- The message on `/ros_robot_controller/enable_reception` goes out before the port is read, and the one after it when the tool closes.
- No slider ever stores an offset. Only "Download deviation", and "Setting" and "Default" of the servo tool, do.

**Next:** [the servo tool](desktop-tools-servo-tool.md), then [the color tool and the picture collector](desktop-tools-camera-programs.md), the other three of the five windows.

## Open questions

What is open concerns only how the originals behave on the robot, not how to write your own.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Settings program:** open it from the icon, press Apply with the robot on a stand, and note whether `systemctl status start_app_node.service` on the computer shows a new start.
- TODO(robot-on): **Reaching the servos:** with the robot on a stand and the robot's programs running, press "Read deviation" ten times and note how often the window hangs.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic)): sheet 2, servo sockets
- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2)): section 2.11
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol)): section 4, command 13
- [Qt 5.15.3](https://github.com/qt/qtbase/tree/v5.15.3-lts-lgpl) ([details](../overview/references.md#qt-qtbase-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
