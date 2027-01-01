<!--
title: "Example programs: object detection"
description: "How to write the programs that name things with a trained network -- the detector yolo_node, the demonstration for your own model, and waste sorting, with topics, constants, set-up mode and tests."
part: rebuild
status: draft
order: 84
group: Examples, voice and large models
-->
# Example programs: object detection

Object detection lets the robot name what its camera sees: a cup, a traffic sign, a printed waste card. Three programs of the maker's package `example` use it.
The detector `yolo_node` runs a trained network on the color picture and publishes names and boxes for other programs.
`garbage_classification` listens to it and lets the arm carry a block with a waste card to the place for its kind.
`yolo_detect_demo` stands alone and tries a network that you trained. Nothing on the robot starts these programs by itself.

Remember one consequence. The network gives only a number for each kind of thing, and the name comes from a separate list. If that list has the wrong order, the names are wrong and no error appears.

This page rests on the maker's code on the examined robot, read completely; none of these programs was run on the robot.
You write the three programs yourself. The libraries under them are ready-made, and the networks are on [software without source](software-without-source.md#detection-models): some can be downloaded, but those for waste cards and signs must be trained again.
Read first: [the package `example`](example-programs-body-and-vision.md#the-package), and on the page of the depth camera [what all programs share](example-programs-depth-and-detection.md#what-all-programs-share), because both hold here too.

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

The drawing shows the way from a picture to a moving arm. Only the left branch moves anything; the demonstration on the right ends in a window and two topics of its own.

```mermaid
flowchart TB
  F["model folder and list of class names"] --> Y
  C["camera program"] -->|"color picture"| Y["detector<br/>yolo_node"]
  C -->|"color picture"| D["demonstration<br/>yolo_detect_demo"]
  P["your own .pt model"] --> D
  Y -->|"names, boxes, picture"| G["waste sorting<br/>garbage_classification"]
  G -->|"start, stop"| Y
  G -->|"stored motions"| S["servo program"]
  S --> A["arm"]
```

## How it works

Follow one card with a banana peel. The card is on a block in front of the robot, and the arm holds the camera so that it looks down at it.
The camera program publishes each color picture on the topic `/depth_cam/rgb/image_raw`. A topic is a named channel that any program can listen to; a running program is called a node ([ROS 2 basics](../api/ros2-basics.md)).

The detector takes the picture, scales it to 320 pixels and runs the network. The answer is a box, a certainty between 0 and 1, and a class: the number of the kind of thing, here 0.
For waste cards it is a turned box, which can lie at an angle in the picture; the other models give straight boxes. The detector looks up class 0 in its list, finds `BananaPeel`, and publishes name and box on `/yolo/object_detect`.

The sorting program sees that the middle of the box lies in a small region of the picture. A stored grip reaches the block only there.
After four such pictures it beeps and switches the detector off through the service `/yolo/stop`; a service is a call that one program makes to another.
Then it plays three stored motions, which are files with servo positions: grip, put down at the place for food waste, go back to the start. At last it switches the detector on again with `/yolo/start`.

This has three consequences:

- The place of the block is not measured. If the middle of the box is outside the region, nothing happens.
- Nobody checks whether the gripper holds the block.
- The detector must be told to start. Without that call it only passes the camera pictures on.

How this is known: Hiwonder's code, `yolo_node.py` and `garbage_classification.py`.

## What you need

Before you write the programs, have these ready. The [section on the package](example-programs-body-and-vision.md#the-package) says how `example` is built and installed.

| What | Where it comes from | Used by |
|---|---|---|
| Ultralytics 8.4.10, OpenVINO 2025.4.1, PyTorch 2.2.1, OpenCV 4.12.0 and `cv_bridge`, in the container | public software, versions as on the examined robot | the programs |
| the model folders | [detection models](software-without-source.md#detection-models) | `yolo_node` |
| a `.pt` file, which is a model in the format of PyTorch, in `/home/ubuntu/third_party_ros2/yolo` | your own training | `yolo_detect_demo` |
| the stored motions `garbage_pick`, `garbage_pick_init`, `garbage_pick_debug`, `place_food_waste`, `place_hazardous_waste`, `place_recyclable_waste` and `place_residual_waste` | [picking and placing](stored-motion-files.md#picking-and-placing) | `garbage_classification` |
| a desktop session for the windows | the computer | all; `yolo_node` alone can work without one |

Ultralytics is the library that loads and runs the networks. As shipped, the container [cannot use the graphics processor](../software/container.md#no-graphics-processor-as-shipped), so the detector runs its models with OpenVINO on the main processor.

How this is known: Hiwonder's code (`setup.py`); versions from `evidence/2026-12-29-computer-and-container/container-python.txt`.

## Commands and launch files

Each program is a console command of the package and a node with a fixed name. The node name matters, because it stands in front of every topic and service of the program.

| Command | Module, below `example.` | Node name |
|---|---|---|
| `yolo_node` | `yolo_detect.yolo_node` | `/yolo` |
| `yolo_detect_demo` | `yolo_detect.yolo_detect_demo` | `/yolo_node`; `/yolo_detect_demo` from its launch file |
| `garbage_classification` | `garbage_classification.garbage_classification` | `/garbage_classification` |

A launch file starts a program together with what it needs and gives it its settings. All three also start the camera, and that of waste sorting starts the controllers too: the programs that drive servos, arm and legs.
These are the arguments that you can give on the command line:

| Launch file | Arguments and defaults |
|---|---|
| `yolo_detect.launch.py` | `camera_topic` `/depth_cam/rgb/image_raw`, `model_name` yolo26n, `conf` 0.8, `model_size` 320 |
| `yolo_detect_demo.launch.py` | `conf` 0.5, `model_name` yolo26n, `model_size` 320 |
| `garbage_classification.launch.py` | `start` true, `debug` false, `broadcast` false, `enable_display` false, `yolo` yolov8 |

All three depend on the environment variable `need_compile`, which [chooses where other packages are taken from](example-programs-body-and-vision.md#launch-files). The launch files of the two detectors take a missing variable for `False`; that of waste sorting ends with an error without it.

### What `yolo_detect.launch.py` passes on

This launch file chooses the list of class names and the kind of box from the model's name, so that you give only one argument:

| The model's name holds | Class names | Kind of box (`task`) |
|---|---|---|
| `traffic` | the six sign names | `detect`, straight |
| `garbage` | the twelve waste names | `obb`, turned |
| neither | the 80 names of COCO, a public collection of pictures of everyday things | `detect`, straight |

All three lists stand, in order, with the [detection models](software-without-source.md#detection-models).

It passes `classes`, `model`, `conf`, `task`, `display` true, `image_topic` and `model_size`. It does **not** pass `start`, so the detector [begins switched off](../api/maker-applications.md#the-object-detection-example-shows-nothing-until-it-is-switched-on) and no window opens until somebody calls `/yolo/start`.

Not every model exists for every size. `yolo26n` and the four models of the maker are there for 320 and 640, but `yolov11n` only for 640, so it needs `model_size:=640`. With the default the detector ends with an error, because the folder is missing.

### What the other two pass on

`yolo_detect_demo.launch.py` passes `start` true, `image_topic` `/depth_cam/rgb/image_raw`, `model_name`, `conf_threshold` (from `conf`) and `model_size`.

`garbage_classification.launch.py` starts the camera and the controllers first. Then come three more things, in this order and with these settings:

- `init_pose.launch.py`, which plays one stored motion, gets `action_name` `garbage_pick_init`.
- `yolo_node` gets the twelve waste names, `task` `obb`, `conf` 0.7, `model_size` 320 and `display` from `enable_display`. Its model is `best_garbage_11` if the argument `yolo` is `yolo11`, otherwise `best_garbage_26`.
- `garbage_classification` gets its [settings file](#the-region-where-a-block-can-be-gripped), `start`, `debug` and `broadcast`. The program does not use `broadcast`.

The order sets no waiting. `init_pose` and the program both play `garbage_pick_init` as soon as the servo program is ready, so the motion runs twice, possibly at the same time (inferred). Leave `init_pose` out of yours.

How this is known: Hiwonder's code (`setup.py` and the three launch files).

## Interfaces

Once the programs run, others reach them by the services and topics below. A rebuild must keep these names, because the waste program finds the detector only by them.

All services take and give `std_srvs/srv/Trigger`, a call without content that is answered with a success mark and a text. They switch the recognition on and off. A program that waits for the detector waits for `/yolo/start`, not for `init_finish`.

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,effect,reply,moves_robot where=page:rebuild/example-programs-object-detection.md -->
| Service | Effect | Reply | Moves the robot |
|---|---|---|---|
| /yolo/start | Begins to recognize objects and to publish them. | Always success, at once. The message is empty. | no |
| /yolo/stop | Ends the recognition; the node then passes the camera pictures on unchanged. | Always success, at once. The message is empty. | no |
| /yolo_detect_demo/start | Begins to recognize objects and to publish them. | Always success, at once. The message is start. | no |
| /yolo_detect_demo/stop | Ends the recognition; the node then passes the camera pictures on unchanged. | Always success, at once. The message is stop. | no |
| /garbage_classification/start | Calls /yolo/start, so that cards are recognized and gripped. | Success, after /yolo has answered; the message is start. | yes |
| /garbage_classification/stop | Calls /yolo/stop. A movement under way goes on to its end, and the program then switches the recognition on again. | Success, after /yolo has answered; the message is stop. | no |
| /yolo/init_finish | Does nothing; that it exists tells that the node has finished starting. | Always success. | no |
| /yolo_detect_demo/init_finish | Does nothing; that it exists tells that the node has finished starting. | Always success. | no |
| /garbage_classification/init_finish | Does nothing; that it exists tells that the node has finished starting. | Always success. | no |

- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

`/garbage_classification/start` leads to movements of the arm. So does `/yolo/start` while the waste program runs, because that is all the first one calls. The `stop` of the waste program is no emergency stop: a grip under way goes on to its end.

The two detectors publish the same two topics, each under its own node name. All publishers of the three programs have the queue 1, and `garbage_classification` listens to both topics with the queue 1:

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,type,meaning where=page:rebuild/example-programs-object-detection.md -->
| Topic | Type | Meaning |
|---|---|---|
| /yolo/object_detect | interfaces/msg/ObjectsInfo | The objects recognized in one picture; an empty list if there are none. |
| /yolo/object_image | sensor_msgs/msg/Image | The camera picture, bgr8, with boxes, names and rate drawn in; unchanged while the recognition is off. |
| /yolo_detect_demo/object_detect | interfaces/msg/ObjectsInfo | The objects recognized in one picture; an empty list if there are none. |
| /yolo_detect_demo/object_image | sensor_msgs/msg/Image | The camera picture, bgr8, with boxes, names and rate drawn in; unchanged while the recognition is off. |

- **/yolo/object_detect:** Nothing comes while the recognition is off.
- **/yolo/object_image:** The header is empty, its time too, so the picture cannot be paired with the camera's by time stamp.
- **/yolo_detect_demo/object_detect:** Here width and height are those of the whole picture, and a turned box is center x, center y, width, height: not as on /yolo/object_detect.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

### What the message says about one object

`ObjectsInfo` is a list with one `interfaces/msg/ObjectInfo` for each object, and it has no time stamp. The types are on [interface definitions](interface-definitions.md).
The two detectors fill the fields differently, so a program written for one misreads the turned boxes of the other. All numbers but the score are cut to whole ones.

| Field | `yolo_node`, straight box | `yolo_node`, turned box | `yolo_detect_demo` |
|---|---|---|---|
| `class_name` | the name of that number in `classes`, or the number as text if the list is too short | the same | the name in its own list, or `id_<number>` |
| `box` | left, top, right, bottom | center x, center y, center x, center y | straight: left, top, right, bottom; turned: center x, center y, width, height |
| `score` | certainty | certainty | certainty |
| `width`, `height` | right less left and bottom less top, subtracted with the fractions and then cut | of the box along its own sides | of the whole picture |
| `angle` | 0 | the turn in degrees | straight: 0; turned: the turn in degrees |

So the `width` of a straight box can be 1 less than the difference of the whole numbers in `box`.

The doubled center looks odd but has a use: a receiver that takes the middle of two corners still gets the right point.

Both detectors take the turn from Ultralytics as it is (the last number of `xywhr`), change it to degrees and cut the fraction off toward 0. It is the angle from the picture's level axis to the side that `width` gives, and it grows clockwise as you look at the picture. Three things follow for a program that turns a gripper by it:

- `width` is not always the longer side. Compare the two before you use the angle.
- A YOLO11 model gives -45 to 135 degrees.
- A YOLO26 model gives the raw number of the network, without a fixed range. The program does not bring it into one, so take it modulo 180 in yours.

How this is known: Hiwonder's code on the examined robot, `yolo_node.py`, `yolo_detect_demo.py` and `garbage_classification.py`; the sense and range of the angle from the source of [Ultralytics 8.4.10](../overview/references.md#ultralytics-source), the robot's version. No turned card was tried.

## Object detection: `yolo_node`

This is the detector that the waste program uses. Its launch file sets most of these parameters; the defaults hold if you start the program by hand.

| Name | Default | Meaning |
|---|---|---|
| `start` | false | recognize from the beginning |
| `conf` | 0.5 | lowest certainty, 0 to 1; the launch files set 0.8 and, for waste, 0.7 |
| `classes` | `['object']` | names by class number |
| `task` | `detect` | `detect` for straight boxes, `obb` for turned ones |
| `display` | false | open the window `yolo_detect_node` |
| `model` | `best_traffic_26` | model name; must hold `11` or `26`, otherwise the program ends with an error. With both, `26` counts |
| `image_topic` | `/depth_cam/rgb/image_raw` | picture to read, queue 10 |
| `model_size` | 320 | side of the network's input, 320 or 640 |

### At the start

1. Set the environment variable `OV_CPU_DISABLE_WEIGHTS_CACHE` to `1`. Load the folder of the model with Ultralytics' `YOLO(path, task=task)`. The path is fixed: the folder lies below `/home/ubuntu/ros2_ws/src/example/example/yolo_detect/models/` ([full rule](software-without-source.md#detection-models)). Do not look for it beside the program file, because the setup file does not install the models.
2. Offer the services and topics.

### For each picture

While switched off, the program publishes the picture unchanged on `~/object_image` and does nothing else; the window is not refreshed. (`~` stands for the node name, so this is `/yolo/object_image`.) While switched on, it takes these steps:

1. Run the model with `device` "CPU", `imgsz` = `model_size`, `conf`, and `iou` 0.45. The last number is the overlap from which two boxes count as one object.
2. Draw boxes, names and certainties into the picture with Ultralytics' own function `plot()`.
3. Make one `ObjectInfo` per box, in the order of the model, [filled as above](#what-the-message-says-about-one-object).
4. Publish `ObjectsInfo`, also when the list is empty.
5. Write `FPS: <n.n>` at (10, 30) in `FONT_HERSHEY_SIMPLEX`, scale 0.7, thickness 2, green. This is the rate in pictures per second: 0.1 of the new value plus 0.9 of the old, beginning from 0. The new value is 1 divided by the time that steps 1 to 4 took.
6. Show the picture if `display` is true. Esc in the window ends the work here, so the list of this picture has gone out but the picture has not.
7. Publish it on `~/object_image` as `bgr8`, which means one byte each for blue, green and red.

An error in one picture is logged, and the program goes on with the next one. `stop` is looked at only before step 1, so the picture in work still sends its list after `stop` has been answered.

Two properties of the output matter to a receiver. Every picture on `~/object_image` has an empty header, also the unchanged one: neither the time nor the frame of the camera picture is passed on.
And the names drawn come from the model, while the names published come from `classes`. For the waste models the two lists [differ in two places](../api/maker-applications.md#object-detection-calls-a-plate-a-plastic-bottle-and-a-plastic-bottle-a-plate), so the window can look right while the message is wrong.

How this is known: Hiwonder's code on the examined robot, `yolo_node.py`; that the two lists differ is in the models' own `metadata.yaml`.

## Trying your own model: `yolo_detect_demo`

When you have trained a model, this program shows what it recognizes, without the conversion to OpenVINO that `yolo_node` needs. It loads `/home/ubuntu/third_party_ros2/yolo/<model_name>.pt` and lets Ultralytics find out the kind of box.

The class names stand in the program itself. It picks a list by the model's name, and the first rule that fits counts:

| The model's name holds | Class names |
|---|---|
| `yolo` | the 80 COCO names |
| `best_garbage` | the waste names |
| `best_traffic` | the sign names |
| none of these | the list `CLASSES_NAMES_DEFAULT`, which is empty until you fill it in |

So do not put `yolo` into the name of your own model, because your things would then get COCO names.

The program has no default parameters, so all five that its launch file passes must be there. Otherwise it works like `yolo_node`, except for these points:

| Point | In `yolo_detect_demo` |
|---|---|
| Queue of the picture topic | 1 |
| Overlap limit (`iou`) | 0.5 |
| Processor | names no `device`, so Ultralytics chooses |
| Log | the library's own line for each picture stays on |
| Window | no parameter switches it off; named `yolo_detect_demo`. While the recognition is off, it is not refreshed either, and the unchanged picture goes out on `~/object_image` |
| Order | draws and shows the picture first, then publishes the list and the picture. When you press Esc, neither goes out for that picture |
| Colors of the boxes | its own drawing, thickness 2, text scale 0.5, in the [palette](maker-libraries.md#colors-and-drawing) by class number, asked in the order blue, green, red |
| Text at a straight box | `<name>:<certainty, two decimals>`, 10 pixels above the left upper corner |
| Text at a turned box | `<name> <angle>deg`, the angle as the whole number of the message, at the first corner of `xyxyxyxy` |
| Font | both texts in `FONT_HERSHEY_SIMPLEX`, thickness 2, in the color of the box |
| Rate | the same text `FPS: <n.n>` and the same average, but at (20, 40), the same font, scale 1.0, thickness 2, green; counts running the model and drawing the boxes, not publishing |

How this is known: Hiwonder's code on the examined robot, `yolo_detect_demo.py`.

## Waste sorting: `garbage_classification`

The third program turns the detector's names into movements. A block with a printed card must lie at one spot in front of the robot, because the grip is a stored motion that always goes to the same place.

**The arm moves as soon as the launch file runs**, before any card is seen: it plays `garbage_pick_init` on the legs and the arm. After that it moves whenever a card lies in the region, so keep hands away from it. The launch file also starts the servo and walking programs a second time if the robot's own still run.
Follow the steps for [starting a launch file by hand](../api/ros2-launch-files.md#starting-a-launch-file-by-hand) (not tried on the robot).

Besides the detector's two topics the program needs `/servo_controller`, to which it sends the servo positions, and `/ros_robot_controller/set_buzzer` for [the beep](example-programs-depth-and-detection.md#what-all-programs-share).

### The cards and the block

The arm does not lift the card alone but a block that carries it. The kit holds twelve cards of 40 x 40 mm, one for each class. Each is white and shows one colored drawing of the thing, with its name below in Chinese and English; some show the thing two or three times, for example three marker pens.

The kit list names no block for them, and their size is not known. The jaws close to the count 520, whatever lies between them. By the model of the gripper they are then about [40 mm apart](../hardware/mechanical.md#opening-of-the-gripper), as wide as a card (inferred), but the real gripper has not been measured.
So close your gripper to 520, measure the gap, and take a light block a few millimeters wider. The red block of the kit, 30 mm wide, may be too narrow.

How this is known: the size and look of the cards from [Hiwonder's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.1.2; the count from the [stored motion](stored-motion-files.md#picking) `garbage_pick`.

### The region where a block can be gripped

The settings file says where the spot is in the picture. `config/garbage_classification_roi.yaml` holds `roi`, under `/**` and `ros__parameters`, in pixels of the 640 x 400 picture. On the examined robot it is a square of 30 by 30 pixels:

| Key | `x_min` | `x_max` | `y_min` | `y_max` |
|---|---|---|---|---|
| Value | 367 | 397 | 211 | 241 |

[Set-up mode](#set-up-mode) measures these four numbers for your robot.

### At the start of waste sorting

1. Read the box `roi`. Offer the services. Listen on `/yolo/object_image` and `/yolo/object_detect`. Wait for `/yolo/start`, `/yolo/stop` and the servo program (`/controller_manager`).
2. Play `garbage_pick_init`: the robot takes its work stance and the arm looks down.
3. With `debug`, go through the first part of [set-up mode](#set-up-mode).
4. If `start` is true, call `/yolo/start`. Then start one thread for deciding and one for gripping.

### From a name to a grip

The program remembers one name with its center and counts pictures. It does so on two occasions.

**On each list of objects.** If the list is empty, forget name and center. Otherwise, for each object whose center (x is the first number of `box`, y the second) lies strictly inside the region, remember name and center; the last one wins. If objects are there but none lies inside, the old name **stays**, which is [a fault](#what-a-rebuild-should-not-copy).

**On each picture**, if nothing is being gripped: with a name, count one up; without one, set the count to 0. At the fourth picture in a row take the name over and begin to grip.

### The grip

The grip runs in its own thread, in these steps:

1. Wait 0.2 s.
2. Find the kind of waste in the table below, and forget the name.
3. Beep, and call `/yolo/stop`.
4. Play `garbage_pick`, then the motion of the kind, then `garbage_pick_init`.
5. Wait 0.5 s, let the pictures count again, and call `/yolo/start`.

A list that the detector was still working on can arrive after step 2 and bring the name of the gripped card back. The original does not forget it again before step 5. It stays until the next list, and while the detector is off its pictures count as well. Forget the name once more in step 5.

| Kind | Classes | Motion |
|---|---|---|
| `food_waste` | BananaPeel, BrokenBones, Ketchup | `place_food_waste` |
| `hazardous_waste` | Marker, OralLiquidBottle, StorageBattery | `place_hazardous_waste` |
| `recyclable_waste` | PlasticBottle, Toothbrush, Umbrella | `place_recyclable_waste` |
| `residual_waste` | Plate, CigaretteEnd, DisposableChopsticks | `place_residual_waste` |

The program does not use the angle of the card, so the block must lie straight.
A name of no kind, which only another model can give, is gripped too: the program leaves out the motion of the kind and goes back to the start with the block. Let yours leave such a block alone.

### Set-up mode

The numbers of the region belong to the examined robot, so another robot needs its own. With `debug:=true` the program looks where a card really lies in the picture and writes the region anew:

1. Use a wide region for the time being: x 30 to 610, y 30 to 450.
2. Play `garbage_pick_debug`, which shows with open gripper where the block must lie.
3. Wait 5 s. In this time the user puts the block there, with a stick or tongs and never with the fingers between the jaws, because the arm then moves by itself without a warning. In a rebuild wait for a key instead of the clock.
4. Play `garbage_pick_init`, wait 2 s, and go on with step 4 of the start.
5. Count the pictures with a name. Pictures without one do not set this count back, so eleven in all are enough.
6. At the eleventh, make the new region: center - 15 to center + 15 in both directions. Save it as `roi` to `config/garbage_classification_roi.yaml` of the package, the file that the launch file reads. Use it, and leave `debug`.

**Sorting begins at once** after the last step, so the arm grips the block that was just measured. The count for gripping is another one than that of step 5 and begins at 0. If the card stays in sight, the grip begins with the fourth picture after the eleventh.

### The window

The program always opens the window `image` with the picture of the detector. What it draws into it depends on the state:

| State | Drawn |
|---|---|
| waiting for a card | a yellow frame of thickness 2, 30 pixels outside the region, not at the region itself |
| during a grip | no frame |
| `debug`, and no name is known | nothing, also no frame of the wide region |
| `debug`, and a name is known | a red dot of radius 10 on the center, and a red square of thickness 2 from 45 pixels before to 45 after it. The region that would be saved goes to the log |

How this is known: Hiwonder's code on the examined robot, `garbage_classification.py` and `garbage_classification_roi.yaml`; the kinds also from
[Hiwonder's manual, chapter 7](../overview/references.md#maker-manual-chapter-7) page 28.

## Ending the programs

All three end their work in the same incomplete way. Esc in a window of the detectors, `q` or Esc in that of the waste program, or Ctrl+C, ends the work loop. The node itself stays alive without work until the launch program ends it. In yours, end the node too, in the way told under [end a program with a stop](app-programs-launch-files.md#end-a-program-with-a-stop), so that the last motion of the waste program can still be sent.

The waste program moves once more at its end: it plays `garbage_pick_init`.

How this is known: Hiwonder's code, the three programs.

## Where the maker's public code differs

If you compare your work with the maker's public repository, expect another edition of all three programs. Its launch files and the robot's do not mix.

| Program | On the examined robot | In the public code |
|---|---|---|
| `yolo_node` | OpenVINO; parameter `model`; the doubled center in `box` | TensorRT; parameter `engine` instead of `model`; for turned boxes the size in elements 3 and 4 of `box` |
| `yolo_detect_demo` | class names in the program | class names from the launch file |
| `garbage_classification` | grips at the fourth picture; saves the region at the eleventh | grips at the eleventh; saves at the 51st |

How this is known: Hiwonder's code, both editions read.

## Check your copy

These tests tell you whether your programs behave like the original. They need no robot; use recorded or painted pictures.

### The detector

Start `yolo_node` with `yolo26n` and publish a recorded picture.

| Do | Expect |
|---|---|
| do not call `/yolo/start` yet | the same picture comes back, and no list |
| call `/yolo/start` | every picture gives one list |
| publish a black picture | an empty list |

### The sorting program

Use the settings of the examined robot, a stand-in for `/yolo`, and no servo program that moves a robot. Watch what goes to `/servo_controller`.

| Send | Expect |
|---|---|
| a `Marker` with `box` [382, 226, 382, 226], and four pictures | a beep, `/yolo/stop`, then the rows of `garbage_pick`, `place_hazardous_waste` and `garbage_pick_init`, then `/yolo/start` |
| the same at [367, 226, 367, 226] | nothing, because the limit itself is outside |
| the first test again, but between the third and the fourth picture one empty list and a picture after it | the count begins again, so the grip begins with the fourth picture after that |
| with `debug` true: a card at [300, 200, 300, 200] in ten pictures, then an empty list and three pictures, then the card and one more picture | the settings file now holds x 285 to 315 and y 185 to 215 |
| then the same card and three pictures, then one more | nothing for three; the grip begins with the fourth |

### The fields of a box

This test needs neither a model nor ROS. Give the part that fills the message one turned box with center (382.7, 226.9), sides 120.6 and 80.2, turn 0.6 (radians), class 5 and certainty 0.9, and the twelve waste names.

| Program | Expect |
|---|---|
| `yolo_node` | `Marker`, `box` [382, 226, 382, 226], `width` 120, `height` 80, `angle` 34 |
| `yolo_detect_demo`, picture of 640 x 400 | `Marker`, `box` [382, 226, 120, 80], `width` 640, `height` 400, `angle` 34 |

With the turn -0.6 the angle is -34, not -35.

Then give `yolo_node` a straight box with the corners (100.6, 50.2) and (220.4, 130.9). Expected: `box` [100, 50, 220, 130], `width` 119, `height` 80, `angle` 0. A copy that subtracts the numbers after cutting them gives 120.

How this is known: the tests follow from the code. The counting of pictures and the set-up mode were also run on 2026-12-29 with the original's functions on a PC; the rest was not run.

## What a rebuild should not copy

The original has four faults that you can avoid. The first one is the worst, because it sorts blocks to the wrong place without any error:

- **Plate and PlasticBottle are [exchanged](../api/maker-applications.md#object-detection-calls-a-plate-a-plastic-bottle-and-a-plastic-bottle-a-plate).** Use the order of the [model's own list](software-without-source.md#detection-models) in the launch files and in `yolo_detect_demo`.
- **The detector [starts switched off](../api/maker-applications.md#the-object-detection-example-shows-nothing-until-it-is-switched-on)** although its launch file asks for a window. Set `start` to true in `yolo_detect.launch.py`.
- **`garbage_classification` keeps the name of a card that has left the region** while another object is in sight. It can then grip where no card lies. Forget the name as soon as no card lies inside.
- **The nodes stay alive without work after Esc.** End them.

How this is known: Hiwonder's code; that Plate and PlasticBottle are exchanged is inferred from the two lists.

## What it must copy to stay compatible

Your programs can be mixed with the maker's launch files, models and manual only if these stay as they are:

- The names `/yolo`, `/yolo/start`, `/yolo/stop`, `/yolo/object_detect`, `/yolo/object_image`, and the meaning of the fields for each kind of box.
- The place of the model folders and the rule that a name holds `11` or `26`.
- The keys of `garbage_classification_roi.yaml` and the arguments of the launch files, which the maker's manual prints.

**Next:** [hands, faces and bodies](example-programs-hands-and-bodies.md) for the MediaPipe examples, or [software without source](software-without-source.md#detection-models) to make the models.

## Open questions

The programs can be written without these answers, but waste sorting needs a model that only the maker has, or one that you train.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Object detection:** in the container, with the robot's programs stopped, start `yolo_detect.launch.py`, call `/yolo/start`, and read `ros2 topic hz /yolo/object_detect` for 60 s, once with `model_size:=320` and once with 640. Only the camera and the detector start; nothing moves.
- TODO(robot-on): **Waste sorting:** show the maker's cards PlasticBottle and Plate to `yolo_detect.launch.py model_name:=best_garbage_26`, call `/yolo/start`, and compare the name drawn in the window with the one on `/yolo/object_detect`. Nothing moves.
- TODO(ask-maker): **Detection models:** ask for the training pictures, or the `.pt` files, of `best_garbage_26`, `best_garbage_11`, `best_traffic_26` and `best_traffic_11`, for print files of the waste cards and signs, and for the size and material of the block under a waste card.
- TODO(robot-on): **The cards and the block:** with the arm free, move servo 24 alone to 520 in 1 s (the gripper closes; keep fingers out), and enter the gap between the jaws, measured with a caliper.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): section 1.1.2
- [Hiwonder's manual, chapter 7](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/7_ROS+Machine_Learning_Course.html) ([details](../overview/references.md#maker-manual-chapter-7)): page 28
- [Ultralytics 8.4.10](https://github.com/ultralytics/ultralytics/tree/v8.4.10) ([details](../overview/references.md#ultralytics-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
