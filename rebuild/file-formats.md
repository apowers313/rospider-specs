<!--
title: File formats
description: "The form of every file that the robot's programs read or write -- which program writes it, keys, types, units, an example of each, what a reader insists on, and how to prove a copy."
part: rebuild
status: draft
order: 41
group: Settings, files and tools
-->
# File formats

The robot's files carry a result from one program to another that starts later. A window program stores the limits of a color, an example stores the distance to the ground, the map maker stores a map, and other programs pick them up. A program that you write again works with the original ones only if it uses the same names, keys, types and units. Most of the files are short texts; the rest are small databases, pictures, sounds and models. Remember one consequence: hardly any reader checks what it reads. A wrong key or type can end the program that reads it, often long after the file was written, and a wrong unit is not noticed at all.

This page rests on the files of the examined robot and on the programs that read and write them, all read, few of them run. The examples are made up unless the text says otherwise. One thing stays open for a rebuild: how the maker's scripts turn marked pictures into training data. The exchange with the maker's phone app is outside what this spec describes.

Read first: [settings and calibration](settings-and-calibration.md), which has a list of every settings file with its folder and its reader. The numbers of the examined robot are there and on [camera calibrations](camera-calibrations.md) (colors, distances, places in the picture, lenses).

<!-- BEGIN GENERATED hazards id=edge-examples-old-floor-distance form=short -->
- HAZARD: The examples `prevent_falling` and `cross_bridge` walk as soon as they start, and may use an old floor distance. ([full text](../api/walking.md#examples-of-the-maker-that-walk-by-themselves))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

## How a file passes between programs

The drawing shows four of the files on their way. One program writes, and another reads when it starts.

```mermaid
flowchart LR
  T["settings program, or you"] --> F1[(".typerc<br/>switches")] --> S["every new shell"]
  L["color tool"] --> F2[("lab_config.yaml<br/>color limits")] --> P["programs that look<br/>for a color"]
  E["sorting example,<br/>started with debug:=true"] --> F3[("object_classification_<br/>plane_distance.yaml<br/>distance to the ground")] --> Q["sorting example,<br/>next start"]
  M["Nav2's map saver"] --> F4[("map_01.pgm, map_01.yaml<br/>map")] --> N["navigation"]
```

Follow the third one, the distance to the ground. The example `object_classification`, which sorts blocks by their shape, needs it to tell a block from the ground. You start the example once with `debug:=true`, its measuring mode, and it measures 227 mm. It builds a small tree in memory: the entry `/**`, in it `ros__parameters`, in it `plane_distance` with the number. It writes this tree over the old file as YAML, a text form in which indented lines of `key: value` stand for a tree.

At the next start the number comes back. The launch file, a script that starts programs with their settings, gives the path of the file to ROS 2. ROS 2 reads the file before the program's first line and hands the number over as a parameter, a named setting. Three other examples fail at this point, because they [save into a file that no launch file reads](../api/maker-applications.md#three-depth-camera-examples-do-not-use-the-calibration-they-save). So let your program write the file that its own launch file names.

This has three consequences:

- **The writer and the reader never need to run together.** So you can replace one of them and keep the other.
- **The way a number is written decides its type.** `227` arrives as a whole number and `0.32` as a fraction, a number with a decimal point.
- **A file can be read half finished,** if another program starts while it is being written. So write yours beside the old one and then rename it.

How this is known: Hiwonder's code; the number is that of the examined robot. How to measure, and which examples walk when they have measured, is on [camera calibrations](camera-calibrations.md#measure-them-without-walking).

## What you need

To write and check these files you need no robot, only a computer with the programs below. All files are made by you or by a program; none has to be bought.

| Software | Version on the robot | For |
|---|---|---|
| Python with PyYAML | [5.4.1](maker-libraries.md) | all YAML files and the function below |
| Qt through PyQt5 | [5.15.6](desktop-tools.md#what-you-need) | the settings of the picture collector; Python's `configparser` can take its place |
| Nav2's `nav2_map_server` | 1.1.14 | writes and reads maps |
| [roLabelImg](desktop-tools-camera-programs.md#marking-program) | the public program with two small repairs | writes the marked pictures |
| OpenCV with NumPy | [4.12.0](example-programs-depth-and-detection.md) | the color test at the end, which was worked out with 4.11 |

## All files at a glance

Start here with a file name in hand, and follow the link in the last column to the form of that file. The files fall into two groups. Those of the first group are written by programs, so a copy of the program must write the same form. The settings program, the color tool, the motion editor, the picture collector and the marking program are programs with a window; [desktop tools](desktop-tools.md) and [its second page](desktop-tools-camera-programs.md) describe them.

| File | Form | Written by | Read by | Told on |
|---|---|---|---|---|
| `.typerc` | shell text | settings program, you | shells, settings program | [switches file](#switches-file) |
| `lab_config.yaml` | YAML | color tool | programs that look for a color | [color limits](#color-limits) |
| `*_plane_distance.yaml`, `*_roi.yaml` | YAML for ROS 2 | examples started with `debug` | launch files, but [not always their own](#parameter-files) | [parameter files](#parameter-files) |
| `imu_calib.yaml` | YAML | `do_calib` | `/imu_calib` | [small devices](small-devices-integration.md#file-and-formula) |
| `camera_info.yaml` | YAML | ROS's camera calibration | the USB camera's driver | [lenses](camera-calibrations.md#lenses) |
| `*.d6a` | SQLite database | motion editor | players of motions | [stored motion files](stored-motion-files.md#file-format) |
| `map_*.pgm`, `map_*.yaml` | picture and YAML | Nav2's map saver | navigation | [maps](#maps) |
| `config.ini` | INI | picture collector | picture collector | [its settings](#settings-of-the-picture-collector) |
| `image_<n>.jpg` and its folder | JPEG | picture collector | marking program | [training pictures](#training-pictures) |
| `<picture>.xml` | XML | marking program | scripts for training | [marked pictures](#marked-pictures) |
| `best_*`, `yolo*` folders | OpenVINO | Ultralytics' export | the detector | [detection models](software-without-source.md#detection-models) |
| `*.rviz` | YAML | `rviz2` | `rviz2` | [views](settings-and-calibration.md#views-of-rviz2) |

The files of the second group are written by a person. A program only reads them, so you may lay them out as you like, as long as the reader finds its keys.

| File | Form | Read by | Told on |
|---|---|---|---|
| `init_pose.yaml`, `servo_controller.yaml`, `ekf.yaml`, `roi.yaml` and the other settings of ROS programs | YAML for ROS 2 | launch files | [parameter files](#parameter-files) |
| `call.bnf` | grammar | offline speech recognition | [spoken commands](#grammar-of-the-spoken-commands) |
| `*.wav` | recorded sound | voice programs | [large-model programs](large-model-programs.md) |
| `*.xacro`, `*.stl` | robot model | the robot description | [robot description](robot-description.md) |
| `*.desktop`, `*.sh` | text | the desktop, shells | [helper scripts](helper-scripts.md#desktop-icons) |
| `wifi_conf.py` | Python assignments | the Wi-Fi program | [network](../software/network.md) |

`wifi_conf.py` has one line `NAME = value` for each setting. It is a Python file that the Wi-Fi program imports, so the values are written as Python writes them: text in quotation marks, whole numbers without, `True` and `False` with a capital letter, a remark after `#`. Two lines of an example: `WIFI_MODE = 1` and `WIFI_AP_SSID = "WN-KITCHEN"`. A wrong form raises an error when the file is imported, so try yours once with `python3 wifi_conf.py`; it must print nothing. [Network](../software/network.md#network-settings) lists the names and values, and points to the section of the maker's manual that shows the lines for joining your own network. The exchange with the maker's phone app is outside what this spec describes.

### Three files that no robot program needs

You can leave out `mapping_rules.yaml` and `custom_csrt.xml`; both are among the [files that nothing uses](settings-and-calibration.md#every-settings-file). The third is `xf_mic_asr_offline/tmp/config.txt`. It describes `system.tar`, a new system for the six-microphone array, and is of no use without that file. It is a short JSON text with three keys: `{"name":"system.tar","md5":"<32 signs, 0 to 9 and a to f>","size":1000000}`. `name` and `md5` are texts. `size` is a whole number without quotation marks, in bytes (inferred). The original's 92 bytes come from its layout: each bracket and each key has a line of its own, a tab stands before each key, no blank follows a colon, two tabs follow the size of seven digits, and every line has its end, the last one too. The maker's [public code](../overview/references.md#maker-code) holds the same text with plain line feeds; end its lines with carriage return and line feed, and you have the original byte for byte.

How this is known: a list of all data files in the workspace and in the tools' folders, and a search of the programs for each name.

## Rules for all text files

Some rules hold for every text file above, so they stand here once. YAML needs the most care, because two different readers can take the same file.

### Characters and owner

All text files are UTF-8, and each line ends with one line feed. The only exceptions are `call.bnf` and `config.txt`, whose lines end with carriage return and line feed. In the container, and in the folder `/home/ubuntu/software` that it shares with the computer, the account `ubuntu` owns the files, and the maker's programs there run as this account. They write over the old file, so owner and mode stay as they were. The files need no right to be executed, but starters and icons do.

### YAML has two readers

The maker's Python programs read YAML with PyYAML's `FullLoader`. A file that a launch file names is read by ROS 2's own reader. A file must please both, because a program often loads and stores what ROS 2 reads later.

- **Words and numbers.** Both follow YAML 1.1. So `yes`, `no`, `on` and `off` without quotation marks are truth values, and `01` is a number. Put such a text in quotation marks.
- **Exponents.** `1e-9`, which stands in `ekf.yaml`, is a number for ROS 2 but text for PyYAML. Write `1.0e-9`, which both read as a number.
- **Lists.** A list for ROS 2 holds one type only. Its reader refuses `[1.3, 0]` ("Sequence should be of same type"), so write `[1.3, 0.0]`.
- **Layout.** A file that a program of the maker wrote comes from `yaml.dump` with its standard settings. Its keys stand in alphabetical order, each level is two blanks deep, and a list has one line `- value` for each entry, at the same depth as its key. Files that people wrote have remarks, and lists in brackets. A reader must accept both.

### Write a file without leaving half of one

The maker's programs empty the old file and then fill it, so a power cut in between leaves half a file. The function below writes the same bytes, but beside the old file, and changes the name only when the new one is complete. Any remark in the old file is lost, as with the original.

```python
import os, shutil, yaml

def save(path, data):
    path = os.path.realpath(path)
    new = path + ".new"
    with open(new, "w", encoding="utf-8") as f:
        yaml.dump(data, f)
        f.flush()
        os.fsync(f.fileno())
    if os.path.exists(path):
        shutil.copymode(path, new)
    os.replace(new, path)
```

The first line of the function matters in this workspace. In the folder `install` a settings file is only a [link to the source](settings-and-calibration.md#the-form-of-a-settings-file). A plain replacement would put a file in the place of the link, and the two copies would drift apart. The mode is taken over from the old file, but the owner becomes the account that runs the program. So run it as `ubuntu`, because the maker's programs can no longer change a file that belongs to root.

### Prove a copy

To prove that a file equals the original, compare its SHA-256 sum with that of the original. The sums of the workspace files are in [workspace-file-hashes.txt](../evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt). `yaml.dump` always writes the same text for the same values, so for a file from a program a sum that fits proves every key and number.

How this is known: the files, byte by byte; the maker's library (`sdk/common.py`); the rule for lists from the source of [rcl](../overview/references.md#ros2-rcl-source) (`rcl_yaml_param_parser/src/parse.c`). The function was run on 2026-12-29 on a PC, also through a link.

## Switches file

Now the forms one by one, beginning with the file that every new shell reads, `/home/ubuntu/ros2_ws/.typerc`. It holds the switches: environment variables that tell the programs, for example, which camera and which lidar the robot has. It is read in two ways: a shell runs it, and the settings program searches its text. So it must be a right shell file **and** have one plain line for each switch.

The lines, their order and what the file prints are on [ROS 2 set-up](ros-setup.md#homeubunturos2_wstyperc). This is the reading that a program must do, and a safe way to change one line:

```python
import re

def get(text, name):
    return re.search(rf"^export {name}=([^\n]*)$", text, re.M).group(1)

def put(text, name, value):
    return re.sub(rf"^export {name}=[^\n]*$", lambda m: f"export {name}={value}", text, count=1, flags=re.M)
```

Both rest on one rule: the value is all that follows the `=`. Write no quotation mark, blank or remark after it, because the original readers would take them as part of the value. Two kinds of line break this rule:

- **`HOST` and `MASTER`:** in the original a blank and the remark `#robot_1` follow their value. Only shells read these two, and a shell drops the remark. A program of yours that reads them from the text must cut the value at the first blank; `get()` above does not.
- **`VERSION`:** it stands in double quotation marks, because `|` means something to a shell. Between its four strokes stand three parts: version, name of the edition, and date as year-month-day.

Do not leave an old line of the same name above a switch. For the original settings program the first line that contains `export NAME` counts, even if it is switched off with a `#`.

How this is known: Hiwonder's code (`tool/main.py`) and the file.

## Color limits

The switches say which camera the robot has; `/home/ubuntu/software/lab_tool/lab_config.yaml` says what the programs should look for in its pictures. For each color it gives the lowest and highest L (lightness), A (green to red) and B (blue to yellow) that count as that color. A small file with one color in both lists:

```yaml
lab:
  Mono:
    red: {max: [255, 255, 255], min: [0, 150, 130]}
  Stereo:
    red: {max: [255, 255, 255], min: [40, 155, 120]}
size: {height: [480], width: [640]}
```

The table says what each key holds. The original writes each list with one number on each line, and all names in the order of the alphabet, so `Mono` stands before `Stereo` and `max` before `min`. The limits on the examined robot, rounded, and the formula of the conversion are on [camera calibrations](camera-calibrations.md#color-limits).

| Key | Type | Meaning |
|---|---|---|
| `lab` | mapping | must be there |
| `Mono`, `Stereo` | mapping | limits for a single camera and for the depth camera. The names of the colors are the keys; any text is allowed. The two lists need not hold the same colors |
| `min`, `max` | list of three whole numbers, 0 to 255 | L, A, B in this order, in OpenCV's 8-bit scale; both ends belong to the color |
| `size` | mapping of two lists with one number each | width and height of the color tool's picture; no program reads it |

### The steps around a limit

A limit fits only if your program treats the picture as the original does. All programs scale the picture, blur it against noise, convert it from red, green and blue to L, A and B, and compare. Then they shrink the found area and grow it again (erosion and dilation), each once with a full 3 x 3 square, so that single spots disappear.

The programs differ in the size of the picture, in the blur, and in whether they convert before or after it. The order matters a little: a small patch comes out somewhat smaller when the conversion stands before the blur. The table gives size, order and blur; sigma says how wide the blur reaches.

| Program | Picture for the search | Order | Blur |
|---|---|---|---|
| color tool | 640 x 480 | blur, then convert | 3 x 3, sigma 3 |
| `line_following` | strips of the full picture | convert, then blur | 3 x 3, sigma 3 |
| `object_tracking` | 320 x 200 | convert, then blur | 5 x 5, sigma 5 |
| `intelligent_kick` | half width and height | convert, then blur | 5 x 5, sigma 5 |
| `color_detect` | full picture | convert, then blur | 3 x 3, sigma 3 |
| `track_and_grab` | half width and height | blur, then convert | 3 x 3, sigma 3 |
| `automatic_pick`, `intelligent_pick` of `example` | 320 x 200, nearest pixel | blur, then convert | 3 x 3, sigma 3 |
| `automatic_transport` | 320 x 240, nearest pixel | blur, then convert | 3 x 3, sigma 3 |

`llm_control` also holds such a search, but none of its functions reaches it, so it is not in the table. `object_classification` and the `automatic_pick` of `large_models_examples` read the file at their start but use none of its limits; the second takes its color from the picture. They matter only because they too fail to start without the file. A demonstration that stands alone, `color_detect_demo.py`, has [its own steps](example-programs-camera-pictures.md#the-stand-alone-color-demonstration). Every program in the table uses the list `Stereo`, with two exceptions. `color_detect` uses `Stereo` only with the camera type `aurora`, else `Mono`. The color tool works on the list that its button shows. So on this robot a change under `Mono` changes nothing for the programs that look for a color.

### When a color or the file is missing

A color that the file lacks raises an error in most programs that ask for it. Two are more careful. `intelligent_kick` asks first whether the name is there, and goes on with its old color if not. `automatic_transport` asks for the colors `basket` and `desk`, and has built-in limits of its own for the case that they are missing. When the whole file is missing, only the color tool makes a new one. It has the same five colors in both lists, no `yellow`, and the key `size` like every file that the tool writes. The [new limits](camera-calibrations.md#when-the-file-or-a-color-is-missing) are not those of the examined robot.

How this is known: the file and Hiwonder's code of each program named; that no program reads `size`: a search of the workspace.

## Parameter files

Color limits are read by the programs themselves. Most other settings reach a program through ROS 2, and their files have the form described on [settings and calibration](settings-and-calibration.md#the-form-of-a-settings-file). At the top stands the name of the node, which is a program as ROS 2 knows it, or `/**` for any node. Below it stands `ros__parameters`, and below that the settings.

The robot itself writes four kinds of them: a distance in meters, a distance in millimeters, two places for the grip, and a region of the picture. Look up the key, the type and above all the unit:

| File | Key under `ros__parameters` | Type | Unit |
|---|---|---|---|
| `plane_distance.yaml`, `bridge_plane_distance.yaml` | `plane_distance` | fraction | meters |
| `object_classification_plane_distance.yaml`, `object_volume_measurement_plane_distance.yaml` | `plane_distance` | whole number | **millimeters** |
| `automatic_pick_roi.yaml` (one in each of the packages `example` and `large_models_examples`), `automatic_transport_roi.yaml` | `pick_stop_pixel_coordinate`, `place_stop_pixel_coordinate` | list of two whole numbers | pixels: x, y |
| `garbage_classification_roi.yaml` (also `color_sorting_roi.yaml`, `line_follow_clean_roi.yaml`, which nothing reads) | `roi`, with `x_max`, `x_min`, `y_max`, `y_min` | whole numbers | pixels |

The first two rows hold the trap of this page: the same key means meters in two files and millimeters in two others, and no program checks the size of the number. So never copy a file with one unit to the name of a file with the other.

The second trap is the folder. `prevent_falling` and `cross_bridge` save into `example/example/config`, but their launch files read from `example/config`. No launch file reads `object_volume_measurement_plane_distance.yaml`: the volume example gets the file of the sorting example. So after measuring with one of these three, move the number by hand, as the [known problem](../api/maker-applications.md#three-depth-camera-examples-do-not-use-the-calibration-they-save) tells.

A grip file as a program writes it:

```yaml
/**:
  ros__parameters:
    pick_stop_pixel_coordinate:
    - 300
    - 310
    place_stop_pixel_coordinate:
    - 340
    - 220
```

A program that stores one of the two places reads the file, changes that key and writes all back, so the other place stays. The programs that store a distance or a region write a new tree with only their key, so anything you added to such a file is lost.

### Settings files that people wrote

The keys of the files that people wrote are found through [the list of every settings file](settings-and-calibration.md#every-settings-file). Three points of their form matter here:

- **The top name** is `/**` in every settings file of the workspace but the three for navigation, so also in `lidar_filters_config.yaml` and `usb_cam_param.yaml`.
- **`init_pose.yaml`** has the text `"01"`, the name of a stored motion, in quotation marks. Without them a reader makes a number of it, and the program gets no name.
- **`roi.yaml`** has one level more than the regions above, with three entries. `roi_line` holds `roi_up`, `roi_center` and `roi_down`, each `[row from, row to, column from, column to]`, and `scale`, a list of three fractions that no program reads. `roi_circle` and `roi_rect` each hold the four keys of a region.

### Files you may take from the maker

You need not write all of these files. Some lie unchanged in the maker's [public code](../overview/references.md#maker-code), under the MIT license. For places in the picture and the camera these are `automatic_transport_roi.yaml`, `color_sorting_roi.yaml`, `line_follow_clean_roi.yaml`, `roi.yaml` and `usb_cam_param.yaml`. For motion they are `ekf.yaml`, `init_pose.yaml`, `calibrate_params.yaml` and `servo_controller.yaml`. The maps `map_011`, `map_03` and `map_09` are the same too, and so are the unused `mapping_rules.yaml` and `custom_csrt.xml`. All other settings files there hold other numbers than the examined robot's.

How this is known: the files; the programs that write them; both copies compared on 2026-12-29.

## Maps

Settings are a few numbers; a map is a whole picture of the floor. It consists of a gray picture `<name>.pgm` and a text `<name>.yaml` beside it. The meaning of the keys, the frame and the sizes of the robot's four maps are on [maps and views](mapping-and-navigation-maps-and-views.md#maps). Here follow the two files byte by byte, and what a reader makes of them.

**The picture** is a binary PGM, a plain format with a short text at the beginning. That text is `P5`, line feed, width, blank, height, line feed, `255`, line feed. Then comes one byte for each cell, from the upper left, row by row. So the size of the file is width x height plus 15 bytes when both have three digits.

**The text file** has the seven lines below in this order. Three details count if yours is to equal an original byte for byte. The map saver writes every number with at most three significant digits and no closing zeros, as C's `%.3g` does: an origin of -12.345 becomes -12.3, and -0.73449 becomes -0.734. So beyond 10 m the place of the map can be off by up to 5 cm; a map maker of your own may write more digits, and every reader takes them. The third value of `origin`, the turn, is a plain `0`, and there is **no** line feed after the last line.

```yaml
image: map_01.pgm
mode: trinary
resolution: 0.05
origin: [-2.5, -4.35, 0]
negate: 0
occupied_thresh: 0.65
free_thresh: 0.25
```

### How the gray values are read back

A reader turns each gray value p into an occupied share, `(255 - p) / 255`. Above `occupied_thresh` (0.65) the cell is an obstacle, and below `free_thresh` (0.25) it is free. Between them it is not known. A stored map holds only three gray values:

| Gray value | Written for | Share | Read back as |
|---|---|---|---|
| 0 | obstacle | 1.000 | obstacle |
| 254 | free floor | 0.004 | free |
| 205 | not known | 0.196 | **free** |

The last row is a trap: its share lies just below the limit, so a stored map comes back without any unknown cells. This follows from the source (inferred; not tried on the robot).

<!-- BEGIN GENERATED problems page=rebuild/file-formats.md -->
### A stored map comes back without its unknown places

- **Affects:** navigation on a stored map
- **What you see:** Places that the lidar never saw count as free floor when a stored map is loaded, so a path may lead through them.
- **Why:** Nav2 1.1.14 stores an unknown cell as the gray value 205. Read back, that is an occupied share of 0.196, which lies below the limit of 0.25 for free floor that stands beside the picture.
- **What to do:** Set `free_thresh` in the map's text file to 0.19.
- **Known by:** inferred
- **Evidence:** [nav2-source](../overview/references.md#nav2-source) nav2_map_server/src/map_io.cpp; robot:/home/ubuntu/ros2_ws/src/slam/maps/map_01.yaml
<!-- END GENERATED -->

How this is known: `map_io.cpp` of Nav2's `nav2_map_server`, [tag 1.1.14](../overview/references.md#nav2-source); the four text files; the three public pictures that are the robot's, whose cells hold only 0, 205 and 254.

## Settings of the picture collector

The files up to here tell the robot how to move and see. The next three formats serve another job, the training of a new object detector: this settings file, the pictures and the marks on them.

The picture collector is a window program that stores camera pictures. It remembers its settings in `/home/ubuntu/software/collect_picture/config.ini`, which is written by `QSettings` of the window library Qt in its INI form. The file has one section and three keys, in the order of the alphabet. These are the values on the examined robot:

```ini
[General]
height=480
save_path=/home/ubuntu/my_data
width=640
```

`width` and `height` are whole numbers of pixels, and `save_path` is the folder that holds `JPEGImages`. The tool writes them at each Save. If the file is missing, all three fields stay empty (inferred). Without Qt, Python's `configparser` reads the file. Make it with `interpolation=None`, or a `%` in the path stops it with an error. When you write with it, set `space_around_delimiters=False`, so that Qt finds the values without blanks. It knows nothing of the rules below, so your program must apply them itself.

**Special characters in the path.** Keep to plain letters, digits, `_`, `-`, `.` and `/`; then the text stands as it is. Qt writes other characters by these rules, which a reader without Qt must undo:

| In the path | In the file |
|---|---|
| `\` or `"` | a `\` before it |
| tab, line feed and the like | `\t`, `\n` and so on |
| a letter outside ASCII | `\x` and its Unicode number in hexadecimal digits, for example `\xfc` for a u with two dots. A character above U+FFFF becomes the two codes of its UTF-16 form, for example `\xd83d\xde00` for U+1F600 |
| a digit 0 to 9 or letter a to f, A to F directly after such a code | also as `\x` and its number, so that it is not read as part of the code before it |
| `;`, `,` or `=`, or a blank at the beginning or the end | the whole value stands between `"` and `"`. A blank in the middle changes nothing |

How this is known: the file and Hiwonder's code (`collect_picture/main.py`); the rules from the source of [Qt](../overview/references.md#qt-qtbase-source) (`qsettings.cpp`), not tried.

## Training pictures

In the folder `save_path` the picture collector makes three folders and fills one of them. The layout is that of the PASCAL VOC data sets, a public form that marking and training programs expect:

| Place under `save_path` | Content |
|---|---|
| `JPEGImages/` | `image_1.jpg`, `image_2.jpg` and so on: JPEG, three colors, the size set in the tool (640 x 480) |
| `Annotations/` | made empty; for one XML file for each picture |
| `ImageSets/` | made empty; in the VOC layout it holds lists of the pictures for training and testing |

The manual advises about 100 pictures for each class, that is, for each kind of thing to be found. Do not copy one habit of the original. With the stored size of 640 x 480 it stretches the pictures in height by 1.2 against the camera's 640 x 400, while the detector later sees the camera's own shape. Set the height to 400, and in a copy [scale only the camera's own picture](desktop-tools-camera-programs.md#saving-a-picture).

How this is known: Hiwonder's code; the advice from [the machine learning course](../overview/references.md#maker-manual-chapter-7) page 23.

## Marked pictures

A detector learns from pictures on which a person has marked each thing with a box. The marking program [roLabelImg](../overview/references.md#cgvict-rolabelimg-source) stores these marks in one XML file for each picture, with the picture's name.

The root is `annotation` with the attribute `verified`, `yes` or `no`. In it stand, in this order:

| Element | Content |
|---|---|
| `folder` | the name of the folder that holds the picture, without the path before it |
| `filename` | the picture's name without ending |
| `path` | the picture's path |
| `source` with `database` | always `Unknown` |
| `size` with `width`, `height` and `depth` | the picture's size; `depth` is 3, or 1 for a gray picture |
| `segmented` | 0 |
| one `object` for each box | see below; all straight boxes stand before all turned ones, whatever the order in which they were drawn |

A box that is turned looks like this:

```xml
<object>
  <type>robndbox</type>
  <name>card</name>
  <pose>Unspecified</pose>
  <truncated>0</truncated>
  <difficult>0</difficult>
  <robndbox>
    <cx>100.0</cx>
    <cy>50.0</cy>
    <w>40.0</w>
    <h>20.0</h>
    <angle>1.570796</angle>
  </robndbox>
</object>
```

- **A turned box** has the type `robndbox`: middle, width and height in pixels, rounded to four decimals, and the angle in radians, rounded to six, from 0 up to pi. Closing zeros are left out (`100.0`). Its `truncated` is always 0, also when it reaches over the edge.
- **A straight box** has the type `bndbox`. In place of the inner element stands `bndbox` with `xmin`, `ymin`, `xmax`, `ymax` in whole pixels; the fraction is cut off, not rounded, and `xmin` and `ymin` are at least 1. `truncated` is 1 if `xmin` or `ymin` is 1, `xmax` is the picture's width or `ymax` its height, else 0.

The file has no XML declaration. With Python's `lxml`, which the program prefers, each level is two blanks deep, and a letter outside ASCII stands as `&#252;`; the file ends with one line feed. Without `lxml` everything stands on one line, without a line feed. A reader must take both.

### The corners of a turned box

For training you need the four corners, not the middle and the angle. The drawing shows how the two belong together, and in which order the corners follow.

![A turned box in a picture: x points right, y down, the angle turns clockwise, corners 1 to 4](../images/file-formats/turned-box.svg)

x points to the right and y down, in pixels, so a growing angle turns the box clockwise as you see it. A corner that lies (u, v) from the middle before turning comes to `x = cx + u cos(angle) - v sin(angle)` and `y = cy + u sin(angle) + v cos(angle)`, with (u, v) = (-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2) in this order.

### From marks to training

Nothing on the robot reads the marked pictures or what is made from them. So a converter of your own need not equal the maker's; it must only please the public training program.

[Ultralytics](../overview/references.md#ultralytics-documentation) wants a text file for each picture with one line for each turned box: the number of the class, counted from 0, and the four corners as x and y divided by the picture's width and height. The class numbers must follow [the model's list](software-without-source.md#detection-models). The number of decimals is yours to choose; six are finer than any pixel. For a straight box take the corners (`xmin`, `ymin`), (`xmax`, `ymin`), (`xmax`, `ymax`), (`xmin`, `ymax`), which is a turned box with the angle 0. The pictures lie in `images/train` and `images/val`, and their text files under the same names in `labels/train` and `labels/val`; the training program finds a text by putting `labels` in the place of `images`. `data.yaml` names them with `path` (the folder above both), `train: images/train`, `val: images/val`, and `names`, a mapping from each number to its class. How many pictures you keep for `val` is free; every fifth will do. Whether the maker's script makes the same folders is not known, but the training program takes yours all the same.

The maker's script for this change is `xml2yolo_obb.py` in `/home/ubuntu/third_party_ros2/yolo`. By the manual it is called with `--data` and the folder that holds the pictures and marks, and with `--yaml` and the file `data.yaml` in that folder, which the training is then given. The names of the classes stand in a file `classes.names` in the same folder, one on each line, spelled as in the marks. The script itself was not read, so how it parts the pictures is not known. The formula above and these folders are all that a new one needs.

How this is known: the public source of roLabelImg (`libs/pascal_voc_io.py`, `libs/labelFile.py`), whose robot copy is the same in these two files; the folders and `data.yaml` from [Ultralytics](../overview/references.md#ultralytics-source) (`ultralytics/data/utils.py`); the call of the script from [the machine learning course](../overview/references.md#maker-manual-chapter-7) page 26.

## Grammar of the spoken commands

The last format belongs to the microphone, not to the camera. `xf_mic_asr_offline/config/call.bnf` lists the sentences that the offline speech recognition can understand; it knows no others. Change this file if the robot shall listen to another phrase. What the recognition does with the file is on [software without source](software-without-source.md#spoken-commands-without-the-network).

### Its form

The file is a text in the grammar form BNF, in the edition of iFLYTEK, the maker of the recognition. It is UTF-8 with a byte order mark (`EF BB BF`) and has the line ends of Windows. A small one:

```
#BNF+IAT 1.0 UTF-8;
!grammar call;

!start <callstart>;

<callstart>:<move>|<light>;
<move>:go forward|turn (left|right);
<light>:(start|stop) color recognition;
```

1. The first line names the form.
2. `!grammar` gives the name, which must stay `call`.
3. `!start` names the rule to begin with, which must be the first rule. The other names of rules are free.
4. A rule is a name in angle brackets, a colon, alternatives parted by `|`, and a semicolon. Round brackets group. A rule may run over several lines; the original breaks one of them, directly before a `|`.
5. In English one blank stands between two words, also between a word and a bracket, as in `turn (left|right)`. So the blanks belong to the phrase, and the programs wait for the words with one blank between them. The Chinese rules have no blanks.

### The phrases of the original

The original has 66 phrases, 33 in each language, all allowed at any time. The same phrases stand in the file `call.bnf` of the maker's [public code](../overview/references.md#maker-code), which is under the MIT license. Its first rule lists six others in this order: movement, navigation and action, each first in Chinese and then in English. In the Chinese navigation rule the letters A, B and C stand in single quotation marks, in the English one without. To read the table, make a phrase by taking one alternative from each bracket. Chinese characters are written here as `\u` and their number. The file holds them in UTF-8, and the parts of a Chinese phrase follow each other without a blank.

| Group | English | Chinese |
|---|---|---|
| movement | go forward; go backward; turn left; turn right; stop; move left; move right; dance | in the same order `\u524d\u8fdb`; `\u540e\u9000`; `\u5de6\u8f6c`; `\u53f3\u8f6c`; `\u505c\u4e0b`; `\u5de6\u5e73\u79fb`; `\u53f3\u5e73\u79fb`; `\u8df3\u4e2a\u821e\u5427` |
| navigation | go to (A, B, C) point; go back to the start | `\u53bb` (`A`, `B`, `C`) `\u70b9`; `\u56de\u539f\u70b9`; `\u5bfc\u822a\u642c\u8fd0` (navigate and transport) |
| action: come | come here | `\u8fc7\u6765` |
| action: colors | (start, stop) color recognition; (start, stop) color sorting | (`\u5f00\u542f` start, `\u5173\u95ed` stop) `\u989c\u8272` (`\u8bc6\u522b` recognition, `\u5206\u62e3` sorting) |
| action: one color | (track, gripping) (red, green, blue) object; stop tracking | (`\u8ffd\u8e2a` track, `\u5939\u53d6` grip) (`\u7ea2\u8272` red, `\u7eff\u8272` green, `\u84dd\u8272` blue); `\u505c\u6b62\u8ffd\u8e2a` |
| action: waste | sort waste; stop sort waste | (`\u5f00\u542f` start, `\u5173\u95ed` stop) `\u5783\u573e\u5206\u7c7b` |
| action: shapes | gripping the (sphere, cylinder, cuboid); stop gripping | `\u5939\u53d6` (`\u7403\u4f53`, `\u5706\u67f1\u4f53`, `\u7acb\u65b9\u4f53`); `\u5173\u95ed\u5939\u53d6` |
| action: others | pick a carrot; pass me please; navigate and transport | `\u62d4\u4e2a\u841d\u535c`; `\u62ff\u7ed9\u6211` |

Your file need not equal the original, because the names of the rules are your own, and because the library builds its own form from yours at each start; only the phrases count. If you want the same 899 bytes, so that the hash proves every phrase, do this as well:

- Name the rules behind `callstart` in their order `move`, `moveen`, `navigation`, `navigationen`, `action` and `actionen`.
- Write the frame like the small example, with an empty line after `!grammar call;` and one after the `!start` line, and end the file with an empty line.
- Order the Chinese actions: come; colors as one alternative with two brackets; one color; stop tracking; waste as one alternative; carrot; pass me; shapes; stop gripping.
- Order the English actions: come; color recognition; one color; stop tracking; a line break; color sorting; sort waste; stop sort waste; carrot; pass me; navigate and transport; shapes; stop gripping.

The SHA-256 is then `2c82416b6aa1523e39c26083e2c41f71b00bfb7d68cf49bb7de90545855d44d2`.

A phrase has an effect only if a [program](voice-programs.md) waits for exactly these words, so a new phrase needs a change there too. The maker's [public code](../overview/references.md#maker-code) has another edition with one rule more, three Chinese phrases for a competition: `\u6392\u9664` (clear away) followed by `\u6613\u71c3\u7269` (flammable), `\u6613\u7206\u7269` (explosive) or `\u6709\u6bd2\u7269` (poisonous).

How this is known: the file on the robot; a file put together by these rules had its bytes. The meaning of the signs is from their use there (inferred).

## Check your copy

These tests tell a wrong file before a robot meets it. Each needs only a PC. `save()`, `get()` and `put()` are the functions on this page, and "the example" is the one in the section of that format.

| Format | Test | Expected |
|---|---|---|
| YAML | `save()` with `{'/**': {'ros__parameters': {'plane_distance': 0.32}}}` | 49 bytes, SHA-256 `156b74f3dd6e7c1efa794b9a280447fb55734438462f9fe248a88f4da975c6ef` |
| YAML | the same with 227 | 48 bytes; in the program the parameter is a whole number |
| YAML | `save()` through a link to a file of mode 664 | the link is still a link, and the file behind it has the new text and mode 664 |
| switches | `get()` with the switches file and `MIC_TYPE` | `xf` |
| switches | `put()` with `MIC_TYPE` and `WonderEchoPro` | one line differs; every other byte is the same |
| colors | your color program with the example file, list `Stereo`, a plain area of RGB 200, 30, 30 | L, A, B = 110, 191, 173, so it is red |
| colors | the same area with red and blue exchanged by mistake | 71, 186, 44, not red; with the robot's limits it would be blue |
| marked pictures | the corners of the box in the example | (110, 30), (110, 70), (90, 70), (90, 30) |
| marked pictures | a straight box from (0.4, 5.9) to (9.7, 20.2) in a picture of 640 x 480 | 1, 5, 9, 20; `truncated` 1 |
| marked pictures | a whole file with only the box of the example, not verified, for `/home/ubuntu/my_data/JPEGImages/image_1.jpg`, 640 x 480, depth 3 | 628 bytes, SHA-256 `ca22d8f5890fe321cf2de28839df743e5b5c016689f7326311eb9b3139b8ad9d` |
| marked pictures | the line of the turned box for training, class 0, picture 640 x 480 | `0 0.171875 0.0625 0.171875 0.145833 0.140625 0.145833 0.140625 0.0625` |
| maps | the text `map_03.yaml`, with the origin -1.28, -13.7 | 124 bytes, and its sum is in the list of hashes. With a line feed as the last sign, or `0.0` for the turn, it is not the original's form |
| maps | the public `map_03.pgm` | 72948 bytes, 151 x 483 cells: 681 of value 0, 12972 of 254, 59280 of 205 |
| maps | the same map loaded by Nav2 1.1.14 with `free_thresh` 0.25 | 72252 free cells, 681 obstacles, none unknown |

How this is known: computed on 2026-12-29, the colors with OpenCV 4.11, whose values may differ by 1 from another version; the marked pictures with a program of this spec's own, laid out as `lxml` does; the last line from the formula, not from a run.

## What a rebuild should not copy

The original has some habits that a new program can drop without harm to the others:

- Writing straight over the old file. A break in the middle leaves half a file; [the function above](#write-a-file-without-leaving-half-of-one) does not.
- Saving a measured distance [where no launch file reads it](#parameter-files), as three examples do.
- One key, `plane_distance`, for two units. If you write all four examples yourself, name the unit in the key.
- Reading the switches by a search that also finds lines that are switched off, so that an old line can win over the right one.
- [Stretched training pictures](#training-pictures), three digits for the place of a map, and the limit 0.25 for free floor in [a new map](#maps).

## What it must copy to stay compatible

As long as one original program is left on the other side of a file, keep these as they are:

- Every path, key and unit in the tables above, and the order L, A, B.
- The form of the lines in `.typerc`.
- The names `map_01`, `Stereo` and `Mono`, and the English phrases in lower case, with only the places `A`, `B` and `C` as capitals.

**Next:** [camera calibrations](camera-calibrations.md) for the numbers to put into the camera's files and how to measure your own, or [stored motion files](stored-motion-files.md) for the largest group of files.

## Open questions

The open points do not stop a rebuild; they concern a trap in the maps and scripts that the robot does not run.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Maps:** with a stored map loaded, run `ros2 topic echo --once --field data /map` and note whether any cell has the value -1; none is expected.
- TODO(robot-on): **Marked pictures:** print `/home/ubuntu/third_party_ros2/yolo/xml2yolo_obb.py` in the container and note which folders it writes, what it puts into `data.yaml`, and how it parts training and test pictures.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
- [Hiwonder's manual, chapter 7](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/7_ROS+Machine_Learning_Course.html) ([details](../overview/references.md#maker-manual-chapter-7))
  - page 23
  - page 26
- [Qt 5.15.3](https://github.com/qt/qtbase/tree/v5.15.3-lts-lgpl) ([details](../overview/references.md#qt-qtbase-source))
- [rcl](https://github.com/ros2/rcl/tree/humble) ([details](../overview/references.md#ros2-rcl-source))
- [Nav2](https://github.com/ros-navigation/navigation2/tree/1.1.14) ([details](../overview/references.md#nav2-source)): nav2_map_server/src/map_io.cpp
- [Ultralytics 8.4.10](https://github.com/ultralytics/ultralytics/tree/v8.4.10) ([details](../overview/references.md#ultralytics-source))
- [Ultralytics YOLO manual](https://docs.ultralytics.com/) ([details](../overview/references.md#ultralytics-documentation))
- [roLabelImg](https://github.com/cgvict/roLabelImg) ([details](../overview/references.md#cgvict-rolabelimg-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
