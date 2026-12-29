<!--
title: "Example programs: camera pictures"
description: "How to write the maker's examples for colors, printed tags and tracking -- nine programs, among them the color finder and the tag finder that other examples need, with interfaces, steps, constants, repairs."
part: rebuild
status: draft
order: 81
group: Examples, voice and large models
-->
# Example programs: camera pictures

Nine programs of the package `example` turn the color picture of the depth camera into something you can watch: a line in the log, a drawn model, a movement of the arm, a turn or a walk. Two of them are finders. The color finder `color_detect` and the tag finder `apriltag_recognition` publish what they see, and six other examples read it, one of them on [another page](example-programs-transport.md). So the interfaces of these two must be exact, while the other seven are ends of the chain. None of the nine runs after a normal start. Remember that two of them, `apriltag_track` and `kcf`, send velocities to the legs, and that a velocity of zero does not stop the legs.

This page rests on the maker's code on the examined robot, read completely, and on the public source of the libraries it uses. No example was run on the robot. The [tests](example-programs-camera-pictures-tests.md) were worked out on a PC. What a rebuild still cannot know is the unit of a tag's distance on real tags, and how large and how quick the movements are. You write the nine programs yourself; the libraries, the tracker's network and the drawn models you download. The package, its commands and its launch files, which start programs and hand them settings, are made on [walking and posture](example-programs-body-and-vision.md). Read first: [the shared libraries](maker-libraries.md).

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

The drawing shows the two finders behind the camera, and what each other program does with a picture or a result. It leaves out the fixed pose that most of the programs take once at their start.

```mermaid
flowchart LR
  CAM[depth camera driver] -->|picture| CD["color_detect<br/>finds colors"]
  CAM -->|picture, lens values| AD["apriltag_recognition<br/>finds printed tags"] & AR["ar<br/>draws a model"]
  CAM -->|picture| K["kcf<br/>turns after an object"]
  CD -->|areas| CP["color_position<br/>writes to the log"] & CR["color_recognition<br/>answers with the arm"] & CT["color_track<br/>follows with the arm"]
  AD -->|tags| AP["apriltag_position<br/>writes to the log"] & IP["intelligent_pick<br/>on another page"] & AT["apriltag_track<br/>walks after a tag"]
  CT <-->|height, servo counts| AK[arm calculation]
  CR & CT -->|servo positions| SP[servo program]
  AT & K -->|velocity| WP[walking program]
```

## How it works

Follow a red block through `color_track`. Its launch file starts the walking program (`/controller`), the servo program (`/controller_manager`), the arm calculation (`/arm_kinematics`), the camera and the color finder. The program puts the arm in a middle pose. Then it tells the color finder to look for red, by a service, which is a call with an answer.

From then on each camera picture gives one message on a [topic](../api/ros2-basics.md), a named stream of messages. The message holds the place of the largest red area in the picture. The program compares that place with the middle of the picture and shifts two numbers a little: the height of the gripper, and the position of servo 19, which turns the arm. Positions are in [counts](../hardware/servos.md#position-units), the servos' unit of 0.24 degrees. The program asks the arm calculation for the counts that give this height, and sends them to the servo program. So the next picture should show the block nearer to the middle.

The other programs are the same chain with another end. They read the first area or the first tag of each message, and turn its place into a line in the log, a velocity or an arm movement. Only `ar` and `kcf` need no finder, because they work on the camera picture themselves. This has three consequences:

- **Only the first entry of a message counts.** The order in which a finder lists its results is therefore part of its interface.
- **A finder must also publish when it finds nothing.** Its readers forget their object only when an empty list arrives.
- **A follower that ends leaves the last velocity behind.** The walking program goes on with it, also with a zero, until it receives a [stop](../api/walking.md#stop-the-robot).

How this is known: Hiwonder's code; not tried. That the arm turns toward the block follows from the sign of the formula and the maker's direction of servo 19 (inferred).

## What you need

Besides the workspace, the camera examples need two public libraries, the files of a tracker and the files of the drawn models. The versions are those of the examined robot.

| What | Version in the container | Used by |
|---|---|---|
| ROS 2 Humble with `rclpy` 3.3.13, `cv_bridge` | as on [ROS set-up](ros-setup.md) | all |
| OpenCV with the module for neural networks | loads as 4.12.0 | all |
| NumPy, SciPy | 1.24.4, 1.8.0 | all; `ar` |
| Python module `apriltag` of the public [AprilTag library](../overview/references.md#aprilrobotics-apriltag-source) | 3.4.2, from the package `ros-humble-apriltag`; `pip list` does not show it | `apriltag_recognition`, `ar` |
| two files of the Nano tracker | see [software without source](software-without-source.md) | `kcf` |
| five model files | see [the model files](#the-model-files) | `ar` |
| the maker's modules `controller`, `kinematics`, `arm_kinematics`, `servo_controller`, `sdk` | [every module and its page](maker-libraries.md#every-importable-module) | as named below |
| the types of `interfaces` | [interface definitions](interface-definitions.md#app-modes-examples-and-picture-results-interfaces) | all |

Take care with the module `apriltag`. The ROS package puts it into `/opt/ros/humble/lib/python3.10/site-packages`. Another module of the same name in the Python Package Index has a different interface, so do not install that one (inferred).

From the maker's own modules the nine programs need only these calls. The table gives each call as the programs use it, so that you can write against it before you read the page behind the link:

| Call | What it does here | Used by |
|---|---|---|
| [`StepController()`](walking-program-commands.md#methods-of-stepcontroller), then `set_build_in_pose('DEFAULT_POSE', 1)` | takes the stance with the legs in 1 s | `color_recognition`, `color_position`, `apriltag_position`, `apriltag_track` |
| [`ControllerClient()`](walking-program-commands.md#the-class-controllerclient), then `traveling(gait=-2, time=1, steps=0)` | sends one `Traveling` message; what is not named has the defaults stride 30, height 15 and 0 for direction and rotation | `kcf` |
| [`set_servo_position(publisher, seconds, ((id, count), ...))`](servo-program.md#a-helper-for-other-programs) | publishes one message for arm servos | all six that move the arm |
| [`set_pose_target([x, y, z], pitch, [lowest, highest], resolution, duration=1.0)`](manipulator-kinematics-program.md#helpers-for-other-programs) | only builds the request for `/arm_kinematics/set_pose_target`; you call the service yourself | `color_track` |
| [`PID(P, I, D)`](maker-libraries.md#controller-sdkpid) with `SetPoint`, `update(value)`, `output`, `clear()` | output = P x (`SetPoint` - value) and the parts for sum and change; `clear` also sets `SetPoint` to 0 | `color_track`, `apriltag_track`, `kcf` |
| [`common.get_yaml_data(path)`, `common.range_rgb`](maker-libraries.md#shared-helpers-sdkcommon) | reads a settings file; the drawing colors by name | `color_detect` |

How this is known: `container-python.txt` and the lists of packages and files of the container of 2026-12-29 for the versions, the imports and calls of the programs for the rest.

## Interfaces

These are the names that a rebuild must reproduce. A node is a running program as ROS sees it, and its name is not always that of the command: three of the nine differ. The table gives both, with what each program reads.

| Command | Node | Reads | Does |
|---|---|---|---|
| [`color_detect`](#the-color-finder-color_detect) | `/color_detect` | camera picture | publishes areas of chosen colors |
| [`color_recognition`](#answering-a-color-color_recognition) | `/color_recognition` | areas and picture of the color finder | moves one servo for each of three colors |
| [`color_position`](#naming-the-place-of-a-color-color_position) | `/color_position` | areas and picture of the color finder | writes the place of one color to the log |
| [`color_track`](#following-a-color-with-the-arm-color_track) | `/color_track` | areas of the color finder | keeps a color in the middle of the picture |
| [`apriltag_recognition`](#the-tag-finder-apriltag_recognition) | `/apriltag_detect` | camera picture, lens values | publishes numbers and places of tags |
| [`apriltag_position`](#naming-the-place-of-a-tag-apriltag_position) | `/apriltag_position` | tags and picture of the tag finder | writes the place of a tag to the log |
| [`apriltag_track`](#walking-after-a-tag-apriltag_track) | `/object_tracking` | tags and picture of the tag finder | walks and turns after one tag |
| [`ar`](#a-model-on-a-tag-ar) | `/ar` | camera picture, lens values | draws a model on each tag |
| [`kcf`](#turning-after-a-chosen-object-kcf) | `/kcf_track` | camera picture | turns the robot after a chosen object |

### Topics

The camera picture comes from `/depth_cam/rgb/image_raw`, the lens values from `/depth_cam/rgb/camera_info`. Every publisher and subscription of these programs has queue 1 and the default settings of ROS 2 (reliable, volatile). A program that wants to know what the camera sees subscribes to one of the two topics that end in `_info`; the three pictures show results only as drawings.

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,type,meaning where=page:rebuild/example-programs-camera-pictures.md sort=name -->
| Topic | Type | Meaning |
|---|---|---|
| /apriltag_detect/apriltag_info | interfaces/msg/ApriltagsInfo | The printed tags found in one camera picture; one message for each picture, with an empty list if there is none. |
| /apriltag_detect/image_result | sensor_msgs/msg/Image | The camera picture (rgb8) with corners, axes and number of each tag drawn into it. |
| /ar/image_result | sensor_msgs/msg/Image | The camera picture (rgb8) with a model drawn on each printed tag. |
| /color_detect/color_info | interfaces/msg/ColorsInfo | The colored areas found in one camera picture; one message for each picture, with an empty list if there is none. |
| /color_detect/image_result | sensor_msgs/msg/Image | The camera picture (bgr8) with the areas found drawn into it. |

- **/apriltag_detect/image_result, /ar/image_result, /color_detect/image_result:** The header is empty: no time and no frame.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

### What the color finder reports

Each message of `/color_detect/color_info` holds a list, and each entry of the list describes one area. Which fields are filled depends on the kind of result asked for, `line`, `rect` or `circle`:

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=field,unit,allowed,meaning where=interface:/color_detect/color_info notes=no -->
| Field | Unit | Values | Meaning |
|---|---|---|---|
| data | does not apply | 0 to 3 entries: the line, then the rect, then the circle | The areas found, at most one of each kind. |
| color | does not apply | one of the names given to /color_detect/set_param | The color of the area. |
| width, height | pixels | those of the picture that came in: 640 and 400 with the robot's camera | Size of the whole camera picture. |
| x, y | pixels | from the upper left of the whole picture, x to the right, y down | The middle of the area. For the kind line, x is the weighted middle of the strips and y is always height - 50, so 350 with the robot's camera. |
| radius | pixels | 0 for the kinds rect and line | Radius of the smallest circle around the area. |
| angle | degrees | above 0 to 90 as OpenCV gives it, cut to a whole number; 0 for the kinds circle and line | Turn of the smallest box around the area. |
<!-- END GENERATED -->

### What the tag finder reports

Each entry of `/apriltag_detect/apriltag_info` describes one tag. Two fields do not hold what their names suggest: the place is that of a text and not of the tag, and the distance is counted in half edges of the tag.

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=field,unit,allowed,meaning where=interface:/apriltag_detect/apriltag_info -->
| Field | Unit | Values | Meaning |
|---|---|---|---|
| id | does not apply | 0 to 586 | Number of the tag in the family tag36h11. |
| x, y | pixels | from the upper left of the picture | Not the middle of the tag but the lower left corner of the text drawn below it: for a one-digit number 15 to the left of the middle and 39 below it. |
| w | pixels | about 0 for a tag turned by 90 degrees, below 0 for one upside down | How far the lower right corner of the tag lies to the right of the lower left one. |
| d | half the edge of the tag's black square | cut to a whole number | Distance from the lens to the tag along the camera's line of sight. Times half the edge length it is a length: for a 50 mm tag, 15 means 375 to 400 mm. |

- **x, y:** With two digits x is 21 to the left, with three digits 27.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

### Services of the color finder

The color finder finds nothing until a caller has named a color, so `/color_detect/set_param` is the service that every color example calls. The others choose the part of the picture that is searched, show that the program is ready, or were meant to begin and end the reception of pictures:

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect where=node:/color_detect,page:rebuild/example-programs-camera-pictures.md sort=name notes=no -->
| Service | Type | Effect |
|---|---|---|
| /color_detect/init_finish | std_srvs/srv/Trigger | None; its presence says that the program is ready. |
| /color_detect/set_circle_roi | interfaces/srv/SetCircleROI | Sets the part of the picture that is searched for colors of the kind circle. |
| /color_detect/set_line_roi | interfaces/srv/SetLineROI | Sets the three strips of the picture, and the weight of each, for the kind line. |
| /color_detect/set_param | interfaces/srv/SetColorDetectParam | Replaces the list of colors to look for, each with its kind of result. An empty list switches the search off. |
| /color_detect/set_rect_roi | interfaces/srv/SetCircleROI | Sets the part of the picture that is searched for colors of the kind rect. |
| /color_detect/start | std_srvs/srv/Trigger | Nothing while pictures are being received. |
| /color_detect/stop | std_srvs/srv/Trigger | Meant to end the camera subscription; by the code it ends the program. |
<!-- END GENERATED -->

All but `/color_detect/stop` answer `success` true, whatever they were given, so a caller cannot tell from the reply whether its request was good. `stop` gives no reply: it calls a function of ROS 1 that ROS 2 does not have, and the error ends the program. It was meant to give up the subscription to the camera and to answer `success` true with the `message` `stop`; `start` was meant to subscribe again. Do that in yours, with `destroy_subscription`.

The next table says what a request may hold. The row that matters most is `color_name`, because a wrong name ends the picture processing while the reply says success. The edges `y_min`, `y_max`, `x_min` and `x_max` are in pixels, and the field `scale` is ignored for the kinds `rect` and `circle`.

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=interface,field,allowed,meaning where=page:rebuild/example-programs-camera-pictures.md,part:request sort=interface notes=no -->
| Used on | Field | Values | Meaning |
|---|---|---|---|
| /color_detect/set_circle_roi | y_min, y_max, x_min, x_max | not checked; rows y_min to y_max - 1 and columns x_min to x_max - 1 | The part of the picture to search. |
| /color_detect/set_line_roi | y_min, y_max, x_min, x_max | not checked; a strip must hold pixels of the picture, which has 400 rows with the robot's camera | One of the strips roi_up, roi_center and roi_down. |
| /color_detect/set_line_roi | scale | the maker's settings file has 0.1, 0.2 and 0.7; the program takes the sum to be 1 | Weight of this strip in the middle of the line. It travels as a 32-bit float, so with 0.1, 0.2 and 0.7 the reported x can be one pixel too small. |
| /color_detect/set_param | color_name | red, green, blue, black, white; an empty name is skipped. A name without limits in lab_config.yaml ends the processing; yellow has limits but cannot be drawn and ends it too | A color to look for. |
| /color_detect/set_param | detect_type | line, rect; any other text counts as circle, for which the maker's programs write circle. A color has one kind: named twice in a call, the last kind counts for both entries | The kind of result wanted. |
| /color_detect/set_rect_roi | y_min, y_max, x_min, x_max | not checked; rows y_min to y_max - 1 and columns x_min to x_max - 1 | The part of the picture to search. |
| /color_track/set_color | data | red, green, blue, black, white | The color to follow. |
<!-- END GENERATED -->

### Services of the other programs

Most programs offer `init_finish` (`std_srvs/srv/Trigger`). It does nothing when called; that it exists is the sign that the program is ready. Each `init_finish`, that of the color finder too, answers `success` true with an empty `message`. `apriltag_position` and the tag finder have none. The services with an effect are described with their programs: `/color_recognition/start` and `/color_position/start`, then `start`, `stop` and `set_color` of `/color_track`, and `/object_tracking/set_target_tag`.

<details>
<summary>All 18 services with reply, behavior on failure and remarks</summary>

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect,reply,on_failure,known_by where=page:rebuild/example-programs-camera-pictures.md sort=name -->
| Service | Type | Effect | Reply | On failure | Known by |
|---|---|---|---|---|---|
| /ar/init_finish | std_srvs/srv/Trigger | None; it exists before the model is loaded. | `success` true. | none known | Hiwonder's code |
| /color_detect/init_finish | std_srvs/srv/Trigger | None; its presence says that the program is ready. | `success` true. | none known | Hiwonder's code |
| /color_detect/set_circle_roi | interfaces/srv/SetCircleROI | Sets the part of the picture that is searched for colors of the kind circle. | `success` true, `message` set_circle_roi. | none known | Hiwonder's code |
| /color_detect/set_line_roi | interfaces/srv/SetLineROI | Sets the three strips of the picture, and the weight of each, for the kind line. | `success` true, `message` set_line_roi. | A strip that holds no pixel of the picture, such as one below row 400, ends the picture processing as soon as a line is looked for; the reply still says success. | Hiwonder's code |
| /color_detect/set_param | interfaces/srv/SetColorDetectParam | Replaces the list of colors to look for, each with its kind of result. An empty list switches the search off. | `success` true, `message` set_param; the color names are not checked. | A color name that is not in lab_config.yaml ends the picture processing; the reply still says success. | Hiwonder's code |
| /color_detect/set_rect_roi | interfaces/srv/SetCircleROI | Sets the part of the picture that is searched for colors of the kind rect. | `success` true, `message` set_rect_roi. | none known | Hiwonder's code |
| /color_detect/start | std_srvs/srv/Trigger | Nothing while pictures are being received. | `success` true, `message` start. | none known | Hiwonder's code |
| /color_detect/stop | std_srvs/srv/Trigger | Meant to end the camera subscription; by the code it ends the program. | No reply (inferred): the error comes before it. | The program ends with an error. | Hiwonder's code |
| /color_position/init_finish | std_srvs/srv/Trigger | None; its presence says that the program is ready. | `success` true. | none known | Hiwonder's code |
| /color_position/start | std_srvs/srv/Trigger | Asks /color_detect once more to look for the chosen color. | `success` true, `message` start, also if /color_detect refused. | No reply while /color_detect does not answer. | Hiwonder's code |
| /color_recognition/init_finish | std_srvs/srv/Trigger | None; its presence says that the program is ready. | `success` true. | none known | Hiwonder's code |
| /color_recognition/start | std_srvs/srv/Trigger | Asks /color_detect once more to look for red, green and blue. | `success` true, `message` start, also if /color_detect refused. | No reply while /color_detect does not answer. | Hiwonder's code |
| /color_track/init_finish | std_srvs/srv/Trigger | None; its presence says that the program is ready. | `success` true. | none known | Hiwonder's code |
| /color_track/set_color | interfaces/srv/SetString | Chooses the color to follow: red, green, blue, black or white. | `success` true, `message` set_color, also for an unknown name. | An unknown name ends the picture processing of /color_detect without a message to the caller. | Hiwonder's code |
| /color_track/start | std_srvs/srv/Trigger | Lets the arm follow the color; if an object is already seen, the arm moves at once. | `success` true, `message` start. | none known | Hiwonder's code |
| /color_track/stop | std_srvs/srv/Trigger | Stops the arm where it is, then by the code ends the program with an error. | No reply (inferred): the error comes before it. | The program ends. | Hiwonder's code |
| /kcf_track/init_finish | std_srvs/srv/Trigger | None; its presence says that the program is ready. | `success` true. | none known | Hiwonder's code |
| /object_tracking/set_target_tag | interfaces/srv/SetPoint | Meant to choose another tag; by the code no tag is followed any more. | `success` true, `message` set_target_color, although nothing useful was set. | It never reports one. | Hiwonder's code |

- **/color_detect/set_circle_roi, /color_detect/set_rect_roi:** Values are not checked. The field scale is ignored.
- **/color_detect/set_line_roi:** By the code the kind line works only after this call.
- **/color_detect/start:** It was meant to subscribe to the camera again after stop, but stop ends the program.
- **/color_detect/stop:** The program calls a function of ROS 1 that ROS 2 does not have.
- **/color_position/start, /color_recognition/start:** The program does this by itself at its start.
- **/object_tracking/set_target_tag:** The program stores the whole request where the number should be and reads none of its fields, so it never equals a tag number. Which of x, y and z was meant cannot be told from it. It then sends velocities of zero, on which by the walking code the legs go on stepping.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

### Parameters

A parameter is a setting that a program gets at its start. You can give these eight as arguments of the launch files:

| Program | Argument | As shipped | What it does |
|---|---|---|---|
| `color_detect` | `enable_display` | false; the launch file of `color_track` passes true | opens a window with the picture |
| `color_detect` | `enable_roi_display` | false | draws the searched part as a thin yellow box, for the kinds `rect` and `circle` |
| `color_detect` | `use_depth_cam` | true | nothing: the program never reads it |
| `color_position` | `color` | `red` | the color to look for: red, green, blue, black or white |
| `color_track` | `start` | true | follows red at once; with false it waits for `/color_track/set_color` and `/color_track/start` |
| `apriltag_recognition` | `enable_display` | true; the launch files of `apriltag_position` and `apriltag_track` pass false | opens a window with the picture |
| `apriltag_track` | `target_tag` | 1 | the number of the tag to follow, 0 to 586 |
| `ar` | `model` | `bicycle` | what is drawn: `bicycle`, `fox`, `chair`, `cow`, `wolf` or `rectangle`; any other name ends the program at its start |

The other twelve come from the file `roi.yaml` and say which part of the picture the color finder searches. They belong to a picture of 480 rows, but the robot's camera gives 400. `roi_circle` and `roi_rect` both hold the rows 0 to 480 and the columns 0 to 640; they count until `/color_detect/set_circle_roi` or `/color_detect/set_rect_roi` is called. `roi_line` holds three strips over the columns 0 to 640: `roi_up` with the rows 330 to 360, `roi_center` 390 to 420 and `roi_down` 450 to 480. Their weights 0.1, 0.2 and 0.7 stand in `scale`. The strips are never used, because by the code only those from `/color_detect/set_line_roi` work.

The programs declare none of these parameters; they take what they are given (`allow_undeclared_parameters` and `automatically_declare_parameters_from_overrides`). So most of them fail or lack a value when they are started without their launch file.

<details>
<summary>All 20 parameters with type, unit and allowed values</summary>

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=node,name,type,effect,shipped_value,unit,range where=page:rebuild/example-programs-camera-pictures.md sort=node -->
| Node | Parameter | Type | Effect | Value as shipped | Unit | Allowed values |
|---|---|---|---|---|---|---|
| /apriltag_detect | enable_display | bool | If true, the program opens a window with its picture. | true | does not apply | not recorded |
| /ar | model | string | What is drawn on the tag. | bicycle | does not apply | bicycle, fox, chair, cow, wolf, rectangle |
| /color_detect | enable_display | bool | If true, the program opens a window with its picture. | false | does not apply | not recorded |
| /color_detect | enable_roi_display | bool | If true, the searched part is drawn into the picture as a thin yellow box, for the kinds rect and circle. | false | does not apply | not recorded |
| /color_detect | use_depth_cam | bool | None: the program never reads it. | true | does not apply | not recorded |
| /color_detect | roi_line.roi_up | integer array | Meant as the strip y_min, y_max, x_min, x_max for the kind line; by the code it cannot be used, see known problems. | [330, 360, 0, 640] | pixels | not recorded |
| /color_detect | roi_line.roi_center | integer array | Meant as the strip y_min, y_max, x_min, x_max for the kind line; by the code it cannot be used, see known problems. | [390, 420, 0, 640] | pixels | not recorded |
| /color_detect | roi_line.roi_down | integer array | Meant as the strip y_min, y_max, x_min, x_max for the kind line; by the code it cannot be used, see known problems. | [450, 480, 0, 640] | pixels | not recorded |
| /color_detect | roi_line.scale | double array | None: the program never reads it. Meant as the weights of the upper, middle and lower strip. | [0.1, 0.2, 0.7] | does not apply | not recorded |
| /color_detect | roi_circle.x_min | integer | One edge of the part of the picture searched for colors of the kind circle. | 0 | pixels | not recorded |
| /color_detect | roi_circle.x_max | integer | One edge of the part of the picture searched for colors of the kind circle. | 640 | pixels | not recorded |
| /color_detect | roi_circle.y_min | integer | One edge of the part of the picture searched for colors of the kind circle. | 0 | pixels | not recorded |
| /color_detect | roi_circle.y_max | integer | One edge of the part of the picture searched for colors of the kind circle. | 480 | pixels | not recorded |
| /color_detect | roi_rect.x_min | integer | One edge of the part of the picture searched for colors of the kind rect. | 0 | pixels | not recorded |
| /color_detect | roi_rect.x_max | integer | One edge of the part of the picture searched for colors of the kind rect. | 640 | pixels | not recorded |
| /color_detect | roi_rect.y_min | integer | One edge of the part of the picture searched for colors of the kind rect. | 0 | pixels | not recorded |
| /color_detect | roi_rect.y_max | integer | One edge of the part of the picture searched for colors of the kind rect. | 480 | pixels | not recorded |
| /color_position | color | string | The color to look for. | red | does not apply | red, green, blue, black, white |
| /color_track | start | bool | If true, the program chooses red and follows it at once; if false, it waits for /color_track/set_color and /color_track/start. | true | does not apply | not recorded |
| /object_tracking | target_tag | integer | The number of the tag to follow. | 1 | does not apply | 0 to 586, the tags of the family tag36h11 |

- **/apriltag_detect:** The launch files of apriltag_position and apriltag_track pass false.
- **/ar:** Any other name ends the program at its start.
- **/color_detect:** color_track_node.launch.py passes true.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

How this is known: Hiwonder's code, for all names, types, values and effects of this section; no topic was read and no service called on the robot. That `stop` gives no reply is inferred.

## What the programs share

Behind these interfaces the programs are built alike, so this section tells once what the later ones only name. "Cut to a whole number" means on this page that the fraction is dropped.

### How a picture is taken in

The robot's camera gives 640 x 400 pixels. Take the width W and the height H from each picture, never from a constant. The maker's numbers partly belong to a picture of 480 rows: the regions in `roi.yaml` and the first lens values.

The callback, the function that ROS calls for each picture, turns the picture into an OpenCV array and puts it into a queue of two. If the queue is full, it first throws the older picture away, so a slow program still works on new ones. A thread takes the pictures out. It waits at most 1 s at a time, so that it notices when the program is to end. So work `color_detect`, `color_recognition`, `color_position`, `apriltag_track` and `kcf`, which waits without limit. The three others that take pictures, `apriltag_recognition`, `apriltag_position` and `ar`, do all the work in the callback.

### Start and ready sign

A program offers its own services before it waits for those of others. Only `init_finish` comes at the end of the set-up; in `apriltag_track` and `ar` it comes a little before the end. Three programs call a service during their set-up and wait for the reply: `color_recognition`, `color_position` and `color_track`. They do it in a one-time timer of 0 s in a reentrant callback group, whose callbacks may overlap, and run in a `MultiThreadedExecutor`, an event loop with several threads. They wait for a reply in a loop without limit or pause. `kcf` is built in the same way but calls no service. `apriltag_position` and `apriltag_track` use such a timer too, but an ordinary event loop.

### How Ctrl+C is taken

A program can send a last message only while ROS still runs. `color_recognition`, `color_position`, `color_track` and `kcf` therefore take the signal over themselves after `rclpy.init()`, because `rclpy` would shut ROS down at once ([both ways to do it](example-programs-body-and-vision.md#what-ctrlc-does)). Their handler only notes that the program is to end, and the thread that works on the pictures ends the rest; that of `kcf` also sends a message. So while one of the four still waits for the service of another program, Ctrl+C does nothing (inferred). In yours, look at the note in each wait, and [give the event loop a short limit](example-programs-body-and-vision.md#ctrlc-in-a-program-that-handles-events), so that Ctrl+C also works when no message arrives. The two finders, `apriltag_position`, `apriltag_track` and `ar` leave Ctrl+C to `rclpy` and send nothing at their end.

### The pose at the start

Five programs begin with a fixed pose of arm and legs. The arm gets one message on `/servo_controller` with the unit `pulse` and the time 1 s, which puts servos 19 to 24 at these counts. Below, the first row is called the first arm pose, and the other one the second.

| Program | 19 | 20 | 21 | 22 | 23 | 24 |
|---|---|---|---|---|---|---|
| `color_recognition`, `apriltag_position`, `apriltag_track`, `kcf` | 500 | 750 | 200 | 150 | 500 | 700 |
| `color_position` | 500 | 670 | 40 | 210 | 500 | 700 |

Together with the arm these programs take the stance [`DEFAULT_POSE`](walking-program-leg-geometry.md#the-built-in-stances) with the legs in 1 s. `kcf` asks the walking program for it, by a `Traveling` message with `gait` -2 (stride 30, height 15, `time` 1.0, `steps` 0). It sends this through a [`ControllerClient`](walking-program-commands.md#the-class-controllerclient), whose making waits for the service `/controller/set_pose_1`. The others move the legs through a [`StepController`](walking-program-commands.md#methods-of-stepcontroller) of their own, the class that does the work inside the walking program. This object is a node of its own, and none of the programs hands it to the event loop. So `/step_controller/cmd_param` does nothing to it. `color_track` makes such an object too and never uses it; leave it out.

### Windows and log

`ar`, `kcf`, `color_recognition`, `color_position`, `apriltag_position` and `apriltag_track` always open a picture window; the two finders do so with `enable_display`, and `color_track` has none. Without a screen these programs fail at the first picture (inferred). The window is called `result` in `color_detect`, `ar` and `kcf`, and `image` in the others. After each picture call `cv2.waitKey(1)`, or the window shows nothing. Keys end `color_recognition` and `color_position` (q or Esc) and `apriltag_track` (any key), and s chooses in `kcf`. In the windows of `color_detect`, `apriltag_recognition`, `apriltag_position` and `ar` no key does anything. Turn pictures in `rgb8` into OpenCV's order, blue first, before you show them. Messages in the log about the course ("start", "set color success") are green like those of the [gait examples](example-programs-body-and-vision.md#gait-examples). No program reads them, so their words are yours to choose where this page gives none.

How this is known: Hiwonder's code of the programs named; not tried.

## The color finder: `color_detect`

The color finder looks for chosen colors in each camera picture. It publishes at most one area for each of three kinds of result: `line` for one place weighed over three strips, `rect` for the smallest turned box, and `circle` for the smallest circle around an area. At the start:

1. Choose the list of color limits: `Stereo` if the variable `DEPTH_CAMERA_TYPE` is `aurora`, as on this robot, otherwise `Mono`. A missing variable ends the program.
2. Subscribe to the camera picture (as `bgr8`), and read `/home/ubuntu/software/lab_tool/lab_config.yaml` once. The file holds `lab: <list>: <color>: min: [L, a, b], max: [L, a, b]`; the values are on [camera calibrations](camera-calibrations.md#color-limits). A change in the file counts only after a new start.
3. Read the parameters, make publishers and services, start the working thread. No color is chosen yet, but from now on every picture gives a message, with an empty list.

For each picture, with W x H pixels:

1. Turn it into CIELAB, that is lightness, green to red, and blue to yellow (`COLOR_BGR2LAB`, 8 bit). Then blur it (`GaussianBlur`, 3 x 3, sigma 3).
2. For each chosen color, in the order of the list, cut out the part of the picture that belongs to its kind. Mark all pixels whose three values lie within the limits, both ends included (`inRange`). Erode and then dilate the marks with a 3 x 3 rectangle. Find the outer outlines (`RETR_EXTERNAL`, `CHAIN_APPROX_TC89_L1`) and take the largest by area; any area above 0 counts.
3. For the kinds `rect` and `circle`, keep only the largest area over all colors of the kind. Of equal ones the first stays.
4. For `rect` take the smallest turned box (`minAreaRect`, corners by `boxPoints`, cut to whole numbers, moved by the corner of the searched part). Draw it with thickness 2. The entry has x and y, the middle between corners 0 and 2 cut to whole numbers, and the angle, cut to a whole number.
5. For `circle` take the smallest circle around the outline (`minEnclosingCircle`). Cut x, y and radius to whole numbers, add the corner of the searched part, and draw the circle with thickness 2. The entry has x, y and radius.
6. For `line` work out one place from three strips, as the next section says.
7. Publish the list: first the line, then the rect, then the circle, each only if found. Every entry carries the color, W and H; fields without a value are 0.
8. Show the window `result` if wanted, and publish the picture on `~/image_result` as `bgr8`. Then wait until 0.03 s have passed since the picture was asked for.

Draw with the colors of [`range_rgb`](maker-libraries.md#colors-and-drawing), which has red, blue, green, black and white. The box around the searched part, if wanted, has the color 0, 255, 255 (blue, green, red) and thickness 1. It is drawn before the areas, and only for a kind that is being looked for. With the camera's 400 rows its lower edge at 480 lies outside the picture.

### The kind `line`

A line gets one place, although the program looks for it in three strips of the picture. Each strip has its rows, its columns and a weight.

1. In each strip do step 2 of the list above.
2. If the strip has an outline, take the smallest turned box, cut its corners to whole numbers as for `rect`, and move only their y by the strip's `y_min`. The middle is half the sum of corners 0 and 2, and it may end in .5; the middle that `minAreaRect` itself gives is not cut, and with it x often comes out one more. Draw the box with thickness 2, and a filled dot of radius 5 at the middle, its place cut to whole numbers, in the color of the line.
3. Add the x of that middle, times the strip's weight, to a sum.
4. Cut the sum to a whole number. If it is not 0, there is an entry with x = that number and y = H - 50.

If two line colors are chosen, both add to one sum. The entry then names the last one of the list, whether that color was seen or not. A strip where no line is seen adds nothing, so x is too small when the line misses a strip. And x is not moved by a strip's `x_min`, so strips must begin at column 0.

The weights travel as 32-bit floats (`scale` in `interfaces/msg/ROI`). There 0.1, 0.2 and 0.7 add up to a hair less than 1, and the cut in step 4 then takes a whole pixel: a line exactly at x 320 is reported as 319. The original does the same. Weights such as 0.25, 0.25 and 0.5 have no such loss.

In the original the kind `line` works only after `/color_detect/set_line_roi`. If you want it from the start, take the strips from `roi.yaml` with the weights 0.1, 0.2 and 0.7, but move all three up by 80 rows: 250 to 280, 310 to 340 and 370 to 400. Do this once, in the program: leave `roi.yaml` as it is, and subtract 480 - H from its rows for each picture. Strips from `/color_detect/set_line_roi` are never moved. The moved strips then lie in the picture of 400 rows with the same distances and the same place above its lower edge as in one of 480. This is the choice of this spec, because the maker gives no strips for 400 rows. Unmoved, `roi_down` with the rows 450 to 480 lies below the picture, and `roi_center` half so. A strip or region without a single pixel makes `inRange` fail, which ends the original's thread; in yours count it as "nothing seen".

### When the colors change

A call of `/color_detect/set_param` replaces the list of colors, and the program remembers the kind of each color under its name. The change counts from the next picture, or in the middle of one. A color therefore has one kind. If a call names it twice, the last kind counts for both entries, and a line then counts twice in the sum. A name without limits or without a drawing color ends the original's thread. A repaired version should reply `success` true as the original does, because callers read it, but leave the name out and write an error to the log.

How this is known: Hiwonder's code on the examined robot, `color_detect_node.py` and `color_detect_node.launch.py`; not tried. The public copy lacks the argument `use_depth_cam`, and takes the list `Mono` only if `DEPTH_CAMERA_TYPE` is `usb_cam`; with any other name but `aurora` it has no list, and its picture thread ends at the first color.

## Answering a color: `color_recognition`

The first reader of the color finder answers with a movement: the arm makes one of three when the camera sees red, green or blue.

1. Wait for `/controller_manager/init_finish`, `/color_detect/set_param` and `/color_detect/set_circle_roi` (which is never called).
2. Ask the color finder for `red`, `green` and `blue`, each of the kind `circle`. Take the stance and the first arm pose. Offer `init_finish`.
3. On each message of `/color_detect/color_info`, remember the color of the first entry if its radius is above 10 pixels; otherwise remember none.
4. On each picture of `/color_detect/image_result`, add 1 to a counter if the remembered color is red, green or blue and no movement is running. Another color, which a second caller of the finder may have chosen, is not counted, so it brings neither beep nor movement. When the counter passes 30, set it to 0 and start the movement for the color remembered now. Show the picture in the window `image`.
5. For a movement, publish a beep on `/ros_robot_controller/set_buzzer` (`freq` 2500, `on_time` 0.1, `off_time` 0.5, `repeat` 1). Then send one servo to three places, each in 0.5 s and followed by a wait of 0.5 s: for red servo 22 to 200, 100 and 150; for green servo 19 to 400, 600 and 500; for blue servo 23 to 400, 600 and 500.

The movement runs in a second thread, which looks every 0.01 s whether there is something to do. The window goes on showing pictures meanwhile, but they are not counted. The counter is not set back when the color goes away, so the 31 pictures need not follow each other, nor show one color. The service `/color_recognition/start` asks the color finder for the three colors once more. Keys q and Esc in the window, and Ctrl+C, are meant to end the program. In a rebuild shut ROS down there; the original [fails to](#what-a-rebuild-should-not-copy).

How this is known: Hiwonder's code, `color_recognition_node.py`; not tried.

## Naming the place of a color: `color_position`

This program moves nothing after its start; it tells where the area of one color is. It starts like `color_recognition`, but with the one color of the parameter `color` and the second arm pose. Its service `/color_position/start` asks for that color once more.

- On each message of `/color_detect/color_info`: if the first entry has a radius above 10, remember its (x, y) and write it to the log in green, for example `(x, y):(412, 233)` for an area at x 412, y 233; otherwise forget it. The first bracket is fixed text, the second holds the two numbers.
- On each picture: draw a filled dot of radius 5 in 0, 255, 255 (blue, green, red) at the place, if there is one, and show the window `image`.
- q or Esc, or Ctrl+C, end the program. The arm stays where it is.

One leftover shows only if another program makes the color finder look for other colors. The original counts pictures as `color_recognition` does, except that a picture without red, green or blue sets the counter back to 0. After 31 such pictures in a row it takes the color seen last as its own, and `/color_position/start` then asks for that one. Leave this out, so that `start` always asks for the color of the parameter.

How this is known: Hiwonder's code on the examined robot, `color_position.py`; not tried. The public copy also writes the coordinates beside the dot.

## Following a color with the arm: `color_track`

This is the program followed under [How it works](#how-it-works): the arm keeps a colored object in the middle of the picture. It opens no window itself, and it does not move the legs.

The program remembers two numbers: Y, the count of servo 19, at first 500; and Z, the height of the gripper in meters, at first 0.30. The distance ahead is fixed: X = 0.05186 + 0.115 = 0.16686 m, the sum of `link3` and `tool_link` of the [arm calculation](manipulator-kinematics-program.md). At the start:

1. Wait for `/controller_manager/init_finish`, `/arm_kinematics/init_finish`, `/color_detect/set_param` and `/arm_kinematics/set_pose_target`.
2. Take the middle pose: ask `/arm_kinematics/set_pose_target` for the place (X, 0, Z) with pitch 0, pitch range -180 to 180, resolution 1.0, duration 1.0. If the reply has positions, send in 1.5 s servo 24 to 500, servo 23 to 500, and servos 22, 21, 20, 19 to entries 3, 2, 1, 0 of `pulse`, and wait 1.8 s. Without positions send nothing and do not wait.
3. If the parameter `start` is true, follow at once, with the color `red` and the kind `circle`.
4. Start the thread below, then offer `init_finish`.

Remember the first entry of each message of `/color_detect/color_info` if its radius is above 10; otherwise forget it. The thread runs the following without end. If there is nothing to follow, it waits 0.01 s and looks again.

1. Y = Y + PID_y(x), with the wanted value W / 2 and the gains 0.030, 0.0001, 0.000001. Keep Y within 200 to 800. W and H are the fields `width` and `height` of the entry.
2. Z = Z + PID_z(y), with the wanted value H / 2 (row 200 with the robot's camera) and the gains 0.00002, 0, 0.000001. Keep Z within 0.30 to 0.37.
3. Ask for the place (X, 0, Z) as in the start.
4. Wait until 0.02 s have passed since step 1.
5. With positions in the reply send in 0.02 s: servo 24 to 500, 23 to 500, 22, 21 and 20 as above, and 19 to Y cut to a whole number. Without, send servo 19 alone.

PID stands for [`sdk.pid`](maker-libraries.md#controller-sdkpid), a controller that answers an error with a correction; its three gains weigh the error, its sum over time and its change. The part for the sum never adds more than 0.002 counts, so in effect each round moves servo 19 by 0.03 counts for each pixel. The thread does not wait for a new picture, so it works on the same place several times. The speed of the arm therefore depends on how fast the arm calculation answers. Above 0.355 m the wrist cannot be reached with a level gripper, because the arm's two links add up to 0.16 m above a base of 0.195 m. There the calculation finds the nearest pitch that works, and the gripper points up by as much as 7 degrees at 0.37 m.

Two services steer the program. `/color_track/set_color` asks the color finder for another color, and `/color_track/start` lets the arm follow; if an object is already seen, the arm moves at once. The third, `/color_track/stop`, [ends the original](#what-a-rebuild-should-not-copy). In a rebuild it should only end the following, leave the arm where it is, and answer `success` true with the `message` `stop`, as the original meant to. `start` should take the following up again. Y, Z and the inner values of both PIDs stay when the object is lost, when another color is chosen, and between `stop` and `start`; nothing is ever cleared. On Ctrl+C the thread ends. The arm then goes once more through step 2 of the start with the last Z, so in 1.5 s and with servo 19 as the calculation gives it. After the 1.8 s ROS is shut down.

How this is known: Hiwonder's code, `color_track_node.py` and `transform.py`; not tried. The program is the same in the public code. The remark on 0.355 m was worked out (inferred).

## The tag finder: `apriltag_recognition`

The second finder does for printed tags what the first does for colors. A printed tag is a black square with a pattern that stands for a number. The program finds tags of the family `tag36h11`, and its node is called `/apriltag_detect`. It uses the detector with that module's own defaults: one thread, one wrong bit allowed, thinning 2.0, no blur, edges refined.

You make the detector once, with `apriltag.apriltag("tag36h11")`: the class has the same name as the module. Its method `detect(gray)` takes a two-dimensional picture of 8-bit numbers and returns a tuple with one dictionary for each tag, or an empty tuple.

To work out a distance it needs the lens values of the camera. Until the camera sends them it holds these: focal lengths 619.063979 and 613.745352, middle 302.560920 and 237.714934 pixels, distortion 0.103085, -0.175586, -0.001190, -0.007046, 0. Each message of `/depth_cam/rgb/camera_info` replaces them with its fields `k` and `d`. For each picture (as `rgb8`, W x H):

1. Turn it gray and shrink it to half its size with OpenCV's default method. Run the detector.
2. For each tag take the fields `id`, `center` and `lb-rb-rt-lt`, the corners lower left, lower right, upper right, upper left. Scale all points back to the full picture and keep their fractions; the next steps use them so. Draw a filled dot of radius 2 in 0, 255, 255 (red, green, blue) on each corner, its place cut to whole numbers.
3. Work out the tag's place with `cv2.solvePnP` and its default method. The five points of the tag are (-1, -1, 0), (1, -1, 0), (-1, 1, 0), (1, 1, 0) and (0, 0, 0), for lower left, lower right, upper left, upper right and center. So the unit of length is half the tag's edge.
4. Write `id` and the number, for example `id1`, in `FONT_HERSHEY_SIMPLEX`, scale 0.6, thickness 2, color 255, 255, 0. With w x h the size of the text and (cx, cy) the center, it stands at x = cx - w / 2, y = cy + h + 25, cut to whole numbers.
5. Add an entry: the number; x and y of the **text**; the x of the lower right corner less that of the lower left; the third part of the shift from step 3. The last two are cut to whole numbers.
6. Draw a filled disk of radius 0.3 on the tag in 255, 255, 0: 360 points, one for each degree, projected into the picture and cut to whole numbers. From the center draw three axes of length 1.5 with thickness 3: x 255, 0, 0; y 0, 255, 0; z 0, 0, 255.
7. Publish the list, also when it is empty, and then the picture as `rgb8`. If a step fails, the error is written to the log as an error. The picture is then published without a list, with what was drawn before the error.

Keep the size of the picture and the width of the tag in two variables. The original uses one, so [a second tag is misplaced](#what-a-rebuild-should-not-copy). The place of the text instead of the center is an oddity to keep, because `apriltag_track` steers by it. The example `intelligent_pick`, one of the [programs that carry objects](example-programs-transport.md), reads only the number.

How this is known: Hiwonder's code, `apriltag_recognition.py`, the same in public; the defaults of the detector from the public source of its Python module ([AprilTag library](../overview/references.md#aprilrobotics-apriltag-source) section "apriltag_pywrap.c"); not tried.

## Naming the place of a tag: `apriltag_position`

This is the counterpart of `color_position`: it writes where a tag is. At its start it takes the stance and the first arm pose at once, without waiting for the servo program. In a fresh start the pose may therefore be lost, so wait for `/controller_manager/init_finish` in yours. On each message of `/apriltag_detect/apriltag_info` it remembers the first entry. On each picture of `/apriltag_detect/image_result` it shows the window `image`. If a tag was in the last message, it first writes `ID: 1, X: 305.00, Y: 279.00, W: 80.00` to the log, with two decimals, as information and without the green color. A tag with the number 0 is never written, because the program takes 0 for nothing. Ctrl+C ends the program; there is no key.

How this is known: Hiwonder's code, `apriltag_position.py`; not tried.

## Walking after a tag: `apriltag_track`

Here the place of a tag becomes a walk: the robot turns until the tag's text is near the middle of the picture, and walks until the tag is at a fixed distance.

HAZARD: This program sends a velocity for every picture, a zero too, and by the walking code even a zero keeps the legs stepping. Use it on free floor, away from edges, and have the stop ready: a `Traveling` message with `gait` 0 and `time` 1.0. End the program before you send the stop, because the next velocity makes the robot walk again. (Known by: Hiwonder's code; not tried.)

The node is named `/object_tracking`, like a program of the package `app`, and its `~/init_finish` has the same full name `/object_tracking/init_finish` as that program's. So the two must not run together. After the wait for `/controller_manager/init_finish` the program takes the stance and the first arm pose, and starts its thread. It remembers x, d and the number of the first entry of each tag message, or 0, 0 and nothing if the list is empty.

For each picture of `/apriltag_detect/image_result` the thread sends one `geometry_msgs/msg/Twist` on `/controller/cmd_vel`. If the number is that of `target_tag`, and neither d nor x is 0, it works out two speeds. Each comes from an error e and a PID whose wanted value is 0:

| Speed | Error e | 0, and the PID is cleared, if | Otherwise | Gains |
|---|---|---|---|---|
| ahead, `linear.x` in m/s | d - 15 | e is within -1 to 1 | -3 x P1, where P1 is the PID's answer to e, limited to -0.01 to 0.01 | 0.002, 0, 0 |
| turn, `angular.z` in rad/s | x - 320 | e is within -20 to 20 | 0.2 x P2, where P2 is the PID's answer to e, limited to -1 to 1 | 0.005, 0, 0.000001 |

The robot therefore walks at up to 0.03 m/s and turns at up to 0.2 rad/s, and rests at 14 to 16 half edges from the tag. In all other cases the thread sends zeros and clears both PIDs. Any key in the window `image` ends the loop. The program sends one more zero and shuts ROS down. That does not stop the legs. On Ctrl+C the original sends nothing at all. In a rebuild send `gait` 0 in both cases, after the thread has sent its last velocity, and [take Ctrl+C over](#how-ctrlc-is-taken) for it.

The service `~/set_target_tag` never worked, and nothing calls it. Its type `SetPoint` has three numbers and no place for a tag number. In a rebuild take `data.x`, cut to a whole number, or give the service a better type; no original program can tell.

How this is known: Hiwonder's code, `apriltag_track.py`, the same in public; not tried. The maker's manual shows the robot stepping on the spot while no tag is seen ([chapter 6](../overview/references.md#maker-manual-chapter-6) section 6.8).

## A model on a tag: `ar`

This program moves nothing. It draws a model into the picture that seems to stand on a printed tag. It reads the camera itself, and uses the detector and the five points of the tag finder, but on the picture in full size. It begins with the same lens values as the tag finder and replaces them in the same way with each message of `/depth_cam/rgb/camera_info`. Without that the model would stand beside the tag, because the first values belong to a picture of 480 rows.

At the start it loads the model named by `model` from the folder `3d_model` beside the program, unless the name is `rectangle`. It reads the file `<name>.obj` with [`obj_loader`](maker-libraries-picture-helpers.md#reading-a-3-d-model-obj_loader) and `swapyz=True`, and takes the faces in reverse order. Then it changes the corners of each face by this table:

| Model | Scale | Then | Color |
|---|---|---|---|
| `bicycle` | 50 | subtract 670 from x and 350 from y; turn by 180 degrees about z | from the file |
| `fox` | 4 | turn by -90 degrees about z | from the file |
| `chair` | 400 | turn by -90 degrees about z | from the file |
| `cow` | 0.4 | nothing | 0, 255, 255 |
| `wolf` | 0.6 | nothing | 255, 255, 0 |

The turns are right-handed, as `scipy` counts them: -90 degrees takes a point (x, y) to (y, -x). The scaled numbers, divided by 100, are in half edges of the tag. A color from the file is that of the face's first corner: the last three of its six numbers, times 255, as red, green, blue. The products keep their fractions; OpenCV rounds them to the nearest whole number. For each picture (as `rgb8`) and each tag:

1. Draw dots on the corners as the tag finder does, and work out turn and shift with `solvePnP`.
2. Project the corners of each face with `projectPoints`, cut them to whole numbers and fill the face with `fillConvexPoly`. The faces are drawn in the order of the list; nothing sorts them by depth.
3. For `rectangle`, draw a box instead, with corners at -1 and 1 and height 2: the base filled in 0, 255, 0, the four upright edges in 255, 0, 0, the outline of the top in 0, 0, 255, lines of thickness 3.
4. After the last tag show the window `result` and publish `~/image_result`. If a step fails, the error is written to the log as information, and the picture is shown and published with what was drawn before it.

### The model files

Five of the six models need a file; only `rectangle` works without. The files are data that you download, like the files of the tracker in `kcf`; they are not part of this spec, and fetching them does not mean reading the maker's programs. They lie in [Hiwonder's code](../overview/references.md#maker-code), folder `src/example/example/opencv_example/include/3d_model`, at the commit that the reference names. The repository's license is MIT. The files name no author; `cow.obj` and `wolf.obj` only say that CINEMA 4D wrote them. Copy them into the folder `3d_model` beside your program, and compare them with these sums:

| File | Bytes | SHA-256 of the public file |
|---|---|---|
| `bicycle.obj` | 74926 | bf9cc3eb5504f0cc79d99c1fa1724b29a1d5f44151a6f417a68ad2fa965317b1 |
| `fox.obj` | 55541 | 710ae3c5fb837002bbef7f90c6238a6eb072b177a6304af628236a85add4976b |
| `chair.obj` | 136793 | a868c03ba71a3d83775bdf696e118c2c93b87e4422b25ed06764f382296fb444 |
| `cow.obj` | 73379 | 2cd62666d585060d8e39a20ca7dc56d3c2e5c2b0a45af6a208b85bc26a47c37a |
| `wolf.obj` | 201102 | 690660042ea6c83aabd716b169eb152768ef4afedba9cff79d86361f826a2792 |

On the examined robot the first three have Windows line ends and therefore other sums; the numbers in them are the same. The folder also holds `rat.obj`, `pirate-ship-fat.obj` and a picture, `model.jpg`, which nothing uses: the program has no scale for the two models. Until you have the files, start `ar` with `model:=rectangle`, because the default `bicycle` ends the program at once when its file is missing. No other program depends on the shapes, so models of your own serve as well. If you make your own files, these are the sizes to reach, in half edges after all steps (x to the right on the tag, y up on it, z out of it):

| Model | Points, triangles | x | y | z |
|---|---|---|---|---|
| `bicycle` | 432, 772 | -2.96 to 3.31 | -0.65 to 0.32 | -0.01 to 3.26 |
| `fox` | 290, 576 | -3.52 to 2.66 | -0.50 to 0.50 | 0 to 3.16 |
| `chair` | 720, 1292 | -1.19 to 1.14 | -0.90 to 0.89 | 0 to 3.35 |
| `cow` | 362, 720 | -1.88 to 3.94 | -0.88 to 0.87 | 0.02 to 3.63 |
| `wolf` | 1335, 1784 | -2.69 to 3.42 | -0.79 to 0.81 | 0.03 to 3.59 |

How this is known: Hiwonder's code, `ar.py`, the same in public; the sizes were worked out from the public model files; the sums of the robot's files are in `evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt`. Not tried on the robot.

## Turning after a chosen object: `kcf`

The last program needs neither a color nor a tag. You draw a box around an object in the picture, a tracker follows it, and the robot turns on the spot after it. It never walks toward the object. In spite of the program's name the robot's copy uses OpenCV's Nano tracker, `cv2.TrackerNano_create`, a trained network in two files: `nanotrack_backbone_sim.onnx` (backbone) and `nanotrack_head_sim.onnx` (neck and head). They lie in `/home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples/resources/models`. Put their two paths into the fields `backbone` and `neckhead` of a `cv2.TrackerNano_Params()`, and hand that to the create function. A new tracker is made for each box.

After the wait for `/controller_manager/init_finish` it takes the stance and the first arm pose. Before s is pressed for the first time it sends no velocity. For each camera picture (as `bgr8`, full size):

1. If s was pressed and nothing is being followed, let the user draw a box with `cv2.selectROI` in the window `result`, without the cross in the box (third argument false); the space bar or Enter confirms. The program stands still while it waits. A box with a width and a height starts the tracker on this picture; without one the question comes again with the next picture. Go on with step 3: the tracker is first asked with the next picture, so the first velocity leaves then.
2. If something is being followed, ask the tracker for the new box. Cut its x, y, width and height to whole numbers, draw it in 255, 255, 0 (blue, green, red) with thickness 2, and send the turn that follows from it.
3. Show the picture. If s is pressed, send `Traveling` with `gait` -2, `time` 1.0, which stops the legs, forget the object and ask for a box from the next picture on.

The turn follows from the middle of the box, cx = x + width / 2, which may end in .5. With P = 0.05 (W / 2 - cx), limited to -10 to 10, send on `/controller/cmd_vel` a turn of `angular.z` = 0.03 P rad/s and nothing else. That is 0.0015 rad/s for each pixel, at most 0.3. If P is exactly 0, or the tracker reports a loss, send zeros.

The Nano tracker never reports a loss, so [the original turns on](#the-example-kcf-goes-on-turning-when-its-object-has-left-the-picture) after whatever the box has slid to. In a rebuild ask `getTrackingScore()` after each `update`. The score is not the plain confidence p of the network, a number from 0 to 1. OpenCV mixes it with a bonus for places near the last one: for an object that has not moved, the score is about 0.545 p + 0.45. So even an empty picture gives about 0.45, and a limit such as 0.2 never acts. Begin with a limit of 0.6, which is p of about 0.3, and set it by watching the score with and without the object (this spec's choice, not tried). When the score falls below the limit, send `Traveling` with `gait` -2 and `time` 1.0 once, because zeros would keep the legs stepping. Then send no velocity until the score is above the limit again.

There is no key that ends the program. Ctrl+C sends `gait` -2 once more and ends it after the next picture. If something is being followed, that picture can still send a velocity after the stop, and the legs would step again (inferred). So in a rebuild send the stop last, after the loop has ended. If no picture comes any more, the original waits for one without end; give yours a limit of 1 s.

How this is known: Hiwonder's code on the examined robot, `kcf.py`; not tried. The score was read in [OpenCV](../overview/references.md#opencv-source) section "modules/video/src/tracking/tracker_nano.cpp" (weight of the bonus 0.455, its peak 0.989); version 4.12.0 has the same lines. The public copy uses the method KCF with a threshold of 0.2 and needs no files; that threshold belongs to KCF and says nothing about this score.

## The stand-alone color demonstration

One more file lies beside the nine programs. `color_detect_demo.py` is started with `python3`, not by a command, and nothing uses it, so a rebuild can leave it out. It shows the name of the color that it sees. It takes the camera picture, shrinks it to 320 x 240 (nearest pixel), blurs it (3 x 3, sigma 3), turns it into CIELAB, and searches the whole picture for red, green and blue with the limits of the list `Stereo` and the same erosion and dilation as the color finder. The outlines are taken with `CHAIN_APPROX_NONE`. The largest outline counts if its area is above 200 in the small picture.

The program writes the color's name (`Color: red`, or `None`) into the lower left corner and draws a circle around the area. A name is shown only after three results. The program collects the numbers 1, 2, 3 of red, green, blue; after each third result it takes their average, rounds it to the nearest whole number, shows that color and begins a new collection. So red and blue in turn can come out as green. A picture without such an area shows `None` at once, but it does not clear the collection. The circle always has the color found in this picture, while the text has the color it names. q or Esc ends it. The node is `/color_detect_node`, the subscription `/depth_cam/rgb/image_raw` with queue 1, the window `image`. Text and circle are drawn into the full picture, with place and radius scaled back to it: x and the radius by W / 320, y by H / 240, all three cut to whole numbers. The text begins at (10, H - 10) in `FONT_HERSHEY_SIMPLEX`, scale 0.65, thickness 2; the circle has thickness 2. The program has colors of its own for this, in blue, green, red: red 0, 0, 255; green 0, 255, 0; blue 255, 0, 0. `None` is black.

How this is known: Hiwonder's code, `color_detect_demo.py`; not tried.

## Constants

These numbers decide how soon, how fast and on how small an object the programs react. All come from Hiwonder's code and stand in the sections above; here they are in one place.

| What | Value |
|---|---|
| Smallest radius that counts as an object, all color examples | above 10 pixels |
| Pictures before `color_recognition` acts | 31 |
| Shortest time for one picture in `color_detect` | 0.03 s |
| `color_track`: gains of the turn; of the height | 0.030, 0.0001, 0.000001; 0.00002, 0, 0.000001 |
| `color_track`: limits of servo 19; of the height; shortest round | 200 to 800; 0.30 to 0.37 m; 0.02 s |
| `apriltag_track`: wanted x; wanted distance | 320 pixels; 15 half edges |
| `apriltag_track`: no turn within; no walk within | 20 pixels; 1 half edge |
| `apriltag_track`: fastest walk; fastest turn | 0.03 m/s; 0.2 rad/s |
| `kcf`: turn for each pixel; fastest turn | 0.0015 rad/s; 0.3 rad/s |

## Check your copy

The tests stand on [a page of their own](example-programs-camera-pictures-tests.md): pictures for the two finders with the areas and tags that must be reported, and places for the followers with the velocities and servo counts that must be sent. None of them needs a robot that stands. Test the two finders first, because the other programs rest on them.

## What a rebuild should not copy

These are the faults of the original. Repair the first before all others, because it ends the color finder, on which the color examples depend, while the caller may still read success. A rebuild may also leave out the imports of `app.common` in `ar` and `apriltag_track`, which nothing uses.

<!-- BEGIN GENERATED problems page=rebuild/example-programs-camera-pictures.md -->
### The color finder stops working after some calls

- **Affects:** `/color_detect/set_param`, `/color_detect/stop`
- **What you see:** After some calls no more pictures and results come, and the reply has said success or never came.
- **Why:** A color name without limits in lab_config.yaml, or yellow, which has limits but no drawing color, raises an error in the thread that works on the pictures. So does the kind line before /color_detect/set_line_roi was called, and after it if one of the strips holds no pixel, as roi_down of the settings file with the camera's 400 rows. The service stop calls a function that ROS 2 does not have, which ends the whole program.
- **What to do:** Use red, green, blue, black and white only; set the strips, all above row 400, before the kind line; end the program instead of calling stop.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/opencv_example/include/color_detect_node.py (inside the container); robot:/home/ubuntu/ros2_ws/src/example/config/roi.yaml (inside the container); [ros2-rclpy-source](../overview/references.md#ros2-rclpy-source) rclpy/rclpy/node.py, function get_parameters_by_prefix; [ros2-rclpy-source](../overview/references.md#ros2-rclpy-source) rclpy/rclpy/subscription.py, class Subscription

### The example color_recognition does not end when asked

- **Affects:** `color_recognition`
- **What you see:** After q or Esc the window stands still but the program goes on; after Ctrl+C it ends only when the launch program ends it by force.
- **Why:** At its end the program asks its walking object for a stored motion, a function that object does not have; the error comes before ROS is shut down.
- **What to do:** End the launch with Ctrl+C and wait. In a rebuild leave the call out.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/opencv_example/include/color_recognition_node.py (inside the container); [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/step_controller.py, class StepController

### The stop service of the example color_track ends the program

- **Affects:** `/color_track/stop`
- **What you see:** The arm stops, but the call gets no reply and the program ends with an error.
- **Why:** The service hands one argument too few to its own function for requests and uses a message type as if it were a service.
- **What to do:** Call `/color_track/set_color` with a color that is not in the picture, or end the program.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/color_track/color_track_node.py (inside the container)

### The tag to follow cannot be changed while the program runs

- **Affects:** `/object_tracking/set_target_tag` of the example apriltag_track
- **What you see:** After the call the robot follows no tag any more and, by the walking code, steps on the spot; the reply says success.
- **Why:** The program stores the whole request in place of a number, so no tag number is equal to it.
- **What to do:** Start the launch file again with target_tag.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/opencv_example/include/apriltag_track.py (inside the container)

### With two printed tags in the picture the second is misplaced

- **Affects:** `/apriltag_detect/apriltag_info`
- **What you see:** Place, width and distance of the second and later tags are a few percent wrong; if the tag before it is turned by about 90 degrees, no result at all is published for the picture.
- **Why:** The program keeps the width of the tag just found under the name of the width of the picture and scales the next tag with it.
- **What to do:** Show one tag at a time. In a rebuild keep the two widths apart.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/opencv_example/include/apriltag_recognition.py (inside the container)

### The example kcf goes on turning when its object has left the picture

- **Affects:** `kcf`
- **What you see:** The box stays in the picture on something else, and the robot turns after it.
- **Why:** OpenCV's Nano tracker always answers that it still follows; how sure it is can be asked for, but the program does not ask.
- **What to do:** Watch the window; press s to stop and choose again. In a rebuild ask getTrackingScore() and stop the legs when it is low; it never falls below about 0.45, so the limit must lie above that.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/opencv_example/include/kcf.py (inside the container); [opencv-source](../overview/references.md#opencv-source) modules/video/src/tracking/tracker_nano.cpp, function update
<!-- END GENERATED -->

## What it must copy to stay compatible

Other programs build on the two finders, so these points must stay as they are, even where they look odd:

- The node names `/color_detect` and `/apriltag_detect`, and all names and types under [interfaces](#interfaces). Other examples wait for them.
- The order of the entries in `/color_detect/color_info`, because every reader takes the first one.
- x and y of a tag as the place of its text, and its distance in half edges cut to a whole number.
- The empty list for a picture without a result: the readers forget their object only then.

**Next:** [the depth camera examples](example-programs-depth-and-detection.md), which add the distance to the picture, or [the examples that carry objects](example-programs-transport.md), one of which reads the tag finder.

## Open questions

The programs were read and not run. What is open is the unit of a tag's distance on real tags, and how large and how quick the movements are. So do not rely on the distance at which `apriltag_track` rests, or on the speed of the arm, before you have measured them.

<!-- BEGIN GENERATED unknowns files=data/api/topics.yaml,data/api/services.yaml,data/api/parameters.yaml,data/api/message-fields.yaml where=page:rebuild/example-programs-camera-pictures.md -->
_No value in the records entered so far is marked unknown._
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The tag finder:** measure the black square of the maker's printed tags with a ruler, hold tag 1 at 300, 400 and 500 mm before the lens, and enter d. It settles the unit of d.
- TODO(robot-on): **`color_track`:** on a stand, with the arm free, record `/servo_controller` for 10 s while a red block stands 100 pixels beside the middle, and enter the rounds per second and whether the arm turns toward the block.
- TODO(robot-on): **`apriltag_track`:** on a stand, start it without a tag in view and enter whether the legs step, and what the legs do after Ctrl+C.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/driver/controller/controller/step_controller.py, class StepController
- [Hiwonder's manual, chapter 6](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/6_ROS+OpenCV_Course.html) ([details](../overview/references.md#maker-manual-chapter-6)): section 6.8
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source))
  - rclpy/rclpy/node.py, function get_parameters_by_prefix
  - rclpy/rclpy/subscription.py, class Subscription
- [OpenCV](https://github.com/opencv/opencv/tree/4.9.0) ([details](../overview/references.md#opencv-source))
  - section "modules/video/src/tracking/tracker_nano.cpp"
  - modules/video/src/tracking/tracker_nano.cpp, function update
- [AprilTag library](https://github.com/AprilRobotics/apriltag/tree/v3.4.2) ([details](../overview/references.md#aprilrobotics-apriltag-source)): section "apriltag_pywrap.c"

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
