<!--
title: "Desktop tools: color tool and picture collector"
description: "How to write the two window programs that show the camera again -- tuning the color limits and saving training pictures, each step, control, message and file, a library clash, and tests."
part: rebuild
status: draft
order: 44
group: Settings, files and tools
-->
# Desktop tools: color tool and picture collector

Two of the maker's five window programs show the camera's picture. The color tool tunes the limits by which the robot's programs recognize a color, and the picture collector saves pictures for training a detector. Neither moves the robot. You write both;
a third program, for marking the saved pictures, is public. Your copies must fit the originals' files. The color tool must also work on a picture in the same order, because limits tuned with other steps do not fit the robot's programs. Remember one trap: in the original color tool,
just choosing a color or changing to the other list of colors can write the color file.

This page rests on the maker's programs, which were read completely but not run, so every step is "the maker's code, not tried". Read first: [desktop tools](desktop-tools.md), which has the versions and [what all windows share](desktop-tools.md#behavior-that-all-tools-share): language, closing, messages, and what "ends the program" means here.

The drawing shows that the two tools share the camera's picture but leave their results to different readers. The dashed arrows are a side effect: both can disturb other programs that show pictures with OpenCV.

```mermaid
flowchart TB
  V["camera program"] --> T["/depth_cam/rgb/image_raw"]
  T -->|pictures| L["color tool"]
  T -->|pictures| K["picture collector"]
  L -->|reads, writes| C["lab_config.yaml"]
  C -->|limits| P["programs that<br>look for colors"]
  L -.->|can disturb| Q["other programs that<br>show pictures"]
  K -.->|can disturb| Q
  K -->|writes| J["JPEGImages/*.jpg"]
  K -->|reads, writes| I["config.ini"]
  J -->|pictures| M["marking program"]
```

## How a picture passes through

Follow one camera picture. The camera program publishes it on the topic `/depth_cam/rgb/image_raw`; a topic is a named channel of ROS 2 on which one program sends and others listen. Each tool runs a node, its connection to ROS 2, in a thread of its own beside the window. The node turns every picture that arrives into RGB and keeps the newest two.

Every 30 ms the window takes one of these pictures, scales it to 640 x 480 and shows it. From here the tools differ. The color tool works out from the scaled picture which pixels lie within the limits, and shows them in white beside the camera's picture. When you press Save, it writes the limits, not the picture. The picture collector does nothing more
until you press Save. Then it scales the 640 x 480 picture once more, to the size you want, and writes it as a JPEG file.

The robot's camera program sends the picture as `bgr8`, blue first. The originals let `cv_bridge` turn it into `rgb8`. If yours takes the bytes as they come, it must exchange red and blue itself, or every color limit is wrong. The [tests of the conversion](file-formats.md#check-your-copy) show this mistake.

This has two consequences. Whatever the camera sends, both tools work on 640 x 480, so a picture of 640 x 400 is stretched in height. And the tools meet the rest of the robot only in files, so your copy fits if it writes [the same files](file-formats.md).

## What you need

Both tools are Python programs that run in the container, with the [software that all desktop tools use](desktop-tools.md#what-you-need): PyQt5 for the window, OpenCV for the pictures and `rclpy` for ROS 2. The table gives the names that tie each tool to the rest of the robot. Files without a full path lie beside the program.

| | Color tool | Picture collector |
|---|---|---|
| Folder under `/home/ubuntu/software` | `lab_tool` | `collect_picture` |
| Node | `lab` | `collect_picture_node` |
| Listens to, queue length 1 | `/depth_cam/rgb/image_raw` | `/depth_cam/rgb/image_raw` |
| Reads and writes | `lab_config.yaml` | `config.ini` |
| Also writes | nothing | `JPEGImages/image_<n>.jpg` and two empty folders, in the folder you choose |
| Without the camera program | starts it | does not start it |

So if the camera program is not running, start it yourself before you open the picture collector.

How this is known: Hiwonder's code (`main.py` of each folder).

## Two libraries that clash

Before either window can open, one conflict must be out of the way. OpenCV's Python package brings its own copy of Qt, the window library on which PyQt5 is built. With both in one process the window fails to open (inferred from the program's cure).

The originals work around this in a way that can disturb other programs that show a picture with OpenCV, while a tool starts or as long as it is open. The color tool ends this at the end of its start. The picture collector ends it only when you use its
button or key Quit. If you close its window with Yes, or if it is killed, other programs that show a picture with OpenCV may fail (inferred). To repair that, open the color tool once.

Do not copy this. Instead, remove the variable that OpenCV sets, before the window is made (not tried on the robot):

```python
import cv2, os
os.environ.pop("QT_QPA_PLATFORM_PLUGIN_PATH", None)   # set by cv2, points at its own Qt
from PyQt5.QtWidgets import QApplication
```

How this is known: Hiwonder's code (`lab_tool/main.py`, `collect_picture/main.py`); that OpenCV's own start file sets the variable was seen in release 4.11 of the package.

## Color tool

With the window open, the color tool lets you set the [color limits](file-formats.md#color-limits): for each color the lowest and highest L, A and B that count as it. L is lightness, A runs from green to red, B from blue to yellow. The file holds two lists of colors, `Mono` for a single camera and `Stereo` for the depth camera. Most
programs of this robot read `Stereo`.

### The window

The large picture area of 1280 x 480 shows two pictures side by side: at the left what lies within the limits, in white, at the right the camera picture. Below are the sliders, one line each for L, A and B. The lowest value stands at the left and the highest at the right, all 0 to 255, each with `-`, `+` and its number. To the right
stand a picture that explains the three values, the list of colors with Add, Delete and Save, the camera button, Quit and the two languages.

### What it does at its start

At its start the tool chooses a list, reads the file, and makes sure that a camera program runs:

1. Deal with the clash of the two libraries; see [above](#two-libraries-that-clash) for a good way.
2. Choose the list: `Stereo` if the variable `DEPTH_CAMERA_TYPE` is the word `depth_cam`, else `Mono`. If the variable is missing, the program ends.
3. If `lab_config.yaml` is missing beside the program, write one with [built-in limits](camera-calibrations.md#color-limits), the same in both lists. If it cannot be read, a notice is made, but the next step fails on the same file and the program ends.
4. Fill the list of colors with the names under `Stereo`, whatever list is chosen, and select the first. In a file that was read this is `black`, by the alphabet. After the file was just made the order is red, green, blue, black, white.
5. In a thread, start the node `lab` with a subscription to `/depth_cam/rgb/image_raw`, queue length 1.
6. Run `ros2 topic list` with a limit of 2 s. If `/depth_cam/rgb/camera_info` is not in the answer, or if no answer came in time, start `ros2 launch peripherals depth_camera.launch.py`.
7. Wait 1 s, and begin to show pictures.

Two of these steps need a change in yours. In step 2 the word on this robot is `aurora`, not `depth_cam`, so the tool always opens with `Mono`, the list that most programs do not read. Test for `aurora` in yours. And in step 6 a slow answer starts a second camera program beside the running one. Give it 10 s in yours. Step 6 hides one more trap: what the started camera program prints goes into a pipe that nobody reads. When the pipe is full, 64 KiB on Linux, the camera program can stop in the middle of a line, and with it the picture (inferred). Send its output to a file or to `/dev/null` in yours.

### What it does with each picture

Every 30 ms the tool waits for a picture and scales it to 640 x 480 with OpenCV's usual linear scaling. From that it works out the left picture, in this order:

1. Take out noise: a Gaussian blur of the RGB picture, 3 x 3, sigma 3.
2. Convert to 8-bit L\*a\*b\*, the L, A and B of the limits (`COLOR_RGB2LAB`).
3. Compare: white where each of the three values lies between its limits, limits included; else black.
4. Shrink the white areas, then grow them (erosion, then dilation), each once with a full 3 x 3 square. White spots smaller than the square disappear.

At the edge of the picture OpenCV's usual rules hold. The blur mirrors the picture there without repeating the outermost pixel (`BORDER_REFLECT_101`), and for shrinking and growing the pixels outside do not count. So a white area that touches the edge is not eaten from that side.

The program waits for the next picture without a limit, so without a camera the window freezes. Use a limit of a few milliseconds in yours.

### What happens when you choose a color

This is the step with the trap. It runs when you choose a color in the list, and again when you press the camera button.

1. Read the file again. Every change that was not saved is lost.
2. If the list in use, `Stereo` or `Mono`, has the color, set the sliders to its limits.
3. If not, put the color into that list with 0, 0, 0 to 255, 255, 255, set the sliders to match, and write the file at once.

Step 3 is reached easily, because the names on the screen come from `Stereo` even while `Mono` is in use. On the robot's file it happens with `yellow`, which `Mono` lacks: when you choose it under `Mono`, and also when you press the camera button while it is chosen under `Stereo`. Ask first in yours.

### The other controls

Of the controls, only the list of colors, the camera button, Delete and Save can write the file. What the others change stays in memory.

- **A slider, `-` or `+`** changes the limit in memory. The two buttons behave as in the [servo tool](desktop-tools-servo-tool.md#fields-sliders-and-the-two-small-buttons). A lowest value above the highest is allowed and matches nothing.
- **Add** asks for a name and adds it to the list on the screen. It does not choose the new color, and the color gets into the file only when you do. Only if the list was empty is the new color chosen, and so written, at once. An empty name is refused; a name that is there already is not. The question closes in every case.
- **Delete** asks, then removes the chosen color from the list in use only, and writes the file with every other change in memory. Afterwards the screen shows the names of that list alone, with the first one chosen. The chosen color is always in the list, because choosing puts it there. But when the last color of a list is gone, the next Delete, or a move of a slider, ends the program.
- **Save** writes both lists as they are in memory, always with `size` 640 and 480, and shows a tip for 1 s.
- **The camera button** shows the list in use, `Mono` or `Stereo`, and changes to the other one. The names on the screen, the chosen color and the camera topic stay the same. Then the three steps above run for the chosen color. At the start the button always reads `Mono`, whatever list step 2 of the start chose. If yours begins with `Stereo`, set the text of the button too, or the first press changes nothing.
- **Quit,** and closing the window with Yes, end the camera program if the tool started it, by killing all its processes.

The messages of this tool, and the question of Delete, are always Chinese, whatever language is chosen. They say: saved, error while saving, error while reading, a name must not be empty, delete?

How this is known: Hiwonder's code (`lab_tool/main.py`, `ui.py`, `message_main.py`); how it is used: [the camera course](../overview/references.md#maker-manual-chapter-6) section 6.1.

## Picture collector

While the color tool keeps only limits, the picture collector keeps the pictures themselves, one for each press of Save. They are the material for training a detector.

### Its window

The window shows the camera picture with two numbers in it: `save number:`, the pictures saved now, and `existing:`, those plus the ones already found in the folder. The numbers are drawn only into the picture on the screen, not into the saved one. Below are the fields Width, Height and Save path with a button Select, and the
buttons Save, Delete, Quit and one that reads `Stereo` and does nothing. The keys space, `d` and `q` press Save, Delete and Quit.

### What the collector does at its start

The collector brings back the settings of the last Save and looks which pictures are there already, so that it does not use their names again:

1. Deal with the clash of the two libraries, as the color tool does.
2. Read [`config.ini`](file-formats.md#settings-of-the-picture-collector) beside the program into the three fields.
3. Look into `<path>/JPEGImages`, if it exists, and note every name that begins with `image_`, has no further `_` and ends with `jpg`.
4. Start the node `collect_picture_node` on `/depth_cam/rgb/image_raw`, queue length 1. The camera program is not started.

From then on, every 30 ms, it waits for a picture and scales it to 640 x 480, linear as in the color tool.

### Saving a picture

A press of Save checks the three fields, stores them for the next time, and writes one file:

1. Check that width and height are whole numbers without a sign, else say `wrong resolution`. If they are, store both in `config.ini`. The number 0 passes and ends the program in step 4; refuse it in yours.
2. An empty path gives `choose path first`, a missing camera picture `no picture`.
3. Make the folder and in it `JPEGImages`, `Annotations` and `ImageSets`, where they are missing. The last two stay empty; the marking program and training programs of the old VOC form, a [folder layout for training pictures](file-formats.md#training-pictures), expect them. Store the path in `config.ini`.
4. Scale the 640 x 480 picture to the wanted size by the nearest pixel.
5. Name it `image_<n>.jpg` with the smallest n from 1 that is not among the noted names, note the name, and write it as JPEG with OpenCV's usual quality of 95. Whether the file was written is not checked, so without the right to write there the count goes up and no picture is saved. If a folder cannot be made in step 3, the program ends.

Because step 4 begins with the scaled picture, a camera picture of 640 x 400 is always stretched in height by 1.2 first, whatever size is set. With Height 480 it stays so. With Height 400 the second scaling brings the shape back, and only fine edges change. A detector sees the camera's own shape, so set 640 and 400 in the original, and in yours keep that shape.

You need not give up the fields for this. Leave out only the first scaling: use 640 x 480 for the screen alone, and scale the camera's own picture once, by the nearest pixel, to Width x Height. When `config.ini` is missing, begin with the camera's size, here 640 and 400. Then the picture is saved as it came, and the fields, their check and the two keys keep their meaning. If the shape in the fields is not that of the camera, for example the 640 x 480 of an original's `config.ini`, say so before the first Save and offer the camera's size.

### Deleting and choosing a folder

**Delete** removes the picture saved last, then the one before, but only those of this session; then it says `no picture`. For each picture it says `delete` and the name, whether the file is gone or not. With a blank in the path the file stays, because the path is handed to a shell without quotation marks.

**Select** asks for a folder and notes its pictures anew, if it holds a folder `JPEGImages`. The pictures saved before can then no longer be deleted here. If you leave the question with Cancel, the path field becomes empty.

The noted names can belong to the wrong folder in two cases. A chosen folder without `JPEGImages` is not noted as empty: names and count of the old folder stay, so its first picture may be `image_5.jpg`. After Cancel it is the same. Delete then still says that it deleted the pictures saved before, but it looks for them in the new place, so they stay on the disk. And a path that you **type** is not looked into, so the numbers go on from the old folder, and a picture in the new one can be replaced. Look into the
folder at every Save in yours.

How this is known: Hiwonder's code (`collect_picture/main.py`, `ui.py`); how it is used: [the machine learning course](../overview/references.md#maker-manual-chapter-7) page 22.

## Marking program

The saved pictures still need marks that say where each thing is. The sixth desktop tool, in the folder `roLabelImg`, does this: with it a person draws turned boxes on the pictures. It is the public program [roLabelImg](../overview/references.md#cgvict-rolabelimg-source) with two small repairs by the maker, so take the public one instead of
writing it. Which version and which repairs is on [third-party software](third-party-software-tools.md#rolabelimg), and the file that it writes is on [file formats](file-formats.md#marked-pictures).

Its list of ready names is `data/predefined_classes.txt`, one name for each line. The robot's copy still has seven names of the public program, none of them a class of the maker's detectors. So put in the names of your own things.

How this is known: both copies compared on 2026-12-29.

## Constants of both tools

These are the numbers of the steps above in one place, for writing the code. The last column says where yours should differ.

| What | Value | Tool | In yours |
|---|---|---|---|
| time between two pictures | 30 ms | both | the same |
| size of the picture worked on | 640 x 480 pixels, linear scaling | both | the same in the color tool |
| pictures kept by the node | the newest 2 | both | the same |
| limit for `ros2 topic list` | 2 s | color tool | 10 s |
| wait before the first picture is shown | 1 s | color tool | the same |
| blur | 3 x 3, sigma 3 | color tool | the same |
| erosion and dilation | once each, full 3 x 3 square | color tool | the same |
| limits of a color that a list lacks | 0, 0, 0 to 255, 255, 255 | color tool | the same, but ask before writing |
| how long the tip after Save stays | 1 s | color tool | free |
| scaling of the saved picture | nearest pixel, from the 640 x 480 picture | picture collector | nearest pixel, from the camera's own picture; none if the fields hold the camera's size |
| JPEG quality | 95 | picture collector | the same |

How this is known: Hiwonder's code (`main.py` and `message_main.py` of the tools); the JPEG quality is OpenCV's usual one.

## Check your copy

The expected results are those of the originals. Where a good copy does better, the test says so. None of the tests needs a robot. Send the pictures on a topic of your own.

### Tests of the color tool

The first test checks the steps from blur to dilation. Set `red` under `Stereo` to 35, 160, 110 for the lowest and 255, 255, 255 for the highest L, A, B, and show the tool a gray picture (RGB 128, 128, 128) of 640 x 480 with a red square (RGB 200, 30, 30) inside. Then count the white pixels:

| Side of the square, pixels | White pixels in the left picture |
|---|---|
| 1 or 2 | 0 |
| 3 | 9 |
| 10 | 100 |
| 2, in a corner of the picture | 4 |

If the last row gives 0, your copy counts the pixels outside the picture as black. The second test shows the trap. With the robot's file, choose `yellow` under Stereo and press the camera button: the original writes `yellow` with 0 to 255 into the list `Mono` at once. A good copy asks first. Delete then takes the color out again, and the file has its old bytes.

### Tests of the picture collector

The first test checks names and numbers. Make a folder with `JPEGImages/image_1.jpg`, `image_3.jpg` and `my_image_2.jpg`, then do this in order:

| Do | Expected |
|---|---|
| Choose the folder with Select | `existing: 2` |
| Save twice | `image_2.jpg` and `image_4.jpg` |
| Delete twice | both are gone |
| Delete a third time | `no picture` |
| Save once more, then Select a folder without `JPEGImages`, then Delete | original: says `delete image_2.jpg`, and the file is still in the first folder. Good copy: `no picture`, or the file is gone |

The second test checks the scaling. Set Width 640 and Height 480 and send a 640 x 400 picture, black with a white square in rows and columns 100 to 199. In the original's saved picture the square stands in rows 120 to 239 and columns 100 to 199. Before the JPEG step rows 120 and 239 have about 234 and rows 119 and 240 about 21; sharp edges there mean that the first scaling is not linear. A good copy warns about the shape. Then set Height 400: both leave the square in rows 100 to 199, but before the JPEG step the original has 234 in row 100 and 21 in row 200, and a good copy 255 and 0.

How this is known: worked out from the maker's code; pixel counts and square computed on 2026-12-29 with OpenCV 4.11; the tools were not run.

## What a rebuild should not copy

The faults of the originals are told at their places above. This table gathers them as a list to work through; the first two matter most, because they concern the file that the robot's programs read.

| The original | In yours |
|---|---|
| opens with the list `Mono` on a robot whose programs read `Stereo` | test for `aurora` |
| writes the color file because a color was chosen or a list was looked at | ask first |
| can disturb other programs that show pictures with OpenCV | remove OpenCV's variable |
| starts a second camera program if no answer comes within 2 s | wait 10 s |
| freezes the color tool's window without a camera | wait a few milliseconds for a picture |
| ends when Delete is pressed on an empty list of colors, or when the size of a picture is 0 | check first, and refuse |
| starts the camera program and never reads what it prints | send its output to a file or to `/dev/null` |
| says that a picture was deleted, or counts one as saved, without looking | look whether the file is gone, or there |
| takes the noted names of the old folder for a new one | look into the folder at every Save |
| stretches a saved picture of 640 x 400 in height with the stored size of 640 x 480 | [scale the camera's own picture](#saving-a-picture), and begin with its size |

## What it must copy to stay compatible

- The files with their names, places and [formats](file-formats.md), because the robot's programs, the marking program and training programs read them.
- The order of blur, conversion, comparison, erosion and dilation, because limits are tuned by what it shows. The robot's programs differ from it in [size and order](file-formats.md#color-limits), so check new limits in the program that uses them.

**Next:** [the launch tree](launch-tree.md), with which the robot's own programs begin, or [camera calibrations](camera-calibrations.md#color-limits) for tuning a color step by step.

## Open questions

What is open concerns only how the originals behave on the robot, and whether the proposed cure for the library clash works there. You can write your own tools without the answers.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Two libraries that clash:** in the container, print `os.environ` before and after `import cv2` and note which variables with `QT` are new; then open a PyQt5 window with and without the proposed cure.
- TODO(robot-on): **Color tool:** measure how long `ros2 topic list` takes in the container; above 2 s the tool starts a second camera program.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's manual, chapter 6](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/6_ROS+OpenCV_Course.html) ([details](../overview/references.md#maker-manual-chapter-6)): section 6.1
- [Hiwonder's manual, chapter 7](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/7_ROS+Machine_Learning_Course.html) ([details](../overview/references.md#maker-manual-chapter-7)): page 22
- [roLabelImg](https://github.com/cgvict/roLabelImg) ([details](../overview/references.md#cgvict-rolabelimg-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
