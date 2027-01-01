<!--
title: Software without source
description: "Every part of the robot's software that exists only compiled or trained -- what to buy, fetch, train or write instead, with interfaces, model classes and tensor shapes, the wrapper for spoken commands, and tests with expected results."
part: rebuild
status: draft
order: 36
group: The computer and its software base
-->
# Software without source

The maker's readable programs hand some of their work to parts that nobody can read: compiled libraries and trained models. These parts work out the legs and the arm, fetch the camera's pictures, recognize things, listen and speak. A robot made again must get each part from its author, train it again, or write a replacement. A robot that only walks and sees needs just two of them: the leg calculation and the camera's library. Remember one thing: a replacement may work quite differently inside, but its calls, names and numbers must stay the same.

This page rests on the files on the examined robot, on public files related to them, and on the maker's programs that call them. What a compiled file does inside was read from its names, texts and machine code; no replacement was built. The robot's own build of the speech package was not read. Its description comes from two public builds, one older and one later. Read first: [the maker's workspace](../software/ros2-workspace.md), for the programs that are named here. Software of others whose source is public is on [third-party software](third-party-software.md).

The drawing shows each closed part beside the program that uses it. The words in capitals say what a rebuilder does with the part.

```mermaid
flowchart LR
  A["walking program"] --> K["leg calculation<br/>WRITE"]
  R["arm program"] --> I["arm calculation<br/>WRITE"]
  C["camera driver"] --> L["camera library<br/>FETCH"]
  Y["object detector"] -->|picture| E["models of everyday objects<br/>FETCH"]
  Y -->|picture| T["models of waste cards and signs<br/>TRAIN"]
  V["language model programs"] -->|calls| S["speech package<br/>WRITE"]
  O["voice_control"] -->|sound| W["wrapper<br/>WRITE"]
  W -->|sound| M["iFLYTEK's library<br/>FETCH or replace"]
  classDef closed fill:#ffe0b2,stroke:#a65300,color:#222222
  class K,I,L,E,T,S,W,M closed
```

## How a program uses a part without source

Follow one picture into the model `best_garbage_26`, which recognizes the maker's printed waste cards. The program `yolo_node` is a node, a running program that takes part in [ROS 2](../api/ros2-basics.md). At its start it loads the model from a folder with a fixed place and name. Then it hands the model one camera picture after the other, scaled to 320 pixels.

The model returns up to 300 boxes. Each box carries a number for the kind of thing, its class, but no name. `yolo_node` looks the number up in a list that it got from its launch file, the file that starts a program with its settings. Then it publishes the name. The sorting program, `garbage_classification`, compares the name with lists of its own, which say which waste goes where.

This has two consequences for a replacement:

- Four things must stay: the place of the folder, the size of the picture, the kind of box, and the order of the classes. With another order the robot would sort wrongly, and no program would report an error.
- The network between picture and boxes is free. The same holds for every part on this page: the edges are fixed, the inside is not.

How this is known: the maker's programs `yolo_node.py` and `garbage_classification.py`, read; no model was run for this page.

## What you need

The replacements stand on public software. These are the versions in the container, the Docker container in which the robot's ROS programs run:

| What | Version | Used for |
|---|---|---|
| Python | 3.10 | the leg and arm calculation, the speech package |
| [Ultralytics](../overview/references.md#ultralytics-documentation) and OpenVINO | 8.4.10 and 2025.4.1 | converting and running the detection models |
| the packages `openai` and `dashscope` | 1.106.1 and 1.24.3 | the speech package: services of OpenAI and of Alibaba Cloud |
| `mediapipe` | 0.10.9, [no longer offered](commissioning-container.md#3-python-packages) for this processor | the models of hands, faces and bodies |

Some parts need more than software:

- Speech and language models need an account of your own at each service that you use ([which service does what](large-model-programs.md#what-goes-to-which-service)).
- iFLYTEK's library needs an application number and a speech model of your own from that company.
- The models of waste cards and signs need the printed props, your own pictures of them, and a computer with a graphics processor for the training.

How this is known: versions from `evidence/2026-12-29-computer-and-container/container-python.txt`; the application number from the maker's manual.

## What to do with each file

With these at hand, go through the closed files one by one. The table says what you lose without a file and what a rebuild does about it. Take the first and third rows for a robot that walks and sees, and add the others for the functions that you want.

| File | What stops without it | What a rebuild does |
|---|---|---|
| `kinematics.so` | walking, body poses, single legs, and so most examples and the phone app's modes | write it again: [leg geometry](walking-program-leg-geometry.md) and [gaits](walking-program-gaits.md) |
| `forward_kinematics.so`, `inverse_kinematics.so` | the services of `/arm_kinematics` and the examples that aim the arm | write them again: [manipulator kinematics](manipulator-kinematics-program.md) |
| `libdeptrum_stream_aurora900` | the depth camera | use Deptrum's library from the [public archive](third-party-software.md#the-camera-driver), or [write a replacement](depth-camera-library.md) |
| the YOLO models of everyday objects | object detection with them | [convert the public ones](#the-models-of-everyday-objects) |
| the models of waste cards and traffic signs | the example `garbage_classification`; detection of signs | [train them again](#the-models-of-waste-cards-and-signs) |
| `speech.so` | every program with speech or a language model | take the maker's [readable version](speech-package.md#the-makers-own-readable-version) and complete it, or [write it again](#the-speech-package) |
| `liboffline_record_lib.so` | spoken commands with the six-microphone array without a language model | [write it again, or do without it](#spoken-commands-without-the-network) |
| `libmsc.so`, `common.jet` | the same | get your own copy and license from iFLYTEK, or [replace the recognizer](#a-replacement-without-iflytek) |
| the hand model and the tracker | three examples and the app's gesture mode | [fetch them](#other-models-and-unused-files) |
| all other files | nothing | [leave them out](#other-models-and-unused-files) |

**Take the compiled files of other companies from their authors.** The maker's public repository holds some of them, and it is under the MIT license as a whole. Whether that license covers these files is not established.

The next list tells for each file which program loads it and where a copy is offered.

<details>
<summary>User and public copy of each file without source (26 rows)</summary>

<!-- BEGIN GENERATED table file=data/software/closed-libraries.yaml columns=library,used_by,stops_working,public_copy,known_by sort=library notes=no -->
| Library | Used by | What stops without it | Public copy | Known by |
|---|---|---|---|---|
| FastSAM-x.pt | nothing on the robot's copy; the public code uses it to outline an object before gripping | nothing | in Hiwonder's public code, with the same size | measured |
| best_garbage_11_openvino_model | yolo_node of the package example, also for garbage_classification | The example garbage_classification with yolo:=yolo11. | not in Hiwonder's public code, which holds models for TensorRT instead | measured |
| best_garbage_26_openvino_model | yolo_node of the package example, also for garbage_classification | The example garbage_classification. | not in Hiwonder's public code, which holds models for TensorRT instead | measured |
| best_traffic_11_openvino_model | yolo_node of the package example | Object detection with this model. | not in Hiwonder's public code, which holds models for TensorRT instead | measured |
| best_traffic_26_openvino_model | yolo_node of the package example | Object detection with this model. | not in Hiwonder's public code, which holds models for TensorRT instead | measured |
| common.jet | libmsc.so | Spoken commands with the six-microphone array without a language model. | in Hiwonder's public code, with the same size | measured |
| common.res | detect_jetson_orin.so and its kin (inferred) | Nothing in the maker's programs. (inferred) | the same file is resources/common.res of the project Snowboy on GitHub | measured |
| detect_jetson_orin.so and seven others | nothing found (inferred) | Nothing in the maker's programs. (inferred) | files of the same names and sizes are in Hiwonder's code of another robot, the MentorPi | measured |
| forward_kinematics.so | the program /arm_kinematics | All services of /arm_kinematics, and with them the examples that aim the arm. | the same file is in Hiwonder's code on GitHub, folder src/driver/arm_kinematics/arm_kinematics | measured |
| gesture_recognizer.task, classifier.tflite, detector.tflite, deeplabv3.tflite | no program of the workspace names them | nothing | in Hiwonder's public code, with the same sizes | inferred |
| hand_landmarker.task | hand_trajectory of the phone app's programs and the example hand_detect | The phone app's gesture mode and the example hand_detect. | in Hiwonder's public code, with the same size | measured |
| inverse_kinematics.so | the program /arm_kinematics | All services of /arm_kinematics, and with them the examples that aim the arm. | the same file is in Hiwonder's code on GitHub, folder src/driver/arm_kinematics/arm_kinematics | measured |
| kinematics.so | the walking program /controller and every program with a StepController of its own | Walking, body poses and single legs; so also most examples and the phone app's modes. | the same file is in Hiwonder's code on GitHub, folder src/driver/kinematics/kinematics | measured |
| libAngstrongCameraSdk.so and others | the package ascamera_listener, which the robot does not use | Nothing on the ROSpider; its camera is of another make. | none found | measured |
| libOrbbecSDK.so.1.10.8 | the package orbbec_camera, which the robot does not use | Nothing on the ROSpider; its camera is of another make. | in Orbbec's public repository | measured |
| libaiui.so | nothing on the robot | nothing | the same file is in Hiwonder's code on GitHub, folder src/xf_mic_asr_offline/lib/x64 | measured |
| libdeptrum_stream_aurora900.so.1.1.22 | the depth camera's driver, package deptrum-ros-driver-aurora930 | The depth camera. | this version: none found from its publisher; version 1.1.19 is in a public folder of Hiwonder, for 64-bit ARM and for 64-bit PCs, see Documents | measured |
| libmsc.so | liboffline_record_lib.so | Spoken commands with the six-microphone array without a language model. | the same files are in Hiwonder's code on GitHub, folder src/xf_mic_asr_offline/lib, and in its download for the array | measured |
| liboffline_record_lib.so | the program voice_control of the package xf_mic_asr_offline | Spoken commands with the six-microphone array without a language model. | the same files are in Hiwonder's code on GitHub, folder src/xf_mic_asr_offline/lib | measured |
| nanotrack_backbone_exam.engine, nanotrack_backbone_temp.engine and nanotrack_head.engine | nothing that can run on the robot | nothing | files of the same names but other sizes are in Hiwonder's public code | measured |
| nanotrack_backbone_sim.onnx and nanotrack_head_sim.onnx | the examples kcf and vllm_track | The examples kcf and vllm_track. | the same files are in the project SiamTrackers on GitHub, folder NanoTrack/models/nanotrackv2 | measured |
| palm_detection_full_inf_post_192x192.onnx and hand_landmark_sparse_Nx3x224x224.onnx | two Python files beside them, which none of the maker's programs imports | nothing | in Hiwonder's public code, and in the public project they come from, folder model | measured |
| speech.so | the packages large_models and large_models_examples, and the demonstrations in /home/ubuntu/large_models | Every program with speech or a language model. | this build: none found; an older one of 3043936 bytes is in Hiwonder's code of the MentorPi, a later one of 6020184 bytes in that of the MicroROS, there also with a readable version in plain Python | measured |
| vad.jit | speech.so (inferred) | The classes of speech.so that detect pauses with PyTorch. (inferred) | src/silero_vad/data/silero_vad.jit of the project silero-vad at its tag v5.1.2 equals the copies in Hiwonder's public code | inferred |
| yolo26n_openvino_model | yolo_node of the package example | Object detection with this model. | not in Hiwonder's public code, which holds models for TensorRT instead | measured |
| yolov11n_openvino_model | yolo_node of the package example | Object detection with this model. | not in Hiwonder's public code, which holds models for TensorRT instead | measured |
<!-- END GENERATED -->

</details>

The checksums tell whether a file from elsewhere is the same as the robot's.

<details>
<summary>Size, checksum and license of each file without source (26 rows)</summary>

<!-- BEGIN GENERATED table file=data/software/closed-libraries.yaml columns=library,file_size,sha256,license_declared,known_by sort=library notes=no -->
| Library | Size | SHA-256 | License as declared | Known by |
|---|---|---|---|---|
| FastSAM-x.pt | 144972346 | not recorded | none found | measured |
| best_garbage_11_openvino_model | 38839300 (320) and 38914900 (640) for the .bin file | of the .xml file: 7928270ee805471ae882546dec0e2ee2701081815a174dc847e270738c95f03e (320) and 79a3ca4bc7429bcac6a34c599c96fb6f71a7a76e12d4340d0e48bd63d781f39e (640), in evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt | AGPL-3.0, in the file metadata.yaml of each model | measured |
| best_garbage_26_openvino_model | 9820644 (320) and 9896244 (640) for the .bin file | of the .xml file: e5c50237117475f102923a1333ac676d7d35f9727237bb4316f4dce176aacfb1 (320) and d08e37368cc5483970470e462ce43068d6eb79d39a4f55e2c32e393bcc8e970c (640), in evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt | AGPL-3.0, in the file metadata.yaml of each model | measured |
| best_traffic_11_openvino_model | 37686012 (320) and 44612648 (640) for the .bin file | of the .xml file: fb49fc82e8b30e18779a239a4713e67ba501501e7f774576330ae66275cce628 (320) and c2b68eeac3c87a6be50f88c59642311458aff3f2bab8ad4fd9805666b22b41d5 (640), in evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt | AGPL-3.0, in the file metadata.yaml of each model | measured |
| best_traffic_26_openvino_model | 37895604 (320) and 37971204 (640) for the .bin file | of the .xml file: 9351bb77689748c53ab9b391f93533a024e94aa1b996cfaf1ca4da733b30e950 (320) and 276819056f8ac85a44aefbe08487533bd24e6ec7b44e6ef649264370e55f690c (640), in evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt | AGPL-3.0, in the file metadata.yaml of each model | measured |
| common.jet | 9781778 | not recorded | none found | measured |
| common.res | 487498 | not recorded | none found with it; the public file is under the Apache License 2.0 | measured |
| detect_jetson_orin.so and seven others | 309064 and 1106080 for the pair of the Jetson Orin | not recorded | none found with it; Snowboy itself is under the Apache License 2.0 | measured |
| forward_kinematics.so | 1020240 | 97ad0b041ddf5dd01906d35f20138b9a38ae1dffef734ec44055a2e7be61d713 | none of its own; the maker's public repository as a whole is under the MIT license | measured |
| gesture_recognizer.task, classifier.tflite, detector.tflite, deeplabv3.tflite | 8373440, 18582189, 229746 and 2780176 | not recorded | none found | inferred |
| hand_landmarker.task | 7819105 | fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1 (read from the public file of the same size) | none found | measured |
| inverse_kinematics.so | 755424 | 49dc231be7cc2a021988347b5708fa4d113d583cf296ba9e2ceb9e816bd2f1ba | none of its own; the maker's public repository as a whole is under the MIT license | measured |
| kinematics.so | 4166328 | 2b14c5d1af01acb3f41a36f3eda359774ffdd5b156fca087658e9f8fbc02426e | none of its own; the maker's public repository as a whole is under the MIT license | measured |
| libAngstrongCameraSdk.so and others | 1780096 for libAngstrongCameraSdk.so | not recorded | none found | measured |
| libOrbbecSDK.so.1.10.8 | not recorded | 8edf94f97e2cbf929ec43da3675208d4dad0ddb0568b61205fdcfe9f69681606 | none found | measured |
| libaiui.so | 3570696 | b5542b56f6a448232d7ae310a896a72075c94baddb83408e8e26b3ea3e1bb327 | none found | measured |
| libdeptrum_stream_aurora900.so.1.1.22 | 15952712 | 20de34b76345affa1bcb9141e7e1735cf85f600a2c6f039f08fa7176a2551aac | none found | measured |
| libmsc.so | 3187320 | 047c48d2a91dfee9cac417397b5013933c1df6f463547ceacbfc6715f3c2e78a | none found | measured |
| liboffline_record_lib.so | 45400 | 4c93656b05a3e7ebec078a8d0c5ea73965fe58b84b2015233f8985057522aa59 | none found | measured |
| nanotrack_backbone_exam.engine, nanotrack_backbone_temp.engine and nanotrack_head.engine | 4478116, 4284068 and 1914540 | 39a0282b3ccbccae7cd4ab1d1cfaad661d0746e58bb51f9daa3f590fde0c82c2, 7c530f2708a8ff5ea8980cc161b7a8a4dc46a2efa4392436fd54142c5b9f544a and 7fda6637793b295137a888636a020771993777b4641142d859adf73d221eedba, in evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt | none found | measured |
| nanotrack_backbone_sim.onnx and nanotrack_head_sim.onnx | 1056849 and 726198 | 530bdd0cd00f19afab79a863e71ba71e3312395a5dc9151af675082bdaaa2fc4 and 0d8c0637be849f092cc7236cae02e55c8b9455ebe37ba50601d6115db4247cd9 | none found | measured |
| palm_detection_full_inf_post_192x192.onnx and hand_landmark_sparse_Nx3x224x224.onnx | 4842332 and 10631867 | not recorded | none beside the files; the project they come from is under Apache-2.0 | measured |
| speech.so | 3726832 | not recorded | none found | measured |
| vad.jit | 2269612 in the maker's public copies; the robot's file was not measured | 85c48e1f0ecb604e5d2a268f3ccfb912d4f7e935acdc86af5a3fc5b0aea7b29a (read from Silero's public file) | none found with it; the public file is under the MIT License | inferred |
| yolo26n_openvino_model | 9661324 (320) and 9736924 (640) for the .bin file | of the .xml file: 97585934faaf77c9d5b10f196b7b55a3f5749e741b51d86446f69faec5c691b9 (320) and 3e4da1394a1f7d2de211f26168239182b6b784b57c90db6e85cff7ff68583f8e (640) | AGPL-3.0, in the file metadata.yaml of each model | measured |
| yolov11n_openvino_model | 10566116 (640) for the .bin file | of the .xml file: 1bc67f8df7adaa4437b9c5f013d563cd4d838bc6fce2e515f0fae724700cf803 (640) | AGPL-3.0, in the file metadata.yaml of each model | measured |
<!-- END GENERATED -->

</details>

How this is known: the files on the robot and the maker's programs that name them. That nothing loads the Snowboy files, and what `vad.jit` serves, is inferred. Each row of the folded tables carries its own mark.

## The depth camera's library

The first part of the list with a page of its own is the camera's library. `libdeptrum_stream_aurora900` stands between the camera's driver and the USB cable, so without it no program gets a color picture or a distance. Public archives hold version 1.1.19 for 64-bit ARM processors and for [64-bit PCs](third-party-software.md#build-it-on-a-64-bit-pc), while the robot has 1.1.22. That version is public only in [the code of another robot](third-party-software.md#the-camera-driver), without a license.

If your computer has one of these two processors, take the ready library; which version of the driver goes with it is under [the camera driver](third-party-software.md#the-camera-driver). For any other computer you must write it. The driver's calls, the packets on the cable, the calibration and the treatment of the pictures are on [depth camera library and USB protocol](depth-camera-library.md), which also says how all this is known.

## Detection models

Once pictures arrive, the detector `yolo_node` can recognize things in them. It runs its models with Ultralytics, the library that loads and runs YOLO networks, and with OpenVINO, which lets them run on the main processor. There are six models, two each for everyday objects, waste cards and traffic signs. One of each two is of the family YOLO26, the other of the family YOLO11. Their form comes first, because a new model must have the same.

### Folders and files

Each model is a folder with three files: `<name>.xml` (the network), `<name>.bin` (its trained numbers) and `metadata.yaml` (what Ultralytics needs to read it).

The folders lie in `/home/ubuntu/ros2_ws/src/example/example/yolo_detect/models`, and `yolo_node` picks the path by the model's name. A name that holds `26` leads to `26/<size>_size/<name>_openvino_model/`, a name that holds `11` to `v11/<size>_size/<name>_openvino_model/`. For `<size>` stands 320 or 640, the size of the picture in pixels.

### The file metadata.yaml

Ultralytics' export writes this file, and you need not write it yourself. When Ultralytics loads the folder, it takes from it what the network alone does not tell. The keys stand in this order:

| Key | Type and value in the robot's files | Read again |
|---|---|---|
| `description`, `author`, `date`, `version`, `license`, `docs` | texts; `date` in quotation marks | no |
| `stride` | whole number, 32 | yes, required |
| `task` | text: `obb` for turned boxes, else `detect` | yes, required |
| `batch` | whole number, 1 | yes, required |
| `imgsz` | list of two whole numbers: height and width | yes, required |
| `names` | mapping from the number of a class, from 0, to its name | yes, required |
| `args` | mapping: `batch` 1, `fraction` 1.0, `half`, `int8`, `dynamic` and `nms` all false | `dynamic` and `nms` |
| `channels` | whole number, 3 | yes; 3 if missing |
| `end2end` | true for YOLO26: the network gives finished boxes. False in the two YOLO11 models for 320 pixels; missing in the three for 640 | yes; false if missing |

A wrong `end2end` is the trap: the boxes are then taken apart in the wrong way.

How this is known: the eleven files on the robot; what is read from [Ultralytics](../overview/references.md#ultralytics-source) (`ultralytics/nn/autobackend.py`).

### Pictures in, boxes out

All models take one picture and give 32-bit floating point numbers. The input has the shape 1 x 3 x size x size: one picture, three colors, height and width. Ultralytics prepares it: it scales the longer side to the size, adds gray borders, puts red first and brings the values to 0 to 1.

The table gives the shape of the output, by which you can tell whether a converted model is of the right kind. A straight box lies along the picture's edges; a turned box also has an angle.

| Name | Network | Boxes | Classes | Output at 320 | Output at 640 |
|---|---|---|---|---|---|
| `yolo26n` | YOLO26n | straight | 80, COCO | 1 x 300 x 6 | 1 x 300 x 6 |
| `best_garbage_26` | YOLO26n-obb | turned | 12 | 1 x 300 x 7 | 1 x 300 x 7 |
| `best_traffic_26` | YOLO26s | straight | 6 | 1 x 300 x 6 | 1 x 300 x 6 |
| `yolov11n` | YOLO11n | straight | 80, COCO | not there | 1 x 84 x 8400 |
| `best_garbage_11` | YOLO11s-obb | turned | 12 | 1 x 17 x 2100 | 1 x 17 x 8400 |
| `best_traffic_11` | YOLO11s; at 640 another network, by its size YOLOv8s (inferred) | straight | 6 | 1 x 10 x 2100 | 1 x 10 x 8400 |

The two families answer in different ways:
- **YOLO26** gives up to 300 finished boxes. Each row holds the corners, the score and the class, and for turned boxes the angle too.
- **YOLO11** gives raw boxes, one column for each place in the picture. A column holds center, width, height, one score for each class, and for turned boxes the angle last. Ultralytics sorts them out with the overlap limit 0.45 that `yolo_node` sets.

### The order of the classes

A model reports a class as a number, counted from 0, so the order of the names is part of the interface:

| Models | Classes in order |
|---|---|
| `yolo26n`, `yolov11n` | the 80 names of COCO, a public collection of pictures of everyday things, in the order and spelling of Ultralytics' `coco.yaml`; in the folded table below |
| `best_garbage_26`, `best_garbage_11` | `BananaPeel`, `BrokenBones`, `CigaretteEnd`, `DisposableChopsticks`, `Ketchup`, `Marker`, `OralLiquidBottle`, `PlasticBottle`, `Plate`, `StorageBattery`, `Toothbrush`, `Umbrella` |
| `best_traffic_26`, `best_traffic_11` | `go`, `right`, `park`, `red`, `green`, `crosswalk` |

`yolo_node` takes the names from the list in its launch file and not from the model, so both must have this order. The maker's launch files give Plate before PlasticBottle, which [exchanges the two](../api/maker-applications.md#object-detection-calls-a-plate-a-plastic-bottle-and-a-plastic-bottle-a-plate). Use the order above.

The names of COCO go out on `/yolo/object_detect` as they stand in the next table, in lower case and with blanks. What else the node publishes is on [object detection](example-programs-object-detection.md).

<details>
<summary>The 80 class names of COCO, numbers 0 to 79</summary>

| Numbers | Names in order |
|---|---|
| 0 to 9 | `person`, `bicycle`, `car`, `motorcycle`, `airplane`, `bus`, `train`, `truck`, `boat`, `traffic light` |
| 10 to 19 | `fire hydrant`, `stop sign`, `parking meter`, `bench`, `bird`, `cat`, `dog`, `horse`, `sheep`, `cow` |
| 20 to 29 | `elephant`, `bear`, `zebra`, `giraffe`, `backpack`, `umbrella`, `handbag`, `tie`, `suitcase`, `frisbee` |
| 30 to 39 | `skis`, `snowboard`, `sports ball`, `kite`, `baseball bat`, `baseball glove`, `skateboard`, `surfboard`, `tennis racket`, `bottle` |
| 40 to 49 | `wine glass`, `cup`, `fork`, `knife`, `spoon`, `bowl`, `banana`, `apple`, `sandwich`, `orange` |
| 50 to 59 | `broccoli`, `carrot`, `hot dog`, `pizza`, `donut`, `cake`, `chair`, `couch`, `potted plant`, `bed` |
| 60 to 69 | `dining table`, `toilet`, `tv`, `laptop`, `mouse`, `remote`, `keyboard`, `cell phone`, `microwave`, `oven` |
| 70 to 79 | `toaster`, `sink`, `refrigerator`, `book`, `clock`, `vase`, `scissors`, `teddy bear`, `hair drier`, `toothbrush` |

</details>

### The models of everyday objects

These two are public models in another file format, so you only convert them. You can do it on any computer:

1. Fetch these two files from the release v8.4.0 of <https://github.com/ultralytics/assets>, and check their SHA-256 values:
   - `yolo26n.pt`, 5544453 bytes: `9b09cc8bf347f0fc8a5f7657480587f25db09b34bf33b0652110fb03a8ad4fef`
   - `yolo11n.pt`, 5613764 bytes: `0ebbc80d4a7680d14987a577cd21342b65ecfd94632bd9a8da63ae6417644ee1`
2. Rename `yolo11n.pt` to `yolov11n.pt`, because the maker's programs know the model by that name.
3. Convert each file (this export was not run for this page):

```python
from ultralytics import YOLO
YOLO("yolo26n.pt").export(format="openvino", imgsz=320, half=False, int8=False, dynamic=False, nms=False, batch=1)
```

This makes the folder `yolo26n_openvino_model`. Do it again with 640, and with 640 for `yolov11n.pt`. The settings are those in the robot's `metadata.yaml`. The robot's models were exported with Ultralytics 8.4.7; only `best_garbage_11` and `best_traffic_11` for 320 pixels with 8.4.10.

Whether the robot's models began as exactly these two files was not compared. If you want to know, convert with Ultralytics 8.4.7 and OpenVINO 2025.4.1, the versions that the robot's model files name. Then compare the checksum of your `.xml` file and the size of your `.bin` file with the folded table under [what to do with each file](#what-to-do-with-each-file). An equal `.xml` shows the same network and the same exporter. It does not show the same trained numbers, because these are in the `.bin`, whose checksum was not read.

### The models of waste cards and signs

These must be trained again, because the pictures that the maker used are nowhere offered. The things to recognize are printed cards with a picture on each, which the maker sells with the kit or as an extra. Their size and look are described with [the waste program](example-programs-object-detection.md#the-cards-and-the-block). You need not copy them: a model trained on your own prints is right for your own prints. How well the maker's models recognize things was not measured, so there is no figure to reach.

With which settings the maker trained its own models is not known. The [maker's manual](../overview/references.md#maker-manual-chapter-7) section 7.2.4 and the two after it train a new model with about 100 pictures of each kind, 320 pixels, 4 pictures at a time and 300 rounds. Take these numbers to begin with.

1. Take pictures of your cards with the robot's own camera, from the pose in which the program looks, and in the light in which the robot will work.
2. Mark the cards with **turned** boxes, because the gripper needs the angle, and the signs with straight ones. The maker's tool for turned boxes is [roLabelImg](third-party-software-tools.md#rolabelimg); its other tools draw straight ones.
3. Write the class lists above, in their order, into `data.yaml`, the file that describes the pictures to Ultralytics.
4. Train on a computer with a graphics processor. Begin from the public weights of the next table, which are in the same release v8.4.0.
5. Convert the result as above, for 320 pixels, because the program for waste cards uses this size.

One model of each pair is enough: the YOLO26 one, which the maker's launch file for waste cards takes unless you say `yolo:=yolo11`. The table names for each model the weights of the same kind of network:

| To make | Begin from | Size in bytes | SHA-256 |
|---|---|---|---|
| `best_garbage_26` | `yolo26n-obb.pt` | 5907357 | `6f51c78197aacda4a33be77294065a9001675fb893f56227a179731b53dbd2b0` |
| `best_traffic_26` | `yolo26s.pt` | 20422725 | `646f8bc3fe0a656803d95c294f7852321748cb29d13466a1af8862e2db384a1b` |
| `best_garbage_11` | `yolo11s-obb.pt` | 19934534 | `43fa63102922e0701501241b307420d24fc55e080816888b18bf8c6f96b1a45a` |
| `best_traffic_11` | `yolo11s.pt` | 19313732 | `85a76fe86dd8afe384648546b56a7a78580c7cb7b404fc595f97969322d502d5` |

That the maker began from these files is inferred from the kind of each network. `yolo26s.pt` and `yolo11s-obb.pt` also lie in the maker's workbench on the robot, but the other two do not.

How this is known: the files `metadata.yaml` and the `.xml` files on the robot, read; the list of the folders `yolo` and `data` on the robot; sizes and checksums of the public files as the release states them, read on 2026-12-29. Neither the export nor a training was run.

## The speech package

A robot that talks needs the Python package `speech`, version 1.1, for everything from the microphone to the loudspeaker. It has two modules. `awake` is readable and is on [voice helpers](maker-libraries-voice-helpers.md). `speech.speech`, the file `speech/speech.so`, is compiled: it records, asks the outside services and plays sounds. The maker's programs need twelve calls of it.

You need not begin with nothing: the maker's public code for another robot holds a [readable version](speech-package.md#the-makers-own-readable-version) of most calls. Every call with its arguments, what goes to each service, the microphone and the tests are on [speech package](speech-package.md). That page rests on two public builds, because the robot's own was not read.

The folder `resources` of the package holds two more closed parts, a detector of speech (`vad.jit`) and one of wake words (`detect_*.so`, `common.res`). No program of the maker needs either; [what they are](speech-package.md#detectors-that-come-with-the-package).

How this is known: the maker's programs on the robot; two public builds of the module, read and not run.

## Spoken commands without the network

The robot can also understand a fixed list of phrases without any service. For this it needs the six-microphone array and the program `voice_control`, which is on [voice programs](voice-programs.md#the-recognizer-voice_control). Two closed libraries do the recognizing: `voice_control` links the thin wrapper `liboffline_record_lib.so`, and the wrapper uses iFLYTEK's `libmsc.so`. You have two ways. You can replace both libraries at once, or keep iFLYTEK's and write only the wrapper. The first way needs only the next section, and the second needs all the others.

### A replacement without iFLYTEK

Keep the service `~/get_offline_result` of `voice_control`, a call that other programs make, and put any recognizer behind it that works with a fixed list of phrases. The other programs see only the phrase, in lower case, and `ok` or `fail`. So neither library, nor the application number, nor the speech model is needed. No such replacement was built.

The phrases must stay as they are, letter by letter. There are 33 in English and 33 in Chinese; all of them are under [grammar of the spoken commands](file-formats.md#grammar-of-the-spoken-commands).

### Getting iFLYTEK's library and speech model

The second way begins at iFLYTEK's web site, because the number and the model must come from there. By the maker's [manual](../overview/references.md#maker-manual-chapter-9) section 9.3 you do this (not tried):

1. Make an account and an application. The application has the number that `appid` takes.
2. In the application open the offline recognition of command words, choose its SDK "Linux MSC", go back to the old version of the download page, choose Linux and this function, and download.
3. In the unpacked folder take `bin/msc/res/asr/common.jet`, and put it over the file of the same name in `config/msc/res/asr` of the package.
4. Write the number of the application into `appid` of `mic_init.launch.py`.

The library stays the same in these steps. So the maker's `libmsc.so` for this processor, in `lib/arm64` of the public package, is meant to work with any number (inferred). Whether iFLYTEK's own download holds one for `aarch64` is not told there.

### The wrapper's functions and variables

If you keep iFLYTEK's library, your wrapper must offer what `voice_control` uses: four plain C functions and three shared variables.

| Name | Form | Meaning |
|---|---|---|
| `initial_asr_paramers` | `(char *jet, char *build, char *bnf, char *lexicon)`, returns a structure by value: `bool`, `char *`, `char[32]` with the reason of a failure; 48 bytes | log in and build the grammar; called once at start. The program does not read the `char *`, so NULL will do; the original lets it point to the text of `whole_result` after a success and does not set it after a failure |
| `create_asr_engine` | `int (UserData *)`, returns 0 for success | begin one recognition |
| `demo_xf_mic` | `void (char *data, unsigned int length, int state)` | hand over sound; `state` is 1 for the first piece and 2 for every later one |
| `delete_asr_engine` | `void ()` | end it |
| `asr_data` | `UserData`: three `int` (grammar done, words done, error), then `char[32]` with the grammar's name; 44 bytes | state of the grammar |
| `whole_result` | `char *` | the answer of the recognizer, XML text |
| `whether_finised` (spelled so) | `int` | set to 1 by the wrapper when the recognizer has heard the end, at the next piece of sound; and by the program when the time is up |

The functions have C linkage. The library defines the three variables, and the program declares them `extern`. The names of the types and of their members do not reach the linker, so yours are free. If you write both the program and the library, you do not need the maker's header files. To compile the maker's `voice_control`, take its header files, which lie beside it in the public repository.

A fourth shared variable, `APPID`, is a `char *` with the application number. Both the program and the library define it, and the program's is used by both. The library's own is an empty text, so a program that does not define it logs in without a number. The number belongs to a contract with iFLYTEK, and `common.jet` must be the file made for the same number.

**Avoid the names of the original library's other parts.** `voice_control` does not call them, and a wrapper of your own needs none of them. But if you link the original, no global name in your program may equal one of them, because the linker would then join the two:

- functions: `build_grammar`, `update_lexicon`, `run_asr`, `deal_with_record`, the callbacks `build_grm_cb`, `update_lex_cb`, `on_result`, `on_speech_begin` and `on_speech_end`, the six `sr_init`, `sr_init_ex`, `sr_start_listening`, `sr_stop_listening`, `sr_write_audio_data` and `sr_uninit`, and ten for a recorder of its own: `create_recorder`, `open_recorder`, `start_record`, `stop_record`, `close_recorder`, `destroy_recorder`, `is_record_stopped`, `get_default_input_dev`, `get_input_dev_num` and `list_input_device`;
- variables: `iat`, `bnf_build`, `PCM_MSG_LEN`, `confidence`, `max_asr_time`, `time_per_order`, `awake_count`, `LEX_NAME`, `ASR_RES_PATH`, `GRM_BUILD_PATH` and `GRM_FILE`.

A stand-in that you link instead of the original needs only the four functions and four variables above. If you want the arguments of the other functions, most are in the maker's header files `asr_offline_record_sample.h`, `speech_recognizer.h` and `linuxrec.h`. Those files lack `list_input_device` and `sr_init_ex`, and they name `deal_with` where the library has `deal_with_record`.

### One recognition, step by step

Behind these functions the wrapper calls iFLYTEK's library, whose functions are in [its manual](../overview/references.md#iflytek-msc-api-documentation). The sound is one channel, 16-bit, 16000 Hz, in pieces of 1024 bytes, 32 ms each. The grammar is the file that lists the allowed phrases. It is in iFLYTEK's BNF form, in UTF-8 with a byte order mark, begins with `#BNF+IAT 1.0 UTF-8;` and is named `call`; the rules of the form are on the same page as [the phrases](file-formats.md#grammar-of-the-spoken-commands).

At the start, in `initial_asr_paramers`:

1. Call `MSPLogin` with NULL for its first two arguments and the settings `appid = <number>, work_dir = <folder>`. The number is your own, and the folder is one of your choice, outside the workspace, that the program may write to. On failure the reason is `login error`.
2. Call `QISRBuildGrammar` with the kind `bnf`, the whole text of the grammar file (its byte order mark included, the length is that of the file), and the settings `engine_type = local`, `asr_res_path = fo|<path of common.jet>`, `sample_rate = 16000`, `grm_build_path = <folder>`. If the call itself fails, or the grammar file cannot be opened, the reason is `build_grammer_error`.
3. The callback keeps the error number and the grammar's name in `asr_data`. The original does not wait for the callback and does not look at that error, so a fault in the grammar can still count as success. In yours wait until it has come, and look.
   Choose a longest wait, for example 30 s (proposal). After a failure of step 1 or 2 the original logs out again with `MSPLogout`.
4. Ignore the fourth argument. The program passes `contact`, the name of a word list that could be exchanged later; the original stores it and never uses it.

For each recognition:

1. `create_asr_engine` calls `QISRSessionBegin` with `engine_type = local`, the same two paths and rate, `local_grammar = <name>`, `result_type = xml`, `result_encoding = UTF-8`, `vad_eos = 900` (a pause of 900 ms ends the phrase), `asr_denoise = 1`, `vad_enable = 1`.
2. `demo_xf_mic` hands each piece of sound to `QISRAudioWrite` with the state 1 (first) or 2 (later). That call gives back two numbers: where the speech stands, and how the recognition stands. If the second is 0, a piece of the answer is ready, and `QISRGetResult` fetches it. The texts are joined in `whole_result`.
3. If the first number is 3, the speaker has paused. The wrapper then asks `QISRGetResult` every 100 ms until the recognition stands at 5 (complete), and calls `QISRSessionEnd`, all inside this one `demo_xf_mic`. The next `demo_xf_mic` writes nothing and only sets `whether_finised` to 1.
4. If `delete_asr_engine` comes before that, it sends an empty piece with the state 4 (last), asks every 100 ms until 5, and ends the session.

**Do more than the original with the first number.** It knows only 3. With 4, 5 or 6 it goes on taking sound until the program's own time is up. In yours end the recognition with these as well. The original also asks without a limit until the recognition stands at 5; stop at an error, at 1 (nothing recognized), or after a few seconds, for example 5 (proposal), so that a dead library cannot hang the program. After a pause the original does not even look at the error number of `QISRGetResult`. The reason given to `QISRSessionEnd` is a free text for iFLYTEK's log.

The program sets `whether_finised` back to 0 itself: once before each `create_asr_engine`, and once when it has seen the 1. The wrapper never does.

<details>
<summary>The seven calls of iFLYTEK's library and its state numbers</summary>

These are all the calls that the recognition makes. The library offers many more, also for speaking and for judging pronunciation, and a stand-in for it needs none of them.
All names have C linkage. "Text" is a `const char *`; the last arguments, marked with an arrow, are pointers through which the call gives something back.

| Call | Arguments in order | Returns |
|---|---|---|
| `MSPLogin` | user, password, settings, all text; the first two NULL | `int`, 0 for success |
| `MSPLogout` | none | `int`, 0 for success |
| `QISRBuildGrammar` | kind, content, both text; length (`unsigned int`); settings, text; callback; `void *` handed to the callback | `int`, 0 for success |
| its callback | error (`int`), text with the grammar's name, the `void *` | `int` |
| `QISRSessionBegin` | list of grammars, text, NULL here; settings, text; -> error (`int *`) | text: the name of the session, for all later calls |
| `QISRAudioWrite` | session, text; sound (`const void *`); length in bytes (`unsigned int`); state (`int`); -> where the speech stands (`int *`); -> how the recognition stands (`int *`) | `int`, 0 for success |
| `QISRGetResult` | session, text; -> how the recognition stands (`int *`); wait, `int`, 0 here; -> error (`int *`) | text, or NULL if there is none yet |
| `QISRSessionEnd` | session, reason, both text | `int`, 0 for success |

| Number | Where the speech stands | How the recognition stands |
|---|---|---|
| 0 | no speech yet | a piece of the answer is ready |
| 1 | in the speech | nothing recognized |
| 2 | -- | still working |
| 3 | the speech is over | not used any more |
| 4 | no speech came in time | speech was noticed |
| 5 | error | complete |
| 6 | the speech was too long | too much computing time |

</details>

The exact declarations are in iFLYTEK's header files `qisr.h`, `msp_cmn.h` and `msp_types.h`, which come with its package and lie in `include` of the maker's public package.

### The answer

The answer is XML. `voice_control` accepts it only if it is longer than 250 bytes. It takes the text between the first `<focus>` and the first `</focus>`, puts a blank for each `|`, and the number between the first `<confidence>` and the first `</confidence>`.
This number, 0 to 100, says how certain the recognizer is. If it is below the wanted one, the phrase counts as not understood. The order of the two does not matter, and nothing else in the text is read.

### The memory behind `whole_result`

The program looks at the pointer `whole_result` itself, not only at the text behind it. So your wrapper must treat it as the original does. **It must never be NULL,** because the program measures the length of the text at once in every case but one, and NULL would end it. The library owns the text, so the program must not free it.

The original handles the memory like this. At first `whole_result` points to a text of one blank. Each `create_asr_engine` that succeeds frees the library's old buffer and takes a new one of 4096 zero bytes, but leaves `whole_result` as it was. Only a piece of an answer lets it point to the new buffer, which grows if it must.

After judging, the program sets `whole_result` to an empty text of its own. If it finds that very text again after the next request, by its address and not by its content, there was "no answer at all". The first request without an answer meets the one blank instead, so it is reported as low confidence.

**If your program links the original library, set `whole_result` yourself before each request, after `create_asr_engine`.** When the time ran out, `delete_asr_engine` still collects the late answer and lets `whole_result` point to it. The next `create_asr_engine` then frees that memory. The original program sets the pointer only before `delete_asr_engine`, so it can afterwards read freed memory.

### Other habits of the original library

Three more habits matter to a program that links the original. A wrapper of your own should do better:

- **Failure of `create_asr_engine`:** it prints the reason but sets no return value, so the number that comes back is left to chance. In yours return a number other than 0.
- **Refused sound:** `demo_xf_mic` only prints the error, for example an expired number. `whether_finised` stays 0, so the program records until its time is up. In yours set it to 1.
- **Fixed places:** 119 bytes for each of the three paths, `fo|` included, 19 for the lexicon's name and 17 for the application number. Longer texts are written past their end, so keep the paths short.

How this is known: the maker's `voice_control.cpp` and header files; the wrapper's texts and machine code; the grammar file on the robot, restated. None of it was run.

## Other models and unused files

The remaining files serve single examples, or nothing at all. Three of them are needed, the hand model and the two files of the tracker, and all three are public:

| File | Get it from | Needed for |
|---|---|---|
| `hand_landmarker.task` | [Google](../overview/references.md#google-hand-landmarker-model), float16, version 1 | gesture mode of the phone app, example `hand_detect` |
| `nanotrack_backbone_sim.onnx`, `nanotrack_head_sim.onnx` | [SiamTrackers](../overview/references.md#siamtrackers-nanotrack-source), folder `NanoTrack/models/nanotrackv2`, commit `248663fde6bf7c40190cf10ee396d5662919ecd3`; equal by checksum | examples `kcf` and `vllm_track` |

The face, body and hand examples use further models of MediaPipe. These come inside its Python package, so installing `mediapipe` is enough. The robot has 0.10.9; [which versions you can still get](commissioning-container.md#3-python-packages) for this processor is told with the other Python packages.

Leave these files out, because nothing on the robot uses them:

| File | What it is |
|---|---|
| `gesture_recognizer.task`, `classifier.tflite`, `detector.tflite`, `deeplabv3.tflite` | models for hand signs, picture classes, objects and outlines, by their names (inferred) |
| `FastSAM-x.pt` | outlines objects in a picture; only the maker's public code uses it |
| three `nanotrack_*.engine` | the tracker for NVIDIA's TensorRT, which the container lacks; `.engine` files run only on the kind of processor that they were made on |
| `palm_detection_full_inf_post_192x192.onnx`, `hand_landmark_sparse_Nx3x224x224.onnx` | find a palm and the joints of a hand, by their names |
| `libaiui.so`, `lib/x64` | libraries for 64-bit PCs |
| `libOrbbecSDK.so`, `libAngstrongCameraSdk.so` | libraries for depth cameras of other makes |
| the folders `~/third_party_ros2/yolo` and `~/third_party_ros2/data` | the maker's workbench for detection models |

The workbench is still worth a look, because it shows how the maker made the models. In `yolo` lie `best.pt`, `best_garbage_11.pt`, `best_garbage_26.pt`, `best_garbage_640.pt`, `best_traffic_11.pt`, `best_traffic_26.pt`, `yolo26n.pt`, `yolo26s.pt`, and scripts to train, convert and try them. In `data` lie starting models, ten sample pictures with marks, and scripts that turn marks into YOLO's form.

Sound files, stored motions and 3-D shapes are data, not programs. What they must contain is on [voice helpers](maker-libraries-voice-helpers.md), [stored motion files](stored-motion-files.md) and [robot description](robot-description.md).

How this is known: sizes and checksums of the files and a search of the maker's programs for their names. The checksum of the robot's hand model was not read; its size is that of Google's file.

## Programs inside bought parts

Not all closed software lies on the computer. The lidar, the camera, the servos and the voice units run programs of their own, which come with the part and which you cannot make. What counts for you is what each part says on its cable. The control board is the exception: you can write its program again.

| Part | Program inside | What a rebuilder must know |
|---|---|---|
| lidar | LDROBOT's; the version is not reported in its packets | buy the model named on [lidar and camera](lidar-and-camera-integration.md); the [packets](../api/lidar-serial-protocol.md) are what counts |
| depth camera | firmware 2.0.8 on the examined robot | it can be replaced through the library, but no file for it was found in public. Leave it alone. A camera bought today may have another version. How they differ is not known; the driver's document says only that 1.7.3 does not follow a [nearest distance](../hardware/depth-camera.md#settings) of 150 to 300 mm |
| servos | Hiwonder's; unknown version | the [bus protocol](../api/servo-bus-protocol.md) is what counts; set them up as on [servo set-up](servo-setup.md) |
| voice units | wake word and phrases are part of the firmware | the box must send the numbers listed on [voice helpers](maker-libraries-voice-helpers.md#the-wonderecho-pro-wonderechoproport). None of the maker's three public firmware files does, so [make your own](voice-devices.md#make-its-firmware) |
| control board | Hiwonder's; a published file is of doubtful fit | write it again: [control board firmware](control-board-firmware-design.md) |

How this is known: the pages linked in the table; the camera's firmware number is on [depth camera](../hardware/depth-camera.md).

## The phone app and the PC program

The last two closed programs do not run on the robot at all. The phone app WonderNex and the Windows program RoSpider Terminal drive the robot from outside, and it walks without them. A program of your own can do their work if it sends the same messages, which are all on [phone app and PC program](phone-app-and-pc-program.md).

## Check your copy

These tests tell a wrong replacement from a right one before the whole robot depends on it. The first three rows need neither a robot nor a voice unit, only the container. The last three need the six-microphone array. The package `speech` has [tests of its own](speech-package.md#check-your-copy).

No row moves the robot, unless the program `voice_control_move` runs beside `voice_control` and obeys "go forward". So end it, or put the robot on a stand that keeps its feet off the floor. A replacement for the phone app has [a test of its own](phone-app-and-pc-program.md#check-your-copy).

| Replacement | Test | Expected |
|---|---|---|
| a detection model | read `metadata.yaml` | `task` `obb` for waste cards, else `detect`; `imgsz` twice the size; class list as above |
| a detection model | load it with OpenVINO and print the shapes | those of the table under [pictures in, boxes out](#pictures-in-boxes-out) |
| hand model, tracker files | `sha256sum` | the values in the folded table under [what to do with each file](#what-to-do-with-each-file) |
| `best_garbage_26` | show a card, turn it by 30 degrees | the same class, the angle changed by about 30 |
| the offline wrapper | give it a grammar file with a broken first line | `initial_asr_paramers` returns false with the reason `build_grammer_error`; the original can return true |
| the offline wrapper | call `voice_control`'s service twice in silence | `fail` both times, and the program still runs. The reason is `no_valid_sound error` both times if your program counts a blank as no answer, as [advised](voice-programs.md#the-recognizer-voice_control). The original program gives the reason of low confidence the first time; no program reads it |
| `voice_control` with its own recognizer | say "go forward" | `result` `ok`, `text` `go forward` |

How this is known: expected values from the sections above; no replacement was run.

## What a rebuild should not copy

Some behavior of the originals is a fault, and nothing else depends on it:

- The [faults of the package `speech`](speech-package.md#what-a-rebuild-should-not-copy), and that it is a compiled file for each kind of computer; plain Python does the same.
- The wrapper's missing return value, its grammar errors that nobody looks at, its waits without a limit, and its fixed places for texts ([habits of the original library](#other-habits-of-the-original-library)).
- Three settings of iFLYTEK's wrapper that name folders of another company's robot; the program overwrites them.

## What it must copy to stay compatible

Other programs lean on these points, so a replacement that changes one breaks something elsewhere:

- The order of the model classes, the folder names of the models, and the kind of boxes.
- The names and the order of arguments in the package `speech`, and that `tts` and `play_audio` return only when the sound is over, because `tts_node` reports the end from it.
- The phrases of the spoken commands letter by letter, because the walking part of the voice programs compares the text.

**Next:** [depth camera library and USB protocol](depth-camera-library.md), the largest piece, or [helper scripts](helper-scripts.md) if you take the ready library. The programs that call the speech parts are on [large-model programs](large-model-programs.md) and [voice programs](voice-programs.md).

## Open questions

Most of what is missing concerns speech and the maker's own trained models. None of it stops the robot from walking, mapping or seeing.

<!-- BEGIN GENERATED unknowns files=data/software/closed-libraries.yaml -->
_No value in the records entered so far is marked unknown._
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The models of everyday objects:** `sha256sum` of the `.bin` files below `yolo_detect/models` in the container. Compare them with those of your own export; equal files show that the robot's models are the public ones.
- TODO(robot-on): **Detection models:** put ten of the maker's cards in front of the camera one after the other, note the class and score that each model gives, and photograph the cards. This gives a figure for a trained replacement to reach.
- TODO(ask-maker): **Detection models:** whether the pictures used for training, or the printed cards as a file, can be had.
- TODO(ask-maker): **What to do with each file:** whether the MIT license of the public repository covers the compiled files in it.
- TODO(robot-on): **Spoken commands without the network:** the text of one answer of the recognizer, to see all fields of its XML.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>23 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>9 places cited</summary>

  - src/driver/kinematics/kinematics/kinematics.so
  - src/driver/arm_kinematics/arm_kinematics/forward_kinematics.so
  - src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so
  - src/xf_mic_asr_offline/lib/arm64/libmsc.so
  - src/xf_mic_asr_offline/CMakeLists.txt
  - src/xf_mic_asr_offline/lib/arm64/liboffline_record_lib.so
  - src/xf_mic_asr_offline/src/voice_control.cpp
  - src/xf_mic_asr_offline/lib/x64/libaiui.so
  - src/example/example/mediapipe_example/include/hand_detect.py model_path

  </details>

- [Hiwonder's manual, chapter 7](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/7_ROS+Machine_Learning_Course.html) ([details](../overview/references.md#maker-manual-chapter-7)): section 7.2.4
- [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-9))
  - section 9.3
  - section 9.3.2
- [Hiwonder's six-microphone package](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#xf_mic.zip) ([details](../overview/references.md#maker-ring-microphone-package))
- [MentorPi code](https://github.com/Hiwonder/MentorPi-ROS/tree/MentorPi-M1) ([details](../overview/references.md#maker-mentorpi-source))
  - section "large_models/large_models/speech_pkg"
  - section "large_models/large_models/speech_pkg/speech/resources"
  - section "large_models/large_models/speech_pkg/speech/jetson_orin"
- [ROSOrin code](https://github.com/Hiwonder/ROSOrin/tree/ROS1) ([details](../overview/references.md#maker-rosorin-source))
- [Forum topic 542: closed libraries](https://forum.hiwonder.com/t/rospider-ros2-ultimate-kit-request-for-source-code-x86-64-builds-of-precompiled-modules/542) ([details](../overview/references.md#maker-forum-topic-542))
- [iFLYTEK speech library manual](https://www.xfyun.cn/doc/mscapi/Windows&Linux/wlapi.html) ([details](../overview/references.md#iflytek-msc-api-documentation))
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-ros2-driver-source))
- [Aurora 930 driver for PCs](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-x86_64-0.2.10-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-driver-x86-64))
- [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([details](../overview/references.md#deptrum-aurora-900-sdk-guide))
- [MediaPipe](https://github.com/google-ai-edge/mediapipe/tree/v0.10.9) ([details](../overview/references.md#google-mediapipe-source))
- [Ultralytics 8.4.10](https://github.com/ultralytics/ultralytics/tree/v8.4.10) ([details](../overview/references.md#ultralytics-source))
- [Ultralytics YOLO manual](https://docs.ultralytics.com/) ([details](../overview/references.md#ultralytics-documentation))
- [FastSAM](https://github.com/CASIA-LMC-Lab/FastSAM) ([details](../overview/references.md#casia-fastsam-source))
- [Hand gesture recognition with ONNX](https://github.com/PINTO0309/hand-gesture-recognition-using-onnx) ([details](../overview/references.md#pinto0309-hand-gesture-source)): section "model"
- [NanoTrack](https://github.com/HonglinChu/SiamTrackers/tree/master/NanoTrack) ([details](../overview/references.md#siamtrackers-nanotrack-source)): section "NanoTrack/models/nanotrackv2"
- [Orbbec camera driver](https://github.com/orbbec/OrbbecSDK_ROS2/tree/main) ([details](../overview/references.md#orbbec-sdk-ros2-source))
- [Community copy with the camera library 1.1.22](https://github.com/gitwangkai/Haier_robot_ws) ([details](../overview/references.md#gitwangkai-aurora-930-library-copy)): folder samples/bin
- [MicroROS code](https://github.com/Hiwonder/MicroROS/tree/main/large_models/speech_pkg) ([details](../overview/references.md#maker-microros-source))
  - section "large_models/speech_pkg/speech/jetson_orin"
  - section "large_models/speech_pkg/speech/x86"
  - section "large_models/speech_pkg/speech/resources"
- [Snowboy](https://github.com/Kitt-AI/snowboy) ([details](../overview/references.md#kitt-ai-snowboy-source))
  - section "resources/common.res"
  - section "resources"
- [Silero VAD](https://github.com/snakers4/silero-vad/tree/v5.1.2) ([details](../overview/references.md#silero-vad-source)): section "src/silero_vad/data/silero_vad.jit"
- [Hand landmarker model](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task) ([details](../overview/references.md#google-hand-landmarker-model))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
