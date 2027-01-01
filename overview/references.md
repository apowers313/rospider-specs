<!--
title: References
description: "Data sheets, manuals, the maker's material and source code -- the edition read, its terms, and which pages cite it."
part: overview
status: draft
order: 8
group: For looking things up and contributing
-->
# References

Outside documents and code supply much of what this spec says beyond the readings of the examined robot, such as the limits of a part or
the circuit of the control board. They come from the maker (Hiwonder), from the makers of the parts, from open-source projects and from
other owners of the robot. The other pages link to an entry here for each document they use, so you can check a value at its source.
Before you rely on a source, look at two things in its entry: which edition was read, because yours may say something else, and which
board or part it describes, because some are about a relative of the one in your robot.

What this page rests on: somebody opened every link on the day that its entry names, 2026-12-28 or 2026-12-29. A link may have
died or changed since then. Opened does not always mean read to the end; where only a part was read, the entry says so.

The drawing shows the way from a fact to the document behind it, and the way back from a document to every page that uses it.

```mermaid
flowchart LR
  fact["A fact<br/>on a page"] -- "foot of the page" --> list["That page's list<br/>'References'"]
  list -- "'details'" --> entry["Entry on<br/>this page"]
  fact -- "id in an<br/>Evidence column" --> entry
  entry -- "'What'" --> document["The document<br/>itself"]
  entry -- "'Cited by'" --> pages["All pages<br/>that use it"]
```

## How to get from a fact to its source

Take one value and follow it. The page [servo bus protocol](../api/servo-bus-protocol.md) says that one count, the unit of a
servo's position, is 0.24 degrees. At the foot of that page, "References" lists the documents behind it. One of them is "Servo bus
protocol", the maker's description. Folded below it are the places in it that were used, "section 4" among them.

The word "details" behind the title brings you to the entry on this page, [`maker-servo-bus-protocol`](#maker-servo-bus-protocol). That
heading is the document's id. Columns named "Evidence" and the data files use the id in place of a title; `maker-code`, for example,
stands for the maker's public code.

In the entry, "What" links to the document and "Edition read" says which edition to compare with yours. "Covers" tells what the document
is good for and what to beware of, for example that the only copy found was a reseller's. Now open the document at section 4, and you
can check the 0.24 degrees yourself.

The entry also leads back into this spec. "Describes" names the parts that the document is about, and "Cited by" the pages that rest on
it. So if you find a newer edition or an error in a document, these lines show which pages to check.

## Links that can mislead you

Not every link leads straight to the right document. Many of the maker's files lie in shared Google Drive folders, so such a link can
open a folder instead of a file. The part of the address after `#` is then the name of the file to look for.

Other links open the right file, but for another board. Entries called "Sister board" or "Lite board" describe relatives of the
ROSpider's control board, the board that drives the servos. Their circuits are different, so do not wire by them;
[conventions](conventions.md#facts-from-the-control-board-family) says what they can still tell you. Some of these entries, and the
one of the ROSpider's own [firmware file](#maker-control-board-firmware), link to firmware, the program inside a board. It is listed for reading only:

<!-- BEGIN GENERATED hazards id=flashing-control-board form=short -->
- HAZARD: Do not write firmware to the control board, not even the file that the maker publishes for the ROSpider. ([full text](../hardware/control-board.md#firmware-start-up-mode-and-recovery))
<!-- END GENERATED -->

## The documents to know first

If you want to read only a few documents, begin with these five. Between them they cover the use of the robot, its programs, the control
board and the servos. Each is strong on one subject and has one weakness, so the table names both.

| Document | Open it to learn | Keep in mind |
|---|---|---|
| [Hiwonder's manual](#maker-manual) | How the maker means the robot to be used | It contradicts the robot in places |
| [Hiwonder's code](#maker-code) | What the robot's ROS 2 programs do | The programs on the examined robot differ from it in places |
| [Hiwonder's schematic](#maker-schematic) | How the control board is wired | The board as built can differ, so confirm with a meter before you wire |
| [Hiwonder's firmware file](#maker-control-board-firmware) | How the control board answers commands | The examined board probably runs another version (inferred) |
| [Servo bus protocol](#maker-servo-bus-protocol) | How to talk to the servos directly | Its text does not name the servo models |

The third column is why none of them settles a question about your robot alone. Where one of them disagrees with a reading on the robot,
trust the reading. [Conventions](conventions.md#when-sources-disagree) says which source wins when only documents disagree, and
[known problems](known-problems.md#sources-that-disagree) lists the points that are still open.

## What you may do with a document

Reading a document is one thing, copying from it another, because most of them belong to others. The line "Terms found" in an entry gives
the license that was seen on the document. "None found" means that no license was seen; it is not a permission to copy.

For the same reason this repository links to the documents and stores none of them, with one exception. From [Hiwonder's code](#maker-code), which
has an open license (MIT), it prints or keeps interface definitions unchanged, with credit. In that entry the line "How this spec uses it" says
"copied". Elsewhere the line says "restated" if the facts are given in this spec's own words, or "redrawn" if connections are shown in new
drawings and tables. An entry without the line is only linked. [NOTICE](../NOTICE.md) says what this repository does with each kind of
material.

## Reference

The complete list comes twice. Use "By kind" if you know what a document is called; its links open the document itself, and the word
"details" behind a title leads to the entry. Use "Details" if you have an id from an Evidence column; it holds the entries, sorted by id.

<!-- BEGIN GENERATED reference-list -->
## By kind

[Data sheets](#data-sheets) (48) | [Reference manuals](#reference-manuals) (5) | [Application notes](#application-notes) (2) | [Standards](#standards) (1) | [Software documentation](#software-documentation) (45) | [Hiwonder's publications](#hiwonders-publications) (72) | [Product pages](#product-pages) (19) | [Source code](#source-code) (101) | [Firmware files](#firmware-files) (4) | [Forums and community pages](#forums-and-community-pages) (42)

### Data sheets

- [1N4148 data sheet](https://www.vishay.com/docs/81857/1n4148.pdf) -- [details](#vishay-1n4148-data-sheet)
- [1N5819 data sheet](https://www.vishay.com/docs/88525/1n5817.pdf) -- [details](#vishay-1n5819-data-sheet)
- [ABM8 data sheet](https://abracon.com/Resonators/abm8.pdf) -- [details](#abracon-abm8-data-sheet)
- [AON6403 data sheet](https://www.aosmd.com/sites/default/files/res/datasheets/AON6403.pdf) -- [details](#aos-aon6403-data-sheet)
- [Aurora 930 specification](https://www.deptrum.com/uploads/website/2026/10/d5ca0db15257d5bbcfced93d8b3a7d96.pdf) -- [details](#deptrum-aurora-930-data-sheet)
- [BAT54S data sheet](https://www.onsemi.com/download/data-sheet/pdf/bat54slt1-d.pdf) -- [details](#onsemi-bat54s-data-sheet)
- [BSMD0603 data sheet](https://datasheet.lcsc.com/datasheet/pdf/ca67730244617a3b515eb1bfee0f8944.pdf) -- [details](#bhfuse-bsmd0603-data-sheet)
- [BZT52B3V3JS data sheet](https://datasheet.lcsc.com/datasheet/pdf/8004cd9b9d8e2ee9283ba07adaa53920.pdf) -- [details](#mcc-bzt52b3v3js-data-sheet)
- [C&K slide switch catalog](https://www.farnell.com/datasheets/1851186.pdf) -- [details](#ck-slide-switches-data-sheet)
- [CD74HC126 data sheet](https://www.ti.com/lit/ds/symlink/cd74hc126.pdf) -- [details](#ti-cd74hc126-data-sheet)
- [CH9102 data sheet](https://akizukidenshi.com/goodsaffix/ch9102.pdf) -- [details](#wch-ch9102-data-sheet)
- [CI1302 data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20250312/A2B8D7B94FED1AA041D797E19C07503C.pdf) -- [details](#chipintelli-ci1302-data-sheet)
- [HTS-20H manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view) -- [details](#maker-hts-20h-user-manual)
- [HX-12H manual](https://drive.google.com/file/d/1r_L8-aj1H0S94IMv0RAg3v7i0OkexT0r/view) -- [details](#maker-hx-12h-user-manual)
- [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) -- [details](#maker-hx-35h-user-manual)
- [INA3221 data sheet](https://www.ti.com/lit/ds/symlink/ina3221.pdf) -- [details](#ti-ina3221-data-sheet)
- [IP2723T data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20210701/C2838875_666915D3270A55C14E1355E28560FD2D.pdf) -- [details](#injoinic-ip2723t-data-sheet)
- [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) -- [details](#nvidia-jetson-nano-module-data-sheet)
- [JST PH data sheet](https://www.jst-mfg.com/product/pdf/eng/ePH.pdf) -- [details](#jst-ph-connector-data-sheet)
- [JST SM data sheet](https://www.jst-mfg.com/product/pdf/eng/eSM.pdf) -- [details](#jst-sm-connector-data-sheet)
- [JST XH data sheet](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf) -- [details](#jst-xh-connector-data-sheet)
- [JST ZH data sheet](https://www.jst-mfg.com/product/pdf/eng/eZH.pdf) -- [details](#jst-zh-connector-data-sheet)
- [KEMET T52X data sheet](https://content.kemet.com/datasheets/KEM_T2076_T52X-530.pdf) -- [details](#kemet-t52x-data-sheet)
- [KH-SK22F12 drawing](https://www.kinghelm.net/upload/file/20231220/KH-SK22F12-G5-8.jpg) -- [details](#kinghelm-kh-sk22f12-data-sheet)
- [LD06 data sheet](https://www.inno-maker.com/wp-content/uploads/2020/11/LDROBOT_LD06_Datasheet.pdf) -- [details](#ldrobot-ld06-data-sheet)
- [LD19 data sheet](https://ws.dfrobot.com.cn/Fi2C_5ICX6v1yCkN1mJls6WYbLvt) -- [details](#ldrobot-ld19-data-sheet)
- [Littelfuse mini blade fuse sheet](https://cdn-reichelt.de/documents/datenblatt/C400/297-SERIES_ENG_TDS.pdf) -- [details](#littelfuse-mini-blade-fuse-data-sheet)
- [MF-NSMF data sheet](https://www.bourns.com/docs/product-datasheets/mf-nsmf.pdf) -- [details](#bourns-mf-nsmf-data-sheet)
- [MLT-8530 data sheet](https://datasheet.lcsc.com/datasheet/pdf/429a3f1176f34fa8b02d5f08c113d47d.pdf) -- [details](#huaneng-mlt-8530-data-sheet)
- [Molex 5264 specification](https://www.farnell.com/datasheets/2649112.pdf) -- [details](#molex-5264-product-specification)
- [NCEP3040Q data sheet](https://www.ncepower.com/upload/cn/propdf/NCEP3040Q.pdf) -- [details](#nce-ncep3040q-data-sheet)
- [PJ-002BH data sheet](https://www.sameskydevices.com/product/resource/pj-002bh.pdf) -- [details](#same-sky-pj-002bh-data-sheet)
- [PTS636 data sheet](https://www.farnell.com/datasheets/3763518.pdf) -- [details](#ck-pts636-data-sheet)
- [QMI8658A data sheet](https://www.qstcorp.com/upload/pdf/202512/13-52-25%20QMI8658A%20Datasheet%20Rev%20D.pdf) -- [details](#qst-qmi8658a-data-sheet)
- [RT8289 data sheet](https://datasheet.lcsc.com/datasheet/pdf/c3455a27dfb24f219663e32814420378.pdf) -- [details](#richtek-rt8289-data-sheet)
- [RT9013 data sheet](https://datasheet.lcsc.com/datasheet/pdf/3e4c0e97f96a4457b99f132edf047652.pdf) -- [details](#richtek-rt9013-data-sheet)
- [SMBJ3V3 data sheet](https://www.vishay.com/docs/88940/smbj3v3.pdf) -- [details](#vishay-smbj3v3-data-sheet)
- [SRP1038A data sheet](https://www.bourns.com/docs/product-datasheets/srp1038a.pdf) -- [details](#bourns-srp1038a-data-sheet)
- [SRP7028A data sheet](https://www.bourns.com/docs/product-datasheets/srp7028a.pdf) -- [details](#bourns-srp7028a-data-sheet)
- [STL-19P data sheet](https://files.waveshare.com/wiki/D500-LiDAR-Kit/LDROBOT_STL-19P_Datasheet_EN_v1.0%281%29.pdf) -- [details](#ldrobot-stl-19p-data-sheet)
- [STM32F407 data sheet](https://www.st.com/resource/en/datasheet/stm32f407vg.pdf) -- [details](#st-stm32f407-data-sheet)
- [STM32F407 errata](https://www.st.com/resource/en/errata_sheet/es0182-stm32f405407xx-and-stm32f415417xx-device-errata-stmicroelectronics.pdf) -- [details](#st-stm32f407-errata)
- [SY8370 data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20220608/B389CA32428F9CEBE4B8F771CB04F503.pdf) -- [details](#silergy-sy8370-data-sheet)
- [TB004-508 data sheet](https://www.sameskydevices.com/product/resource/tb004-508.pdf) -- [details](#same-sky-tb004-508-data-sheet)
- [TPPRTR5V0U2X data sheet](https://datasheet.lcsc.com/datasheet/pdf/27ac79c1e80769f3413a08a3d61a3be6.pdf) -- [details](#tech-public-tpprtr5v0u2x-data-sheet)
- [TPS2051C data sheet](https://www.ti.com/lit/ds/symlink/tps2051c.pdf) -- [details](#ti-tps2051c-data-sheet)
- [UJ2-A-HR-G-V-TH data sheet](https://www.sameskydevices.com/product/resource/uj2-a-hr-g-v-th.pdf) -- [details](#same-sky-uj2-a-hr-g-v-th-data-sheet)
- [USB4105 drawing](https://gct.co/files/drawings/usb4105.pdf) -- [details](#gct-usb4105-drawing)

### Reference manuals

- [Cortex-M4 programming manual](https://www.st.com/resource/en/programming_manual/pm0214-stm32-cortexm4-mcus-and-mpus-programming-manual-stmicroelectronics.pdf) -- [details](#st-cortex-m4-programming-manual)
- [Jetson Nano developer kit user guide](https://developer.download.nvidia.com/embedded/L4T/r32-3-1_Release_v1.0/Jetson_Nano_Developer_Kit_User_Guide.pdf) -- [details](#nvidia-jetson-nano-developer-kit-user-guide)
- [LD19 development manual](https://elecrow.com/download/product/SLD06360F/LD19_Development%20Manual_V2.3.pdf) -- [details](#ldrobot-ld19-development-manual)
- [STM32F407 reference manual](https://www.st.com/resource/en/reference_manual/dm00031020-stm32f405-415-stm32f407-417-stm32f427-437-and-stm32f429-439-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf) -- [details](#st-stm32f407-reference-manual)
- [Tegra X1 white paper](https://images.nvidia.com/content/pdf/tegra/Tegra-X1-whitepaper-v1.0.pdf) -- [details](#nvidia-tegra-x1-white-paper)

### Application notes

- [STM32 boot mode note (AN2606)](https://www.st.com/resource/en/application_note/cd00167594-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf) -- [details](#st-stm32-boot-mode-application-note)
- [STM32 serial loader note (AN3155)](https://www.st.com/resource/en/application_note/cd00264342-usart-protocol-used-in-the-stm32-bootloader-stmicroelectronics.pdf) -- [details](#st-stm32-usart-bootloader-application-note)

### Standards

- [REP 2000, ROS 2 releases](https://github.com/ros-infrastructure/rep/blob/master/rep-2000.rst) -- [details](#ros-rep-2000-standard)

### Software documentation

- [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) -- [details](#deptrum-aurora-900-sdk-guide)
- [Chipintelli's firmware web site](https://aiplatform.chipintelli.com/home/index.html) -- [details](#chipintelli-voice-platform)
- [Docker daemon manual](https://docs.docker.com/reference/cli/dockerd/) -- [details](#docker-daemon-documentation)
- [Docker Engine 20.10 release notes](https://docs.docker.com/engine/release-notes/20.10/) -- [details](#docker-engine-release-notes)
- [docker image import](https://docs.docker.com/reference/cli/docker/image/import/) -- [details](#docker-image-import-documentation)
- [docker run](https://docs.docker.com/reference/cli/docker/container/run/) -- [details](#docker-container-run-documentation)
- [Docker shared folders](https://docs.docker.com/engine/storage/bind-mounts/) -- [details](#docker-bind-mounts-documentation)
- [Fast DDS manual](https://fast-dds.docs.eprosima.com/en/2.6.x/) -- [details](#eprosima-fast-dds-documentation)
- [Fast DDS shared memory](https://fast-dds.docs.eprosima.com/en/v2.6.8/fastdds/transport/shared_memory/shared_memory.html) -- [details](#eprosima-fast-dds-shared-memory-documentation)
- [Hand landmarker model](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task) -- [details](#google-hand-landmarker-model)
- [iFLYTEK speech library manual](https://www.xfyun.cn/doc/mscapi/Windows&Linux/wlapi.html) -- [details](#iflytek-msc-api-documentation)
- [Jetson container mounts](https://github.com/NVIDIA/libnvidia-container/blob/jetson/design/mount_plugins.md) -- [details](#nvidia-container-mount-plugins-documentation)
- [Jetson header set-up guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/hw_setup_jetson_io.html) -- [details](#nvidia-jetson-expansion-header-guide)
- [Jetson identity memory layout](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/jetson_eeprom_layout.html) -- [details](#nvidia-jetson-eeprom-layout)
- [Jetson Linux developer guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/index.html) -- [details](#nvidia-jetson-linux-developer-guide)
- [Jetson Linux R32.7.5 page](https://developer.nvidia.com/embedded/linux-tegra-r3275) -- [details](#nvidia-jetson-linux-r3275-package)
- [Jetson Linux R32.7.6 release notes](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/pdf/Jetson_Linux_Release_Notes_R32.7.6_GA.pdf) -- [details](#nvidia-jetson-linux-release-notes)
- [Jetson Nano bring-up guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/adaptation_and_bringup_nano.html) -- [details](#nvidia-jetson-nano-bring-up-guide)
- [Jetson Nano power guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/power_management_nano.html) -- [details](#nvidia-jetson-nano-power-guide)
- [kernel notes on pins in sysfs](https://www.kernel.org/doc/Documentation/gpio/sysfs.txt) -- [details](#linux-kernel-gpio-sysfs)
- [MAX77620 kernel description](https://www.kernel.org/doc/Documentation/devicetree/bindings/mfd/max77620.txt) -- [details](#linux-max77620-binding)
- [MoveIt 2 manual](https://moveit.picknik.ai/humble/index.html) -- [details](#moveit2-documentation)
- [Nav2 manual](https://docs.nav2.org/rolling/index.html) -- [details](#nav2-documentation)
- [NoMachine support dates](https://kb.nomachine.com/AR06P00985) -- [details](#nomachine-product-lifecycle)
- [NVIDIA Container Toolkit manual](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/index.html) -- [details](#nvidia-container-toolkit-documentation)
- [NVIDIA's card image for the Nano](https://developer.nvidia.com/jetson-nano-sd-card-image) -- [details](#nvidia-jetpack-461-card-image)
- [NVIDIA's list of Jetson documents](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/downloads.html) -- [details](#nvidia-jetson-document-list)
- [NVIDIA's packages of R32.7.6](https://repo.download.nvidia.com/jetson/t210) -- [details](#nvidia-l4t-r3276-packages)
- [ONNX Runtime manual](https://onnxruntime.ai/docs/) -- [details](#onnxruntime-documentation)
- [OpenCV package record](https://pypi.org/project/opencv-contrib-python/) -- [details](#opencv-contrib-python-package-record)
- [OpenRouter quickstart](https://openrouter.ai/docs/quickstart) -- [details](#openrouter-api-documentation)
- [pySerial manual](https://pyserial.readthedocs.io/en/latest/) -- [details](#pyserial-documentation)
- [PyTorch 2.2 manual](https://docs.pytorch.org/docs/2.2/) -- [details](#pytorch-documentation)
- [ROS 2 Fast DDS tutorial](https://github.com/ros2/ros2_documentation/blob/humble/source/Tutorials/Advanced/FastDDS-Configuration.rst) -- [details](#ros2-fast-dds-tutorial)
- [ROS 2 Humble documentation](https://github.com/ros2/ros2_documentation/tree/humble) -- [details](#ros2-humble-documentation)
- [ROS snapshots](http://wiki.ros.org/SnapshotRepository) -- [details](#ros-snapshot-repository-documentation)
- [ros2_control manual](https://control.ros.org/humble/index.html) -- [details](#ros2-control-humble-documentation)
- [rosbridge protocol](https://github.com/RobotWebTools/rosbridge_suite/blob/humble/ROSBRIDGE_PROTOCOL.md) -- [details](#robotwebtools-rosbridge-protocol)
- [RTS5411 kernel description](https://www.kernel.org/doc/Documentation/devicetree/bindings/usb/realtek%2Crts5411.yaml) -- [details](#linux-rts5411-binding)
- [TensorRT manual](https://docs.nvidia.com/deeplearning/tensorrt/latest/index.html) -- [details](#nvidia-tensorrt-documentation)
- [Ubuntu 18.04 release notes](https://documentation.ubuntu.com/release-notes/18.04/) -- [details](#canonical-ubuntu-18-04-release-notes)
- [Ubuntu 22.04 release notes](https://documentation.ubuntu.com/release-notes/22.04/) -- [details](#canonical-ubuntu-22-04-release-notes)
- [Ubuntu snapshots](https://snapshot.ubuntu.com/) -- [details](#canonical-ubuntu-snapshot-service)
- [Ultralytics YOLO manual](https://docs.ultralytics.com/) -- [details](#ultralytics-documentation)
- [Waveshare's Jetson Nano kit](https://www.waveshare.com/wiki/JETSON-NANO-DEV-KIT) -- [details](#waveshare-jetson-nano-dev-kit-documentation)

### Hiwonder's publications

- [BusLinker V3 manual](https://github.com/Hiwonder-docs/BusLinker-vite) -- [details](#maker-buslinker-v3-documentation)
- [Hiwonder's assembly videos](https://www.youtube.com/playlist?list=PLFbzd0m6AcmKRgvwlMZkxmDms8BGc_XYk) -- [details](#maker-assembly-videos)
- [Hiwonder's camera course folder](https://drive.google.com/drive/folders/170wPjYTfC_3B_QpXjIbL8LHh10Hh2qCQ) -- [details](#maker-camera-course-folder)
- [Hiwonder's computer installation guide](https://drive.google.com/drive/folders/1HM3E9xxl7PZJHqrnvMKtVOu6GwA3-yYU#ROSpider%20Controller%20Installation%20Guide.pdf) -- [details](#maker-control-board-installation-guide)
- [Hiwonder's depth camera introduction](https://drive.google.com/drive/folders/1bd7zg2JFq-uzFDHSLXaKPBB5euOoWMF-#1%20Introduction%20to%20Deptrum%20Depth%20Camera.pdf) -- [details](#maker-depth-camera-introduction)
- [Hiwonder's dimension drawing](https://cdn.shopify.com/s/files/1/0084/2799/5187/files/23_9e091d6f-2760-4c2a-b608-6fb70c047dba.jpg?v=1769676007) -- [details](#maker-dimension-drawing)
- [Hiwonder's display module manual](https://wiki.hiwonder.com/projects/OLED-Display-Module/en/latest/docs/1_OLED_Display_Module_Manual.html) -- [details](#maker-oled-module-manual)
- [Hiwonder's display module schematic](https://drive.google.com/drive/folders/1f4Pgdm6XijGD6d7hDXVE1p-5W8wsKSsq#OLED%20sensor%20schematic.pdf) -- [details](#maker-oled-module-schematic)
- [Hiwonder's download folder](https://drive.google.com/drive/folders/16146f_RCAapVrkL4OKF5-CwgUN1dSrgG?usp=sharing) -- [details](#maker-download-folder)
- [Hiwonder's download folder for the Orin robot](https://drive.google.com/drive/folders/1QyAc-yD6L8jeZ0Vc2YKaD2uVBy3EqQrz) -- [details](#maker-orin-download-folder)
- [Hiwonder's expansion board course](https://github.com/Hiwonder-docs/Jetson-Orin-Nano/blob/Offical-Version/source/docs/5_Hardware_Control_Course.md) -- [details](#maker-jetson-orin-nano-hardware-course)
- [Hiwonder's guide to the camera driver](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/2.Configuration_and_Usage_in_ROS.html) -- [details](#maker-aurora-930-ros-guide)
- [Hiwonder's hardware materials](https://drive.google.com/drive/folders/1SHBySUxUyhu8klCVsFCp_3jWskAuYuTP?usp=sharing) -- [details](#maker-hardware-materials-folder)
- [Hiwonder's Jetson Nano lesson](https://github.com/Hiwonder-docs/Jetson-Nano-Development-Board/blob/main/source/docs/1_Jetson_Nano_Basic_Lesson.md) -- [details](#maker-jetson-nano-basic-lesson)
- [Hiwonder's manual](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/) -- [details](#maker-manual)
- [Hiwonder's manual for the Orin robot](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-orin-nano-version/) -- [details](#maker-orin-manual)
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) -- [details](#maker-manual-chapter-1)
- [Hiwonder's manual, chapter 10](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/10_Movelt_&_Gazebo_Simulation.html) -- [details](#maker-manual-chapter-10)
- [Hiwonder's manual, chapter 11](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/11_Large_AI_Model_Course.html) -- [details](#maker-manual-chapter-11)
- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) -- [details](#maker-manual-chapter-2)
- [Hiwonder's manual, chapter 3](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/3_LiDAR_Course.html) -- [details](#maker-manual-chapter-3)
- [Hiwonder's manual, chapter 4](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/4_Camera_Basic_Lesson.html) -- [details](#maker-manual-chapter-4)
- [Hiwonder's manual, chapter 5](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/5_Mapping_and_Navigation_Course.html) -- [details](#maker-manual-chapter-5)
- [Hiwonder's manual, chapter 6](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/6_ROS+OpenCV_Course.html) -- [details](#maker-manual-chapter-6)
- [Hiwonder's manual, chapter 7](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/7_ROS+Machine_Learning_Course.html) -- [details](#maker-manual-chapter-7)
- [Hiwonder's manual, chapter 8](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/8_Robotic_Arm_Vision_Applications.html) -- [details](#maker-manual-chapter-8)
- [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) -- [details](#maker-manual-chapter-9)
- [Hiwonder's notice on the system image](https://drive.google.com/drive/folders/1QUbFZpGfYVjWeUPN7r8Nz1EgTxNAuO9s#Important%20Notice.pdf) -- [details](#maker-system-image-notice)
- [Hiwonder's page on the depth camera](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/1.Introduction_to_Depth_Camera.html) -- [details](#maker-aurora-930-introduction)
- [Hiwonder's PC program](https://drive.google.com/drive/folders/1bSe7b36dKtH4FgoWORtREqIzb5oGVoOl#RoSpider%20Terminal%20Setup%201.0.0.exe) -- [details](#maker-pc-program)
- [Hiwonder's phone program (Android)](https://drive.google.com/drive/folders/1SzHDghipgb-eiQit991knCaPnlXYtHrh#WonderNex-V1.1.3.apk) -- [details](#maker-android-app)
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) -- [details](#maker-schematic)
- [Hiwonder's servo folder](https://drive.google.com/drive/folders/1yaZ8iRYgWncdHPopioo7OYuHoGhrMxCi?usp=sharing) -- [details](#maker-servo-folder)
- [Hiwonder's six-microphone lesson](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#Voice%20Control%20Basic%20Lesson%20%28Ring%20Microphone%20Array%29.pdf) -- [details](#maker-ring-microphone-lesson)
- [Hiwonder's USB camera introduction](https://drive.google.com/drive/folders/11e-FhxtnCvKmplEkv_zn7u1UKFz-VsZ3#1.%20Monocular%20Camera%20Introduction.pdf) -- [details](#maker-usb-camera-introduction)
- [HTS-20H 3-D model](https://drive.google.com/drive/folders/1Jg3rr1bHqlsrXCy77NkF_iNH-kvabgvT#HTS-20H.stp) -- [details](#maker-hts-20h-3d-model)
- [HX-12H 3-D model](https://drive.google.com/drive/folders/18tfe3FYh8atPqspz2GA8Oftxx52cNQA0#0_DS-LH8A_stp.stp) -- [details](#maker-hx-12h-3d-model)
- [HX-35H 3-D model](https://drive.google.com/drive/folders/1_tpJxnGVpeM9kDzE4QAY48hutJIl4CJP#HX-35H.stp) -- [details](#maker-hx-35h-3d-model)
- [JetAcker manual: expansion board](https://github.com/Hiwonder-docs/JetAcker-vite/blob/main/content/jetacker-jetson-nano/docs/1.getting_ready.md) -- [details](#maker-jetacker-getting-ready)
- [JetHexa manual](https://github.com/Hiwonder-docs/JetHexa-vite) -- [details](#maker-jethexa-manual-source)
- [JetRover voice chapter](https://wiki.hiwonder.com/projects/JetRover/en/jetson-orin-nano/docs/9.Voice_Control_Course.html) -- [details](#maker-jetrover-voice-course)
- [Lite board: circuits explained](https://github.com/OPEN-SOURCE-UPIITA/C-ROS-Automodel_Car/blob/main/documentacion/RRCLite%20Schematic%20Explanation.pdf) -- [details](#maker-rrc-lite-schematic-explanation)
- [Lite board: hardware introduction](https://github.com/ZamesNg/Mentor_Pi_ROS2/blob/main/docs/hardware/%E7%AC%AC1%E8%8A%82%20RRCLite%E7%A1%AC%E4%BB%B6%E4%BB%8B%E7%BB%8D_V1.1.pdf) -- [details](#maker-rrc-lite-hardware-introduction)
- [Lite board: schematic](https://github.com/OPEN-SOURCE-UPIITA/C-ROS-Automodel_Car/blob/main/documentacion/RRCLite%20Schematic.pdf) -- [details](#maker-rrc-lite-schematic)
- [ROSOrin manual, chapter 1](https://github.com/Hiwonder-docs/ROSOrin-vite/blob/main/content/jetson-nano-version/docs/1_ROSOrin_User_Manual.md) -- [details](#maker-rosorin-manual)
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) -- [details](#maker-servo-bus-protocol)
- [Servo cable types](https://drive.google.com/drive/folders/1D73JTO6mecfFVXBRFmzTqvqdP-nhZKh3#Wire%20Specification.pdf) -- [details](#maker-servo-wire-specification)
- [Servo debugging board manual](https://drive.google.com/drive/folders/1aN-HyCQpXY6WlqDwE30ecHcXu8R1BxdS#Servo%20Debugging%20Board%20User%20Manual.pdf) -- [details](#maker-servo-debug-board-manual)
- [Servo debugging board schematic](https://drive.google.com/drive/folders/1QYqTrM3dYajJ5f5t7PsK_riE_VOobWUt#Schematic%20Diagram%20for%20Debugging%20Board.JPG) -- [details](#maker-servo-debug-board-schematic)
- [Servo driving circuit guide](https://drive.google.com/drive/folders/1nYdyOBrV4LQEjBDFGiHTb9yw-bD2LAx6#Servo%20Secondary%20Development-Driving%20Cuircuit%20Instruction%20.pdf) -- [details](#maker-servo-driving-circuit-guide)
- [Servo ID setting guide](https://drive.google.com/drive/folders/1QCxap8D4mqGYGRTbqA97uHhhzbMHkmtm#Servo%20ID%20Setting%20Method.pdf) -- [details](#maker-servo-id-setting-guide)
- [Sister board v1.1: circuits explained](https://drive.google.com/drive/folders/1TqwfYaTUUbAR0qwMXtI8T3rz0LooR8t5#2.%20ROS%20Robot%20Controller%20Schematic%20Explanation.pdf) -- [details](#maker-rrc-v1-1-schematic-explanation)
- [Sister board v1.1: hardware introduction](https://drive.google.com/drive/folders/1TqwfYaTUUbAR0qwMXtI8T3rz0LooR8t5#1.%20ROS%20Robot%20Controller%20Hardware%20Introduction.pdf) -- [details](#maker-rrc-v1-1-hardware-introduction)
- [Sister board v1.2: circuits explained](https://drive.google.com/drive/folders/1veQpjctcZdG6AKbEzQzA222D5pS6ygZm#2.%20ROS%20Robot%20Controller%20Schematic%20Explanation.pdf) -- [details](#maker-rrc-v1-2-schematic-explanation)
- [Sister board v1.2: hardware introduction](https://drive.google.com/drive/folders/1veQpjctcZdG6AKbEzQzA222D5pS6ygZm#1.%20ROS%20Robot%20Controller%20Hardware%20Introduction.pdf) -- [details](#maker-rrc-v1-2-hardware-introduction)
- [Sister board v1.2: IMU lesson](https://drive.google.com/drive/folders/1KHyzFXYtwhziyLUGY2UJh47ooNYSlke-#Lesson%205%20RRC%20QMI8658%20Accelerometer%20and%20Gyroscope%20Source%20Code%20Analysis.pdf) -- [details](#maker-rrc-qmi8658-lesson)
- [Sister board: 3-D model](https://drive.google.com/drive/folders/1g5qMTyI8g89oh4g0G07QECDzxdjJ-Bx-#STM32.stp) -- [details](#maker-rrc-3d-model)
- [Sister board: development course](https://wiki.hiwonder.com/projects/ROS-Robot-Control-Board/en/latest/docs/2_STM32_Development_Fundamentals.html) -- [details](#maker-rrc-development-course)
- [Sister board: download folder](https://drive.google.com/drive/folders/1XBL2pdDXOVoiNNGgitFoBGrAt86nP8Ex) -- [details](#maker-rrc-tutorial-folder)
- [Sister board: firmware and protocol](https://wiki.hiwonder.com/projects/ROS-Robot-Control-Board/en/latest/docs/3_RosRobot_Controller_Program_Analysis.html) -- [details](#maker-rrc-program-analysis)
- [Sister board: hardware course](https://wiki.hiwonder.com/projects/ROS-Robot-Control-Board/en/latest/docs/1_Controller_Hardware_Course.html) -- [details](#maker-rrc-hardware-course)
- [Sister board: loading a program](https://drive.google.com/drive/folders/1UEWBc_WsQfAEktpN9uxKva2REhd_cugR#Lesson%203%20Project%20Compilation%20and%20Download.pdf) -- [details](#maker-rrc-program-loading-lesson)
- [Sister board: schematic](https://drive.google.com/drive/folders/1TqwfYaTUUbAR0qwMXtI8T3rz0LooR8t5#Ros%20Robot%20ControllerV1.1.pdf) -- [details](#maker-rrc-schematic)
- [Sister board: serial protocol](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t#Lesson%2014%20RRC%20Communication%20Protocol%20with%20the%20Host%20Computer%20Analysis.pdf) -- [details](#maker-rrc-host-protocol)
- [Source of Hiwonder's camera pages](https://github.com/Hiwonder-docs/Aurora930-Pro) -- [details](#maker-aurora-930-documentation-source)
- [Source of Hiwonder's manual](https://github.com/Hiwonder-docs/ROSpider) -- [details](#maker-manual-source)
- [WonderEcho Pro command words](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#Command%20Word%20Broadcast%20Protocol%20English%20Template.xlsx) -- [details](#maker-wonderecho-pro-command-words)
- [WonderEcho Pro factory firmware folder](https://drive.google.com/drive/folders/1Na86By9er9Jj1_1YXz3sxAwePrIgSUcN) -- [details](#maker-wonderecho-pro-factory-firmware-folder)
- [WonderEcho Pro introduction](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#01%20Introduction%20to%20WonderEcho%20Pro.pdf) -- [details](#maker-wonderecho-pro-introduction)
- [WonderEcho Pro overview](https://wiki.hiwonder.com/projects/rosorin-pro/en/latest/docs/10_Voice_Control_Course.html) -- [details](#maker-wonderecho-pro-overview)
- [WonderEcho Pro: making its firmware](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#03%20Firmware%20Creation.pdf) -- [details](#maker-wonderecho-pro-firmware-guide)
- [WonderEcho Pro: writing its firmware](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#02%20Firmware%20Flashing.pdf) -- [details](#maker-wonderecho-pro-flashing-guide)

### Product pages

- [Hiwonder's display module in its shop](https://www.hiwonder.com/products/oled-display) -- [details](#maker-oled-module-product-page)
- [Hiwonder's gamepad with USB receiver](https://www.hiwonder.com/products/ps2-wireless-handle-with-usb-receiver) -- [details](#maker-ps2-gamepad-product-page)
- [Hiwonder's phone program (iPhone)](https://apps.apple.com/us/app/wondernex/id6474991135) -- [details](#maker-iphone-app)
- [Hiwonder's product page](https://www.hiwonder.com/products/rospider) -- [details](#maker-product-page)
- [Hiwonder's six-microphone array](https://www.hiwonder.com/products/6-microphone) -- [details](#maker-six-microphone-product-page)
- [Hiwonder's small voice module](https://www.hiwonder.com/products/wonderecho) -- [details](#maker-wonderecho-product-page)
- [HTS-20H product page](https://www.hiwonder.com/products/hts-20h) -- [details](#maker-hts-20h-product-page)
- [HX-12H product page](https://www.hiwonder.com/products/hx-12h) -- [details](#maker-hx-12h-product-page)
- [HX-35H product page](https://www.hiwonder.com/products/hx-35h) -- [details](#maker-hx-35h-product-page)
- [JetPack 4.6.6 page](https://developer.nvidia.com/jetpack-sdk-466) -- [details](#nvidia-jetpack-release-page)
- [Jetson Linux R32.7.6 page](https://developer.nvidia.com/embedded/linux-tegra-r3276) -- [details](#nvidia-jetson-linux-release-page)
- [Jetson product lifecycle](https://developer.nvidia.com/embedded/lifecycle) -- [details](#nvidia-jetson-product-lifecycle)
- [MediaPipe package record](https://pypi.org/project/mediapipe/) -- [details](#mediapipe-package-record)
- [Official ROS image](https://hub.docker.com/_/ros) -- [details](#docker-hub-ros-image)
- [ROS 2 Humble snapshots](http://snapshots.ros.org/humble/) -- [details](#ros-snapshots-humble-archive)
- [SY8370 product page](https://www.silergy.com/productsview/SY21249TMC) -- [details](#silergy-sy8370-product-page)
- [Ubuntu image of 2024-02-12](https://hub.docker.com/v2/repositories/library/ubuntu/tags/jammy-20240212) -- [details](#docker-hub-ubuntu-jammy-20240212)
- [Ubuntu release cycle](https://ubuntu.com/about/release-cycle) -- [details](#canonical-ubuntu-release-cycle)
- [webrtcvad package record](https://pypi.org/project/webrtcvad/2.0.10/) -- [details](#webrtcvad-package-record)

### Source code

- [AprilTag library](https://github.com/AprilRobotics/apriltag/tree/v3.4.2) -- [details](#aprilrobotics-apriltag-source)
- [apriltag_msgs](https://github.com/christianrauch/apriltag_msgs/tree/84bd66c0120f340365437929d564ef390513387d) -- [details](#christianrauch-apriltag-msgs-source)
- [apriltag_ros](https://github.com/christianrauch/apriltag_ros/tree/e109dea361900bdb2fd36d7ce49088eecce04196) -- [details](#christianrauch-apriltag-ros-source)
- [async_web_server_cpp](https://github.com/fkie/async_web_server_cpp/tree/a12cd9cec5e1906a6ba8142de73694c860c94ee7) -- [details](#fkie-async-web-server-cpp-source)
- [Aurora 930 driver for PCs](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-x86_64-0.2.10-source.tar.gz) -- [details](#deptrum-aurora-930-driver-x86-64)
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) -- [details](#deptrum-aurora-930-ros2-driver-source)
- [Aurora 930 driver, course archive](https://drive.google.com/drive/folders/1mhUWDUOq_S3zCmhW6nsEqc25IbUZ8_BV#deptrum-ros-driver-humble-aarch64.tar.gz) -- [details](#deptrum-aurora-930-driver-humble-archive)
- [camera_calibration](https://github.com/ros-perception/image_pipeline/tree/humble/camera_calibration) -- [details](#ros-image-pipeline-source)
- [CH341 Linux driver](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#CH341SER_LINUX.ZIP) -- [details](#wch-ch341ser-linux-source)
- [CH343 Linux driver](https://github.com/WCHSoftGroup/ch343ser_linux) -- [details](#wch-ch343ser-linux-source)
- [costmap_converter](https://github.com/rst-tu-dortmund/costmap_converter/tree/humble) -- [details](#tu-dortmund-costmap-converter-source)
- [DashScope for Python](https://github.com/dashscope/dashscope-sdk-python) -- [details](#alibaba-dashscope-source)
- [diagnostic_updater](https://github.com/ros/diagnostics/tree/4.0.6/diagnostic_updater) -- [details](#ros-diagnostic-updater-source)
- [Docker Engine source](https://github.com/moby/moby/tree/v20.10.21) -- [details](#moby-docker-engine-source)
- [dynamixel_motor](https://github.com/arebgun/dynamixel_motor) -- [details](#arebgun-dynamixel-motor-source)
- [FastSAM](https://github.com/CASIA-LMC-Lab/FastSAM) -- [details](#casia-fastsam-source)
- [filters](https://github.com/ros/filters/tree/2.1.0) -- [details](#ros-filters-source)
- [Hand gesture recognition with ONNX](https://github.com/PINTO0309/hand-gesture-recognition-using-onnx) -- [details](#pinto0309-hand-gesture-source)
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) -- [details](#maker-code)
- [Hiwonder's published .typerc](https://drive.google.com/drive/folders/14vpqxGBRmrJOEMnqXS1iwp8ipDndMqwE#.typerc) -- [details](#maker-simulation-settings-file)
- [Hiwonder's servo SDK](https://github.com/Hiwonder/hiwonder-servo-sdk) -- [details](#maker-servo-sdk-source)
- [Hiwonder's simulation package](https://drive.google.com/drive/folders/14vpqxGBRmrJOEMnqXS1iwp8ipDndMqwE#simulations.zip) -- [details](#maker-simulation-package)
- [Hiwonder's six-microphone package](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#xf_mic.zip) -- [details](#maker-ring-microphone-package)
- [imu_calib (ROS 1 original)](https://github.com/dpkoch/imu_calib/tree/master) -- [details](#dpkoch-imu-calib-source)
- [imu_tools](https://github.com/CCNYRoboticsLab/imu_tools/tree/humble) -- [details](#ccny-imu-tools-source)
- [ivPID](https://github.com/ivmech/ivPID) -- [details](#ivmech-ivpid-source)
- [JetAcker code](https://github.com/Hiwonder/JetAcker/tree/Jetson_Orin_Nano) -- [details](#maker-jetacker-source)
- [JetHexa code](https://github.com/Hiwonder/JetHexa) -- [details](#maker-jethexa-source)
- [JetRover code, ROS 1](https://github.com/Hiwonder/JetRover/tree/Jetson_nano_ros1) -- [details](#maker-jetrover-code-ros1)
- [JetRover code, ROS 2](https://github.com/Hiwonder/JetRover/tree/Jetson_nano_ros2) -- [details](#maker-jetrover-code-ros2)
- [Jetson.GPIO](https://github.com/NVIDIA/jetson-gpio) -- [details](#nvidia-jetson-gpio-source)
- [jetson_stats](https://github.com/rbonghi/jetson_stats/tree/4.2.7) -- [details](#rbonghi-jetson-stats-source)
- [joint_state_publisher](https://github.com/ros/joint_state_publisher/tree/2.4.0) -- [details](#ros-joint-state-publisher-source)
- [laser_filters](https://github.com/ros-perception/laser_filters/tree/ros2) -- [details](#ros-laser-filters-source)
- [launch](https://github.com/ros2/launch/tree/1.0.6) -- [details](#ros2-launch-source)
- [launch_ros](https://github.com/ros2/launch_ros/tree/humble) -- [details](#ros2-launch-ros-source)
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) -- [details](#ldrobot-ldlidar-ros2-source)
- [Linux 4.9 serial port source](https://github.com/torvalds/linux/tree/v4.9/drivers/tty) -- [details](#linux-tty-source)
- [Linux's Tegra210 description](https://github.com/torvalds/linux/blob/v6.12/arch/arm64/boot/dts/nvidia/tegra210.dtsi) -- [details](#linux-tegra210-device-tree)
- [MediaPipe](https://github.com/google-ai-edge/mediapipe/tree/v0.10.9) -- [details](#google-mediapipe-source)
- [MentorPi code](https://github.com/Hiwonder/MentorPi-ROS/tree/MentorPi-M1) -- [details](#maker-mentorpi-source)
- [message_filters](https://github.com/ros2/message_filters/tree/humble) -- [details](#ros2-message-filters-source)
- [MicroROS code](https://github.com/Hiwonder/MicroROS/tree/main/large_models/speech_pkg) -- [details](#maker-microros-source)
- [MoveIt 2](https://github.com/moveit/moveit2/tree/humble) -- [details](#moveit2-source)
- [MoveIt 2 tutorials](https://github.com/moveit/moveit2_tutorials/tree/20be39797b17e460fda48975a0a8ee25f8ad87ac) -- [details](#moveit2-tutorials-source)
- [MoveIt Task Constructor](https://github.com/moveit/moveit_task_constructor/tree/humble) -- [details](#moveit-task-constructor-source)
- [NanoTrack](https://github.com/HonglinChu/SiamTrackers/tree/master/NanoTrack) -- [details](#siamtrackers-nanotrack-source)
- [Nav2](https://github.com/ros-navigation/navigation2/tree/1.1.14) -- [details](#nav2-source)
- [NodeSource set-up script](https://deb.nodesource.com/setup_22.x) -- [details](#nodesource-setup-22-script)
- [NVIDIA Container Toolkit 1.7.0](https://github.com/NVIDIA/nvidia-container-toolkit/releases/tag/v1.7.0) -- [details](#nvidia-container-toolkit-source)
- [NVIDIA's kernel source for the Nano](https://github.com/OE4T/linux-tegra-4.9/tree/6944a5ce1dae5947ff24ada6b6592d9e3062d38c/nvidia/platform/t210/porg/kernel-dts) -- [details](#oe4t-linux-tegra-source)
- [OpenCV](https://github.com/opencv/opencv/tree/4.9.0) -- [details](#opencv-source)
- [Orbbec camera driver](https://github.com/orbbec/OrbbecSDK_ROS2/tree/main) -- [details](#orbbec-sdk-ros2-source)
- [OriginCar X5 code](https://github.com/HUAT-IAE-OriginCar/OriginCar_X5) -- [details](#origincar-x5-source)
- [powerlevel10k](https://github.com/romkatv/powerlevel10k/tree/0cc19ac2ede35fd8accff590fa71df580dc7e109) -- [details](#romkatv-powerlevel10k-source)
- [pySerial source](https://github.com/pyserial/pyserial/tree/v3.5) -- [details](#pyserial-source)
- [Qt 5.15.3](https://github.com/qt/qtbase/tree/v5.15.3-lts-lgpl) -- [details](#qt-qtbase-source)
- [Queue in C](https://github.com/tobithiel/Queue) -- [details](#tobithiel-queue-source)
- [rcl](https://github.com/ros2/rcl/tree/humble) -- [details](#ros2-rcl-source)
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) -- [details](#ros2-rclpy-source)
- [Recipe of the official ROS image](https://github.com/osrf/docker_images/blob/20e3ba685bb353a3c00be9ba01c1b7a6823c9472/ros/humble/ubuntu/jammy/ros-base/Dockerfile) -- [details](#osrf-ros-humble-dockerfile)
- [Recipe of the official ROS image, 2024](https://github.com/osrf/docker_images/tree/27cc0b68263bbbb10bb58dd814efc0a6b0a01ec7/ros/humble/ubuntu/jammy) -- [details](#osrf-ros-humble-dockerfile-2024)
- [rf2o_laser_odometry](https://github.com/MAPIRlab/rf2o_laser_odometry/tree/ros2) -- [details](#mapir-rf2o-laser-odometry-source)
- [rmw](https://github.com/ros2/rmw/tree/6.1.2) -- [details](#ros2-rmw-source)
- [rmw_fastrtps](https://github.com/ros2/rmw_fastrtps/tree/humble) -- [details](#ros2-rmw-fastrtps-source)
- [robot_localization](https://github.com/cra-ros-pkg/robot_localization/tree/humble-devel) -- [details](#cra-robot-localization-source)
- [robot_state_publisher](https://github.com/ros/robot_state_publisher/tree/3.0.3) -- [details](#ros-robot-state-publisher-source)
- [roLabelImg](https://github.com/cgvict/roLabelImg) -- [details](#cgvict-rolabelimg-source)
- [rosbridge_suite](https://github.com/RobotWebTools/rosbridge_suite) -- [details](#robotwebtools-rosbridge-source)
- [rosdep list](https://github.com/ros/rosdistro/blob/master/rosdep/python.yaml) -- [details](#rosdep-python-list)
- [rosidl](https://github.com/ros2/rosidl/tree/3.1.5) -- [details](#ros2-rosidl-source)
- [rosidl_python](https://github.com/ros2/rosidl_python/tree/0.14.4) -- [details](#ros2-rosidl-python-source)
- [ROSOrin code](https://github.com/Hiwonder/ROSOrin/tree/ROS1) -- [details](#maker-rosorin-source)
- [ROSOrin Pro code](https://github.com/Hiwonder/ROSOrin-Pro/tree/orin-nano) -- [details](#maker-rosorin-pro-source)
- [ROSPug code](https://github.com/Hiwonder/ROSpug) -- [details](#maker-rospug-source)
- [rtabmap_ros](https://github.com/introlab/rtabmap_ros/tree/humble-devel) -- [details](#introlab-rtabmap-ros-source)
- [SensorLib](https://github.com/lewisxhe/SensorLib/tree/v0.2.1) -- [details](#lewisxhe-sensorlib-source)
- [Silero VAD](https://github.com/snakers4/silero-vad/tree/v5.1.2) -- [details](#silero-vad-source)
- [Sister board v1.1: lessons and source](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t) -- [details](#maker-rrc-v1-1-lesson-sources)
- [Sister board v1.1: servo source project](https://drive.google.com/drive/folders/1NNj1YK20OBNgSl2enp-57IqNQyy8qWRx#RosRobotControllerM4_serial_servo_read.zip) -- [details](#maker-rrc-v1-1-servo-source)
- [Sister board v1.1: switching and factory routines](https://drive.google.com/drive/folders/1EVSvyAyYXwWV6nFqIH4uZ19OWZksGE2J) -- [details](#maker-rrc-v1-1-routines)
- [Sister board v1.2: firmware source](https://drive.google.com/drive/folders/1aiteOKENV2LRGudNa0ktd-nDvCHS4nhR#RosRobotControllerM4-armclang.rar) -- [details](#maker-rrc-v1-2-firmware-source)
- [Sister board v1.2: IMU source project](https://drive.google.com/drive/folders/10YHbPCggtZNZQUWcW0gMFTe9HW6KREEw#rosrobotcontrollerm4_IMU.rar) -- [details](#maker-rrc-qmi8658-source)
- [Sister board v1.2: lessons and source](https://drive.google.com/drive/folders/18fUX7Z_yzEXgcqC1sU9rbgQgTdsgZqLz) -- [details](#maker-rrc-v1-2-lesson-sources)
- [Sister board v1.2: switching routines](https://drive.google.com/drive/folders/1LexpSeSm3ClNTJDXfTlP-Klvjfrts4CS) -- [details](#maker-rrc-v1-2-routines)
- [Sister board: ROS 2 package](https://drive.google.com/drive/folders/1hi9rp6s8iOGknzTpQk7J9Co5rTV0DjQN#ros_robot_controller-ros2.zip) -- [details](#maker-rrc-ros2-package)
- [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox/tree/2.6.8) -- [details](#slam-toolbox-source)
- [Slamtec lidar driver](https://github.com/Slamtec/sllidar_ros2/tree/32cf77558433f746f77b34d30fecdb0dc4d0ccfd) -- [details](#slamtec-sllidar-ros2-source)
- [Snowboy](https://github.com/Kitt-AI/snowboy) -- [details](#kitt-ai-snowboy-source)
- [Speech package for ROS 1](https://github.com/yanjingang/xf_mic_asr_offline) -- [details](#yanjingang-xf-mic-asr-offline-source)
- [SpiderPi Pro code](https://github.com/Hiwonder/SpiderPi-Pro) -- [details](#maker-spiderpi-pro-source)
- [teb_local_planner](https://github.com/rst-tu-dortmund/teb_local_planner/tree/humble-devel) -- [details](#tu-dortmund-teb-local-planner-source)
- [tf2](https://github.com/ros2/geometry2/tree/0.25.6) -- [details](#ros2-geometry2-source)
- [TRAC-IK](https://github.com/traclabs/trac_ik) -- [details](#traclabs-trac-ik-source)
- [U8g2](https://github.com/olikraus/u8g2) -- [details](#olikraus-u8g2-source)
- [Ultralytics 8.4.10](https://github.com/ultralytics/ultralytics/tree/v8.4.10) -- [details](#ultralytics-source)
- [usb_cam](https://github.com/ros-drivers/usb_cam/tree/0.8.1) -- [details](#ros-usb-cam-source)
- [vision_opencv](https://github.com/ros-perception/vision_opencv/tree/humble) -- [details](#ros-vision-opencv-source)
- [web_video_server](https://github.com/RobotWebTools/web_video_server/tree/c23b9078b614abdde9270ddd5d9f13c1fc4ad172) -- [details](#robotwebtools-web-video-server-source)
- [YDLIDAR driver](https://github.com/YDLIDAR/ydlidar_ros2_driver/tree/91e86db0d0197ffa6bd28f817b2b09756beff0a6) -- [details](#ydlidar-ros2-driver-source)
- [YDLIDAR library](https://github.com/YDLIDAR/YDLidar-SDK/tree/b73fe49eafde0b5e8e09c2c747db2d9e5f79c4f8) -- [details](#ydlidar-sdk-source)

### Firmware files

- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) -- [details](#maker-control-board-firmware)
- [ROSOrin Pro firmware file](https://github.com/Hiwonder/ROSOrin-Pro/blob/jetson-nano/STM32/RosRobotControllerM4-20260414.hex) -- [details](#maker-rosorin-pro-firmware)
- [Sister board v1.2: factory firmware](https://drive.google.com/drive/folders/1Tv_p8UivuweyRRbqFKGUDKg1OQ-9QI7N#RosRobotControllerM4.hex) -- [details](#maker-rrc-v1-2-factory-firmware)
- [WonderEcho Pro firmware file](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#English%20firmware%20%28wake%20word%20hello%20hiwonder%29.bin) -- [details](#maker-wonderecho-pro-firmware)

### Forums and community pages

- [Community copy of older firmware](https://github.com/eternal-echo/RosRobotControllerM4-armclang) -- [details](#eternal-echo-rrc-firmware-source)
- [Community copy of the camera driver](https://github.com/SaiOogcn/dev_ws_DanZhao) -- [details](#saioogcn-aurora-930-driver-copy)
- [Community copy of the Lite firmware](https://github.com/GrzegorzewskiSzymon/RosRobotController) -- [details](#grzegorzewskiszymon-rrc-lite-firmware-source)
- [Community copy of the maker's Mini firmware](https://github.com/JacksonW1025/JetAuto_RCM) -- [details](#jacksonw1025-rrc-mini-firmware-source)
- [Community copy with the camera library 1.1.22](https://github.com/gitwangkai/Haier_robot_ws) -- [details](#gitwangkai-aurora-930-library-copy)
- [Community description of the board protocol](https://github.com/JRavenelco/hiwonder-rrc-extended-firmware/blob/main/docs/PROTOCOL.md) -- [details](#jravenelco-rrc-host-protocol)
- [Community firmware for the sister board](https://github.com/JRavenelco/hiwonder-rrc-extended-firmware) -- [details](#jravenelco-rrc-extended-firmware-source)
- [Control board driver in C++](https://github.com/hinoonyaso/AI_secretary_robot/tree/main/src/control/ros_robot_controller_cpp) -- [details](#hinoonyaso-ros-robot-controller-source)
- [Forum thread on Jetson board identities](https://forums.developer.nvidia.com/t/how-to-determine-which-nano/122822) -- [details](#nvidia-jetson-nano-board-ids-thread)
- [Forum thread on Jetson identity memories](https://forums.developer.nvidia.com/t/need-clarification-about-eeprom-on-jetson-nano/163780) -- [details](#nvidia-jetson-nano-eeprom-thread)
- [Forum thread on the Jetson Nano's network chip](https://forums.developer.nvidia.com/t/ethernet-phy-for-jetson-nano/121832) -- [details](#nvidia-jetson-nano-ethernet-chip-thread)
- [Forum thread on the Nano's card slot](https://forums.developer.nvidia.com/t/microsd-card-not-detected-on-jetson-nano-production-module/80776) -- [details](#nvidia-forum-nano-card-slot)
- [Forum topic 244: cables](https://forum.hiwonder.com/t/rospider-jetson-orin-nano-cable-connector-guide-things-the-written-manual-leaves-out/244) -- [details](#maker-forum-topic-244)
- [Forum topic 348: battery ratings](https://forum.hiwonder.com/t/rospider-jetson-orin-nx-recommended-bench-power-supply-for-development/348) -- [details](#maker-forum-topic-348)
- [Forum topic 542: closed libraries](https://forum.hiwonder.com/t/rospider-ros2-ultimate-kit-request-for-source-code-x86-64-builds-of-precompiled-modules/542) -- [details](#maker-forum-topic-542)
- [Hiwonder forum](https://forum.hiwonder.com) -- [details](#maker-forum)
- [HiWonder-servo-bus](https://github.com/EtcetFelix/HiWonder-BusLinker-servo-bus) -- [details](#etcetfelix-servo-bus-source)
- [How to recognize NVIDIA's carrier board](https://forums.developer.nvidia.com/t/guidance-to-tell-if-you-are-using-a-nv-developer-kit/316012) -- [details](#nvidia-developer-kit-identification-post)
- [Issue 1 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/issues/1) -- [details](#maker-code-issue-1)
- [Jetson Nano header pinout](https://jetsonhacks.com/nvidia-jetson-nano-j41-header-pinout/) -- [details](#jetsonhacks-jetson-nano-header-pinout)
- [lewansoul-servo-bus](https://github.com/austin-bowen/lewansoul-servo-bus) -- [details](#austin-bowen-servo-bus-source)
- [LX-16A driver and settings program](https://github.com/maximkulkin/lewansoul-lx16a) -- [details](#maximkulkin-servo-bus-source)
- [NVIDIA forum: fan control](https://forums.developer.nvidia.com/t/jeston-nano-devtree-for-fan-temp-control/144363) -- [details](#nvidia-jetson-nano-fan-thread)
- [NVIDIA forum: header pin current](https://forums.developer.nvidia.com/t/regarding-jetson-nano-gpio-drive-strength-level-translator/157701) -- [details](#nvidia-jetson-header-drive-strength-thread)
- [NVIDIA forum: serial pin voltage](https://forums.developer.nvidia.com/t/is-uart1-rxd-pin-10-5v-tolerant/187796) -- [details](#nvidia-jetson-uart-level-thread)
- [NVIDIA's links to Jetson Nano documents](https://forums.developer.nvidia.com/t/jetson-nano-hardware-design-documentation/76329) -- [details](#nvidia-jetson-nano-document-links)
- [Older community copy of the Lite firmware](https://github.com/Aroge21/SIU-ROSLite-Board) -- [details](#aroge21-rrc-lite-firmware-source)
- [PCI ID database](https://pci-ids.ucw.cz/v2.2/pci.ids) -- [details](#pci-id-database)
- [Pull request 2 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/2) -- [details](#maker-code-pull-request-2)
- [Pull request 3 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/3) -- [details](#maker-code-pull-request-3)
- [Reading and writing the Lite board from Linux](https://github.com/hmarthens1/rpi5-ros2-rrclite/blob/4991dc22cedf46aa15f900b19e5c4e4ce6d7d5d1/Lab_02/index.md) -- [details](#hmarthens1-rrc-lite-firmware-lab)
- [Second community copy of the Lite firmware](https://github.com/whsMCU/RosRobotControllerLite) -- [details](#whsmcu-rrc-lite-firmware-source)
- [Second team's measurements](https://github.com/cosmo0511/hiwonder-rospider/blob/main/tasks/obstacle_rl/real/MEASURE.md) -- [details](#cosmo0511-rospider-measurements)
- [SensorLib issue 2](https://github.com/lewisxhe/SensorLib/issues/2) -- [details](#lewisxhe-sensorlib-issue-2)
- [ShanWan gamepad: report descriptors](https://github.com/hbiyik/hid-shanwan) -- [details](#hbiyik-hid-shanwan-source)
- [Student project: measurements](https://github.com/rospider/rospider-2nd/blob/main/docs/experiments/2026-11-17-robot-readonly-measurement.md) -- [details](#rospider-2nd-robot-measurements)
- [Student project: review of the maker's software](https://github.com/rospider/rospider-2nd/blob/main/docs/research/final-goal/hiwonder_official_stack.md) -- [details](#rospider-2nd-official-stack-review)
- [Student project: robot model check](https://github.com/rospider/rospider-2nd/blob/main/docs/issues/urdf-audit.md) -- [details](#rospider-2nd-model-audit)
- [Student project: servo map](https://github.com/rospider/rospider-2nd/blob/main/docs/jetson/SERVO_MAP.md) -- [details](#rospider-2nd-servo-map)
- [Student project: servo reader](https://github.com/rospider/rospider-2nd/blob/main/tools/jetson/read_servos.py) -- [details](#rospider-2nd-servo-read-tool)
- [Student project: weighed parts](https://github.com/rospider/rospider-2nd/blob/main/docs/issues/official-urdf-mass-errors.md) -- [details](#rospider-2nd-model-mass-errors)
- [Third team's work log](https://github.com/yeon-03/rospider-isaacsim/tree/main/real_robot) -- [details](#yeon-03-rospider-real-robot)

## Details

### abracon-abm8-data-sheet

- **What:** [ABM8 ceramic SMD crystal](https://abracon.com/Resonators/abm8.pdf), published by Abracon
- **Edition read:** revised 2020-07-29, 2 pages, read on 2026-12-29
- **Covers:** An example of the crystal Y1 of a copy of the control board. Not the maker's part.
- **Terms found:** none found on the pages read
- **Cited by:** [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

### alibaba-dashscope-source

- **What:** [dashscope/dashscope-sdk-python](https://github.com/dashscope/dashscope-sdk-python), published by Alibaba Cloud
- **Edition read:** default branch, read on 2026-12-29
- **Covers:** The client for Alibaba Cloud's hosted models that the maker's large-model settings import.
- **Terms found:** Apache-2.0
- **Describes:** dashscope ([Software stack](../software/software-stack.md#packages-in-the-container-worth-knowing))
- **Cited by:** [Software stack](../software/software-stack.md)

### aos-aon6403-data-sheet

- **What:** [AON6403 30V P-Channel MOSFET](https://www.aosmd.com/sites/default/files/res/datasheets/AON6403.pdf), published by Alpha and Omega Semiconductor
- **Edition read:** Rev 2.1, September 2023, 6 pages, read on 2026-12-29
- **Covers:** An example of a transistor for the two places that this spec adds to a copy of the control board (guard against a reversed battery, power switch). It is not in the original.
- **Terms found:** none found on the pages read
- **Cited by:** [Control board circuit](../rebuild/control-board-circuit.md); [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

### aprilrobotics-apriltag-source

- **What:** [AprilRobotics/apriltag, tag v3.4.2](https://github.com/AprilRobotics/apriltag/tree/v3.4.2), published by AprilRobotics
- **Edition read:** tag v3.4.2, the version in the container, read on 2026-12-29
- **Covers:** The detector of printed tags that the maker's examples apriltag_recognition and ar use through its Python module.
- **Terms found:** BSD-2-Clause
- **Cited by:** [Example programs: camera pictures](../rebuild/example-programs-camera-pictures.md)

### arebgun-dynamixel-motor-source

- **What:** [arebgun/dynamixel_motor](https://github.com/arebgun/dynamixel_motor), published by GitHub user arebgun
- **Edition read:** branch master, read on 2026-12-29
- **Covers:** ROS 1 servo controllers whose structure the maker's servo_controller follows; the link is inferred from names and similar lines.
- **Terms found:** BSD-3-Clause

### aroge21-rrc-lite-firmware-source

- **What:** [SIU-ROSLite-Board](https://github.com/Aroge21/SIU-ROSLite-Board), published by GitHub user Aroge21; code by Hiwonder
- **Edition read:** branch ros, commit 7bf8455, 2025-02-13, read on 2026-12-29
- **Covers:** An older Lite firmware with comments in English. For comparison only.
- **Terms found:** no license found; it carries the maker's copyright lines. Link only, copy nothing
- **How this spec uses it:** restated

### austin-bowen-servo-bus-source

- **What:** [lewansoul-servo-bus](https://github.com/austin-bowen/lewansoul-servo-bus), published by GitHub user austin-bowen
- **Edition read:** commit d26807c, 2021-08-01, read on 2026-12-29
- **Covers:** Python library that talks to the servo bus without the control board, with a circuit for a normal serial port. By an independent developer; not stated to be tested with this robot's servo models.
- **Terms found:** MIT
- **Cited by:** [Servo bus protocol](../api/servo-bus-protocol.md)

### bhfuse-bsmd0603-data-sheet

- **What:** [BSMD0603 Series Surface Mount PTC Device](https://datasheet.lcsc.com/datasheet/pdf/ca67730244617a3b515eb1bfee0f8944.pdf), published by BHFUSE
- **Edition read:** 2022, read on 2026-12-29
- **Covers:** Hold and trip currents of the self-resetting fuse in the 3.3 V supply. A distributor's copy (LCSC); the manufacturer's site was not tried.
- **Terms found:** none found
- **Describes:** BSMD0603-050-6V ([Control board](../hardware/control-board.md#chips))
- **Cited by:** [Control board](../hardware/control-board.md); [Power](../hardware/power.md); [Control board circuit](../rebuild/control-board-circuit.md)

### bourns-mf-nsmf-data-sheet

- **What:** [MF-NSMF Series PTC resettable fuses](https://www.bourns.com/docs/product-datasheets/mf-nsmf.pdf), published by Bourns
- **Edition read:** REV. AF, 09/26, 14 pages, read on 2026-12-29
- **Covers:** An example of the fuse F1 of a copy of the control board, in the size that the maker's photograph shows. Not the maker's part.
- **Terms found:** none found on the pages read
- **Cited by:** [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

### bourns-srp1038a-data-sheet

- **What:** [SRP1038A Series shielded power inductors](https://www.bourns.com/docs/product-datasheets/srp1038a.pdf), published by Bourns
- **Edition read:** REV. 08/21, 5 pages, read on 2026-12-29
- **Covers:** An example of the coil L2 of a copy of the control board. Not the maker's part.
- **Terms found:** none found on the pages read
- **Cited by:** [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

### bourns-srp7028a-data-sheet

- **What:** [SRP7028A Series shielded power inductors](https://www.bourns.com/docs/product-datasheets/srp7028a.pdf), published by Bourns
- **Edition read:** REV. 11/26, 5 pages, read on 2026-12-29
- **Covers:** An example of the coil L3 of a copy of the control board, and the currents that a coil of 15 uH in the original's size bears. Not the maker's part.
- **Terms found:** none found on the pages read
- **Cited by:** [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

### canonical-ubuntu-18-04-release-notes

- **What:** [Ubuntu 18.04 LTS release notes](https://documentation.ubuntu.com/release-notes/18.04/), published by Canonical
- **Edition read:** 18.04 to 18.04.6, read on 2026-12-29
- **Covers:** Changes and known issues of the computer's operating system.
- **Terms found:** none found
- **Describes:** Operating system of the computer ([Operating system](../software/operating-system.md#at-a-glance))
- **Cited by:** [System overview](system-overview.md); [Operating system](../software/operating-system.md); [Software stack](../software/software-stack.md)

### canonical-ubuntu-22-04-release-notes

- **What:** [Ubuntu 22.04 LTS release notes](https://documentation.ubuntu.com/release-notes/22.04/), published by Canonical
- **Edition read:** 22.04 to 22.04.5, read on 2026-12-29
- **Covers:** Changes and known issues of the system inside the container.
- **Terms found:** none found
- **Describes:** Docker container `rospider` ([The container](../software/container.md)); python3.10 ([Software stack](../software/software-stack.md#packages-in-the-container-worth-knowing))
- **Cited by:** [The container](../software/container.md); [Software stack](../software/software-stack.md)

### canonical-ubuntu-release-cycle

- **What:** [Ubuntu release cycle](https://ubuntu.com/about/release-cycle), published by Canonical
- **Edition read:** undated, read on 2026-12-29
- **Covers:** Support dates of each Ubuntu release, 18.04 (computer) and 22.04 (container) among them.
- **Terms found:** none found
- **Cited by:** [Accounts and security](../software/accounts-and-security.md); [Operating system](../software/operating-system.md)

### canonical-ubuntu-snapshot-service

- **What:** [Ubuntu Snapshot Service](https://snapshot.ubuntu.com/), published by Canonical
- **Edition read:** undated, read on 2026-12-29
- **Covers:** Ubuntu's package archive as it was on any day since 2023-03-01; the way to old package versions of the container.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Fill the container](../rebuild/commissioning-container.md)

### casia-fastsam-source

- **What:** [CASIA-LMC-Lab/FastSAM](https://github.com/CASIA-LMC-Lab/FastSAM), published by CASIA
- **Edition read:** branch main, read on 2026-12-29
- **Covers:** The segmentation model whose file name appears in the maker's large-model examples. That the file is unchanged is not confirmed.
- **Terms found:** AGPL-3.0 (GitHub license field today)
- **Describes:** FastSAM-x.pt ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source))
- **Cited by:** [Software without source](../rebuild/software-without-source.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### ccny-imu-tools-source

- **What:** [CCNYRoboticsLab/imu_tools (humble branch)](https://github.com/CCNYRoboticsLab/imu_tools/tree/humble), published by CCNY Robotics Lab
- **Edition read:** branch humble, read on 2026-12-29
- **Covers:** Holds imu_filter_madgwick, the filter that works out orientation from the IMU's readings.
- **Terms found:** README: imu_filter_madgwick "currently licensed as GPL"; the other two packages BSD
- **Describes:** ros-humble-robot-localization, ros-humble-laser-filters and ros-humble-imu-tools ([Software stack](../software/software-stack.md#every-listed-package-of-the-container))

<details>
<summary>Cited by 6 pages</summary>

- [ROS 2 nodes](../api/ros2-nodes.md)
- [ROS 2 parameters](../api/ros2-parameters.md)
- [Sensor interfaces](../api/sensor-interfaces.md)
- [IMU](../hardware/imu.md)
- [ROS 2 set-up: delivery settings](../rebuild/ros-setup-delivery.md)
- [Software stack](../software/software-stack.md)

</details>

### cgvict-rolabelimg-source

- **What:** [cgvict/roLabelImg](https://github.com/cgvict/roLabelImg), published by cgvict
- **Edition read:** commit 316da90, 2020-06-29, read on 2026-12-29
- **Covers:** Program for drawing turned boxes on pictures, from which the maker's copy in /home/ubuntu/software/roLabelImg was made.
- **Terms found:** MIT License
- **How this spec uses it:** restated
- **Cited by:** [Maker applications](../api/maker-applications.md); [Desktop tools: color tool and picture collector](../rebuild/desktop-tools-camera-programs.md); [File formats](../rebuild/file-formats.md); [Third-party software: editor, picture marking, ROS 1](../rebuild/third-party-software-tools.md)

### chipintelli-ci1302-data-sheet

- **What:** [CI1302 Datasheet (in Chinese)](https://atta.szlcsc.com/upload/public/pdf/source/20250312/A2B8D7B94FED1AA041D797E19C07503C.pdf), published by Chipintelli
- **Edition read:** in Chinese, revision not noted, read on 2026-12-29
- **Covers:** The speech chip that Hiwonder names for its WonderEcho Pro voice module. A distributor's copy (LCSC); the manufacturer's site was not tried.
- **Terms found:** none found on the first page
- **Describes:** WonderEcho Pro voice box ([Sound](../hardware/sound.md#documents-and-full-records)); Microphone of the WonderEcho Pro voice box ([Sound](../hardware/sound.md#mounting-and-cable))
- **Cited by:** [Components](../hardware/components.md); [Sensors](../hardware/sensors.md); [Sound](../hardware/sound.md)

### chipintelli-voice-platform

- **What:** [Chipintelli Voice AI Platform](https://aiplatform.chipintelli.com/home/index.html), published by Chipintelli
- **Edition read:** undated, read on 2026-12-29
- **Covers:** The web site that makes firmware for speech chips such as the CI1302 of the WonderEcho Pro. Only its first page was opened.
- **Terms found:** none found on the first page; it needs an account
- **Cited by:** [Voice devices](../rebuild/voice-devices.md)

### christianrauch-apriltag-msgs-source

- **What:** [christianrauch/apriltag_msgs](https://github.com/christianrauch/apriltag_msgs/tree/84bd66c0120f340365437929d564ef390513387d), published by GitHub user christianrauch
- **Edition read:** 2.0.1, commit 84bd66c, 2022-12-28, read on 2026-12-29
- **Covers:** Message types of apriltag_ros; the robot's copy is unchanged.
- **Terms found:** MIT, by package.xml
- **How this spec uses it:** restated
- **Describes:** apriltag_msgs ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package))
- **Cited by:** [Third-party software](../rebuild/third-party-software.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### christianrauch-apriltag-ros-source

- **What:** [christianrauch/apriltag_ros](https://github.com/christianrauch/apriltag_ros/tree/e109dea361900bdb2fd36d7ce49088eecce04196), published by GitHub user christianrauch
- **Edition read:** tag 3.1.2, commit e109dea, 2023-04-02, read on 2026-12-29
- **Covers:** Marker detection. The robot's copy is this commit but for one settings file; no launch file of the maker's starts it.
- **Terms found:** MIT
- **How this spec uses it:** restated
- **Describes:** apriltag_ros ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package))
- **Cited by:** [Third-party software](../rebuild/third-party-software.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### ck-pts636-data-sheet

- **What:** [PTS636 Series 6.0 x 3.5 Top Actuated](https://www.farnell.com/datasheets/3763518.pdf), published by C&K
- **Edition read:** dated 2022-04-13, 6 pages, read on 2026-12-29
- **Covers:** An example of the push buttons of a copy of the control board, with land patterns. Not the maker's part. A distributor's copy (Farnell).
- **Terms found:** none found on the pages read
- **Cited by:** [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

### ck-slide-switches-data-sheet

- **What:** [Slide Switches (C&K catalog)](https://www.farnell.com/datasheets/1851186.pdf), published by C&K Components
- **Edition read:** created 2014-07-30, 127 pages, read on 2026-12-29
- **Covers:** Pages 60 to 89 of the file: ratings of the SK series of slide switches, whose naming the switch S1 follows. The switch SK-22F12 itself is not listed. A distributor's copy (Farnell).
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Control board](../hardware/control-board.md); [Wiring harness](../rebuild/wiring-harness.md)

### cosmo0511-rospider-measurements

- **What:** [Measurement record of the real ROSpider (MEASURE.md, title translated from Korean)](https://github.com/cosmo0511/hiwonder-rospider/blob/main/tasks/obstacle_rl/real/MEASURE.md), published by GitHub user cosmo0511 and team
- **Edition read:** 2026-11-11, read on 2026-12-29
- **Covers:** Servo read times and step response, IMU bias and axis directions, joint directions and one failed servo, in Korean. By a second team; its computer is not stated, and the robot may be the same as the first team's.
- **Terms found:** none found (no license file)
- **Describes:** IMU (inertial sensor) ([IMU](../hardware/imu.md#at-a-glance))

<details>
<summary>Cited by 8 pages</summary>

- [Servo bus protocol](../api/servo-bus-protocol.md)
- [Servo control](../api/servo-control.md)
- [IMU](../hardware/imu.md)
- [Mechanical](../hardware/mechanical.md)
- [Sensors](../hardware/sensors.md)
- [Servos](../hardware/servos.md)
- [Known problems](known-problems.md)
- [First movements: directions, travel and a program](../rebuild/commissioning-joints.md)

</details>

### cra-robot-localization-source

- **What:** [cra-ros-pkg/robot_localization (humble-devel branch)](https://github.com/cra-ros-pkg/robot_localization/tree/humble-devel), published by Charles River Analytics
- **Edition read:** branch humble-devel, read on 2026-12-29
- **Covers:** The filter that joins walking odometry and IMU readings; the maker's settings file follows its example.
- **Terms found:** LICENSE file: BSD; package.xml of 3.5.3: Apache License 2.0
- **Describes:** ros-humble-robot-localization, ros-humble-laser-filters and ros-humble-imu-tools ([Software stack](../software/software-stack.md#every-listed-package-of-the-container))

<details>
<summary>Cited by 8 pages</summary>

- [ROS 2 nodes](../api/ros2-nodes.md)
- [ROS 2 parameters](../api/ros2-parameters.md)
- [ROS 2 services and actions](../api/ros2-services.md)
- [ROS 2 topics](../api/ros2-topics.md)
- [Sensor interfaces](../api/sensor-interfaces.md)
- [ROS 2 set-up: delivery settings](../rebuild/ros-setup-delivery.md)
- [ROS 2 set-up: processes and start order](../rebuild/ros-setup-processes.md)
- [Software stack](../software/software-stack.md)

</details>

### deptrum-aurora-900-sdk-guide

- **What:** [Aurora 900 SDK Developer guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf), published by Deptrum; offered by Hiwonder
- **Edition read:** V1.7, 2025, 41 pages, read on 2026-12-29
- **Covers:** Functions, value ranges and units of the depth camera's library. A file inside the driver archive, in ext, docs; the robot holds the same file.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Depth camera ([Depth camera](../hardware/depth-camera.md#at-a-glance)); Depth camera driver ([Depth camera](../hardware/depth-camera.md#at-a-glance)); Depth camera ([Depth camera](../hardware/depth-camera.md#reference)); libdeptrum_stream_aurora900.so.1.1.22 ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); deptrum-ros-driver-aurora930 ([The maker's ROS 2 workspace](../software/ros2-workspace.md#third-party-packages-built-from-source))

<details>
<summary>Cited by 13 pages</summary>

- [ROS 2 message types](../api/ros2-message-types.md)
- [ROS 2 parameters](../api/ros2-parameters.md)
- [Sensor interfaces](../api/sensor-interfaces.md)
- [Components](../hardware/components.md)
- [Depth camera](../hardware/depth-camera.md)
- [Mechanical](../hardware/mechanical.md)
- [Sensors](../hardware/sensors.md)
- [The maker's material](maker-material.md)
- [System overview](system-overview.md)
- [Software without source](../rebuild/software-without-source.md)
- [Third-party software](../rebuild/third-party-software.md)
- [The maker's ROS 2 workspace](../software/ros2-workspace.md)
- [Software stack](../software/software-stack.md)

</details>

### deptrum-aurora-930-data-sheet

- **What:** [Deptrum Aurora 930 Product Specification](https://www.deptrum.com/uploads/website/2026/10/d5ca0db15257d5bbcfced93d8b3a7d96.pdf), published by Deptrum
- **Edition read:** V1.0, 2026-09-30, read on 2026-12-29
- **Covers:** Picture formats and rates, accuracy, working distance, power, connector pins and size of the depth camera, from its manufacturer.
- **Terms found:** none found on pages 1 to 8 of 11
- **Describes:** Depth camera ([Depth camera](../hardware/depth-camera.md#at-a-glance)); Depth camera ([Depth camera](../hardware/depth-camera.md#reference))

<details>
<summary>Cited by 9 pages</summary>

- [Components](../hardware/components.md)
- [Depth camera](../hardware/depth-camera.md)
- [Mechanical](../hardware/mechanical.md)
- [Sensors](../hardware/sensors.md)
- [The maker's material](maker-material.md)
- [System overview](system-overview.md)
- [Lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md)
- [Wiring harness: current limits](../rebuild/wiring-harness-current-limits.md)
- [Wiring harness](../rebuild/wiring-harness.md)

</details>

### deptrum-aurora-930-driver-humble-archive

- **What:** [deptrum-ros-driver-humble-aarch64.tar.gz](https://drive.google.com/drive/folders/1mhUWDUOq_S3zCmhW6nsEqc25IbUZ8_BV#deptrum-ros-driver-humble-aarch64.tar.gz), published by Deptrum; offered by Hiwonder
- **Edition read:** 0.2.1001 with SDK 1.1.19 for 64-bit ARM, 18630711 bytes, sha256 a90634837f9303f52ec27e809f5d288a1b7957ad4c38e93ddb67cc9f08175c94, read on 2026-12-29
- **Covers:** A second archive of version 0.2.1001, from Hiwonder's course on the camera. Two files differ from the first archive. package.xml already has the package name that the robot's launch files ask for, and one launch file of the driver has other first values.
- **Terms found:** All rights reserved, by its files; package.xml's license is TODO
- **How this spec uses it:** restated
- **Cited by:** [Third-party software](../rebuild/third-party-software.md)

### deptrum-aurora-930-driver-x86-64

- **What:** [deptrum-ros-driver-aurora930-x86_64-0.2.10-source.tar.gz](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-x86_64-0.2.10-source.tar.gz), published by Deptrum; offered by Hiwonder
- **Edition read:** 0.2.10 with SDK 1.1.19 for x86-64, 23927873 bytes, sha256 5fabf3d169065abace2198e5b4ff7e8bf016277f57802f0350e3254ed7b74a35, read on 2026-12-29
- **Covers:** The same driver with the camera's closed library built for 64-bit PCs. Its header files are those of the ARM archive; the driver's source differs from the robot's in two places of one file, ros2_device.cc.
- **Terms found:** All rights reserved, by its files; package.xml's license is TODO
- **How this spec uses it:** restated
- **Describes:** libdeptrum_stream_aurora900.so.1.1.22 ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source))
- **Cited by:** [Depth camera library and USB protocol](../rebuild/depth-camera-library.md); [Software without source](../rebuild/software-without-source.md); [Third-party software](../rebuild/third-party-software.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### deptrum-aurora-930-ros2-driver-source

- **What:** [deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz), published by Deptrum; offered by Hiwonder
- **Edition read:** 0.2.1001 with SDK 1.1.19, 18631604 bytes, sha256 0baa8ca2a595347aaa8041f871c8e85b6a74f2e78065b74e65e081825e2faaba, read on 2026-12-29
- **Covers:** Source of the depth camera's ROS 2 driver, with the headers and samples of the camera's closed library. The driver's own source is the same as in the robot's version 0.2.11, whose library is newer.
- **Terms found:** All rights reserved, by its files; package.xml's license is TODO
- **How this spec uses it:** restated
- **Describes:** Depth camera ([Depth camera](../hardware/depth-camera.md#at-a-glance)); Workspaces with other people's ROS packages ([The maker's ROS 2 workspace](../software/ros2-workspace.md)); Depth camera driver ([Depth camera](../hardware/depth-camera.md#at-a-glance)); Depth camera ([Depth camera](../hardware/depth-camera.md#reference)); libdeptrum_stream_aurora900.so.1.1.22 ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); deptrum-ros-driver-aurora930 ([The maker's ROS 2 workspace](../software/ros2-workspace.md#third-party-packages-built-from-source))

<details>
<summary>Cited by 22 pages</summary>

- [ROS 2 launch files](../api/ros2-launch-files.md)
- [ROS 2 message types](../api/ros2-message-types.md)
- [ROS 2 nodes](../api/ros2-nodes.md)
- [ROS 2 parameters](../api/ros2-parameters.md)
- [ROS 2 topics](../api/ros2-topics.md)
- [Sensor interfaces](../api/sensor-interfaces.md)
- [Components](../hardware/components.md)
- [Depth camera](../hardware/depth-camera.md)
- [Mechanical](../hardware/mechanical.md)
- [Sensors](../hardware/sensors.md)
- [Hazards](hazards.md)
- [Known problems](known-problems.md)
- [The maker's material](maker-material.md)
- [System overview](system-overview.md)
- [Depth camera library and USB protocol](../rebuild/depth-camera-library.md)
- [Camera driver: start, pictures and faults](../rebuild/lidar-and-camera-camera-driver.md)
- [Lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md)
- [ROS 2 set-up: delivery settings](../rebuild/ros-setup-delivery.md)
- [Software without source](../rebuild/software-without-source.md)
- [Third-party software](../rebuild/third-party-software.md)
- [The maker's ROS 2 workspace](../software/ros2-workspace.md)
- [Software stack](../software/software-stack.md)

</details>

### docker-bind-mounts-documentation

- **What:** [Bind mounts](https://docs.docker.com/engine/storage/bind-mounts/), published by Docker
- **Edition read:** current edition, newer than 20.10, read on 2026-12-29
- **Covers:** What happens when a folder to be shared does not exist, with the options volume and mount.
- **Terms found:** Documentation source repository docker/docs: Apache-2.0
- **How this spec uses it:** restated

### docker-container-run-documentation

- **What:** [docker container run](https://docs.docker.com/reference/cli/docker/container/run/), published by Docker
- **Edition read:** current edition, newer than 20.10, read on 2026-12-29
- **Covers:** The options with which a container is made, among them those of the robot's container.
- **Terms found:** Documentation source repository docker/docs: Apache-2.0
- **How this spec uses it:** restated

### docker-daemon-documentation

- **What:** [dockerd](https://docs.docker.com/reference/cli/dockerd/), published by Docker
- **Edition read:** current edition, newer than 20.10, read on 2026-12-29
- **Covers:** Options of the Docker service and its settings file. Some may not exist in the robot's older version.
- **Terms found:** Documentation source repository docker/docs: Apache-2.0
- **Describes:** Docker ([The container](../software/container.md))
- **Cited by:** [The container](../software/container.md); [Software stack](../software/software-stack.md)

### docker-engine-release-notes

- **What:** [Docker Engine 20.10 release notes](https://docs.docker.com/engine/release-notes/20.10/), published by Docker
- **Edition read:** 20.10 series, read on 2026-12-29
- **Covers:** Changes in the Docker series installed on the computer.
- **Terms found:** Documentation source repository docker/docs: Apache-2.0
- **Describes:** Docker ([The container](../software/container.md)); docker.io ([Operating system](../software/operating-system.md#packages-worth-knowing))
- **Cited by:** [The container](../software/container.md); [Operating system](../software/operating-system.md); [Software stack](../software/software-stack.md)

### docker-hub-ros-image

- **What:** [ros - Official Image](https://hub.docker.com/_/ros), published by Open Source Robotics Foundation, on Docker Hub
- **Edition read:** humble, updated 2026-12-27, read on 2026-12-29
- **Covers:** The official image named ros:humble, for comparison: the robot's image has the same name but is the maker's own build.
- **Terms found:** "it is the image user's responsibility to ensure that any use of this image complies with any relevant licenses"
- **Describes:** Docker container `rospider` ([The container](../software/container.md))
- **Cited by:** [Fill the container](../rebuild/commissioning-container.md); [The container](../software/container.md); [Software stack](../software/software-stack.md)

### docker-hub-ubuntu-jammy-20240212

- **What:** [Docker Hub record of the image ubuntu:jammy-20240212](https://hub.docker.com/v2/repositories/library/ubuntu/tags/jammy-20240212), published by Canonical, on Docker Hub
- **Edition read:** tag jammy-20240212, pushed 2024-02-13, read on 2026-12-29
- **Covers:** The dated Ubuntu image to start a rebuild of the container from, with its digest for arm64.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Fill the container](../rebuild/commissioning-container.md)

### docker-image-import-documentation

- **What:** [docker image import](https://docs.docker.com/reference/cli/docker/image/import/), published by Docker
- **Edition read:** current edition, newer than 20.10, read on 2026-12-29
- **Covers:** The command that makes an image from a file archive, for comparison with the history of the maker's image.
- **Terms found:** Documentation source repository docker/docs: Apache-2.0
- **Cited by:** [The container](../software/container.md)

### dpkoch-imu-calib-source

- **What:** [dpkoch/imu_calib](https://github.com/dpkoch/imu_calib/tree/master), published by GitHub user dpkoch
- **Edition read:** master, commit 59f5d17, 2016-06-16, read on 2026-12-29
- **Covers:** The ROS 1 original from which the robot's node for correcting the motion sensor was rewritten.
- **Terms found:** BSD-3-Clause
- **How this spec uses it:** restated
- **Describes:** Workspaces with other people's ROS packages ([The maker's ROS 2 workspace](../software/ros2-workspace.md)); imu_calib ([The maker's ROS 2 workspace](../software/ros2-workspace.md#third-party-packages-built-from-source))

<details>
<summary>Cited by 9 pages</summary>

- [ROS 2 launch files](../api/ros2-launch-files.md)
- [ROS 2 nodes](../api/ros2-nodes.md)
- [ROS 2 parameters](../api/ros2-parameters.md)
- [IMU](../hardware/imu.md)
- [Small devices](../rebuild/small-devices-integration.md)
- [Third-party software](../rebuild/third-party-software.md)
- [The maker's ROS 2 workspace](../software/ros2-workspace.md)
- [Software stack](../software/software-stack.md)
- [Start-up](../software/startup.md)

</details>

### eprosima-fast-dds-documentation

- **What:** [Fast DDS 2.6.13 documentation](https://fast-dds.docs.eprosima.com/en/2.6.x/), published by eProsima
- **Edition read:** 2.6 series, read on 2026-12-29
- **Covers:** The message transport library, in the series that belongs to ROS 2 Humble: transports, discovery, settings and variables.
- **Terms found:** Apache-2.0 (documentation source repository)
- **Describes:** ros-humble-fastrtps ([Software stack](../software/software-stack.md#packages-in-the-container-worth-knowing))
- **Cited by:** [Configuration](../software/configuration.md); [Software stack](../software/software-stack.md)

### eprosima-fast-dds-shared-memory-documentation

- **What:** [6.4. Shared Memory Transport - Fast DDS 2.6.8 documentation](https://fast-dds.docs.eprosima.com/en/v2.6.8/fastdds/transport/shared_memory/shared_memory.html), published by eProsima
- **Edition read:** 2.6.8, read on 2026-12-29
- **Covers:** How programs on one computer exchange messages through shared memory; matters when another container is to take part.
- **Terms found:** Apache-2.0 (documentation source repository)
- **Describes:** ros-humble-fastrtps ([Software stack](../software/software-stack.md#packages-in-the-container-worth-knowing))

<details>
<summary>Cited by 6 pages</summary>

- [ROS 2 basics on this robot](../api/ros2-basics.md)
- [Depth camera](../hardware/depth-camera.md)
- [Known problems](known-problems.md)
- [Configuration](../software/configuration.md)
- [Operations](../software/operations.md)
- [Software stack](../software/software-stack.md)

</details>

### etcetfelix-servo-bus-source

- **What:** [HiWonder-servo-bus (repository HiWonder-BusLinker-servo-bus)](https://github.com/EtcetFelix/HiWonder-BusLinker-servo-bus), published by GitHub user EtcetFelix
- **Edition read:** commit 696cdbf, 2024-07-29, read on 2026-12-29
- **Covers:** Python library for the servo bus through Hiwonder's debug board. By an independent developer, who tested it with one other servo model and reports replies unlike the published protocol. Read as code, those are the last bytes of normal replies, because the library drops as many bytes as it sent although that board sends none back.
- **Terms found:** MIT
- **Cited by:** [Servo bus protocol](../api/servo-bus-protocol.md)

### eternal-echo-rrc-firmware-source

- **What:** [RosRobotControllerM4-armclang](https://github.com/eternal-echo/RosRobotControllerM4-armclang), published by GitHub user eternal-echo
- **Edition read:** commit cf75bb6, 2024-09-19, read on 2026-12-29
- **Covers:** An older firmware project for the sister board with a Chinese explanation of how it handles packets. By an independent developer; background only, it was not built or checked.
- **Terms found:** No license detected

### fkie-async-web-server-cpp-source

- **What:** [fkie/async_web_server_cpp](https://github.com/fkie/async_web_server_cpp/tree/a12cd9cec5e1906a6ba8142de73694c860c94ee7), published by Fraunhofer FKIE
- **Edition read:** commit a12cd9c, 2021-09-10, read on 2026-12-29
- **Covers:** The library under the robot's video server; the robot's copy is this commit, unchanged.
- **Terms found:** BSD (LICENSE file)
- **How this spec uses it:** restated
- **Describes:** async_web_server_cpp ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package))
- **Cited by:** [Third-party software](../rebuild/third-party-software.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### gct-usb4105-drawing

- **What:** [USB4105 USB Type C receptacle for USB 2.0, SMT type, PCB top mount](https://gct.co/files/drawings/usb4105.pdf), published by Global Connector Technology (GCT)
- **Edition read:** revision B4, 2023-12-19, 2 sheets, read on 2026-12-29
- **Covers:** An example of a USB-C socket with 16 contacts for 5 A that lies on the board and needs no cut-out, for a copy of the control board. Not the maker's part.
- **Terms found:** the drawing says that it must not be copied without permission
- **Cited by:** [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

### gitwangkai-aurora-930-library-copy

- **What:** [Haier_robot_ws, folder src/aid-ros-driver/src/deptrum-ros-driver-aurora930](https://github.com/gitwangkai/Haier_robot_ws), published by GitHub user gitwangkai; library and driver by Deptrum
- **Edition read:** commit 8c0dbc2, 2026-12-23, read on 2027-01-01
- **Covers:** A copy of the depth camera's driver in the code of another robot, with the compiled library 1.1.22 for 64-bit ARM in the folder ext/deptrum-stream-aurora900-linux-aarch64-v1.1.22-18.04/samples/bin. By size and SHA-256 that library equals the examined robot's. Of the driver's other files, 13 differ from the robot's and five header files of glog are missing. Published by someone other than the camera's maker.
- **Terms found:** no license found on the repository; the driver's files say all rights reserved
- **How this spec uses it:** restated
- **Cited by:** [Software without source](../rebuild/software-without-source.md); [Third-party software](../rebuild/third-party-software.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### google-hand-landmarker-model

- **What:** [hand_landmarker.task, float16, version 1](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task), published by Google
- **Edition read:** 7819105 bytes, sha256 fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1, read on 2026-12-29
- **Covers:** The model file that finds the joints of a hand.
- **Terms found:** none found
- **Describes:** hand_landmarker.task ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source))
- **Cited by:** [App programs: ball kicking and hand signs](../rebuild/app-programs-kick-gestures-actions.md); [Example programs: hands, faces and bodies](../rebuild/example-programs-hands-and-bodies.md); [Software without source](../rebuild/software-without-source.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### google-mediapipe-source

- **What:** [google-ai-edge/mediapipe, tag v0.10.9](https://github.com/google-ai-edge/mediapipe/tree/v0.10.9), published by Google
- **Edition read:** tag v0.10.9, read on 2026-12-29
- **Covers:** Detection of hands, faces and bodies, used by the maker's examples.
- **Terms found:** Apache-2.0
- **Describes:** hand_landmarker.task ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); gesture_recognizer.task, classifier.tflite, detector.tflite, deeplabv3.tflite ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); mediapipe ([Software stack](../software/software-stack.md#packages-in-the-container-worth-knowing))

<details>
<summary>Cited by 6 pages</summary>

- [App programs: ball kicking and hand signs](../rebuild/app-programs-kick-gestures-actions.md)
- [Example programs: hands, faces and bodies](../rebuild/example-programs-hands-and-bodies.md)
- [Picture helpers of the examples](../rebuild/maker-libraries-picture-helpers.md)
- [Software without source](../rebuild/software-without-source.md)
- [The maker's ROS 2 workspace](../software/ros2-workspace.md)
- [Software stack](../software/software-stack.md)

</details>

### grzegorzewskiszymon-rrc-lite-firmware-source

- **What:** [RosRobotController (RosRobotControllerLite_ros_250811)](https://github.com/GrzegorzewskiSzymon/RosRobotController), published by GitHub user GrzegorzewskiSzymon; code by Hiwonder
- **Edition read:** commit c8afd85, 2026-06-12, read on 2026-12-29
- **Covers:** Source for the maker's Lite control board: buttons, lights, I2C done in software. For comparison only.
- **Terms found:** no license found; it carries the maker's copyright lines. Link only, copy nothing
- **How this spec uses it:** restated
- **Cited by:** [Control board firmware design](../rebuild/control-board-firmware-design.md); [The control board's firmware](../software/control-board-firmware.md)

### hbiyik-hid-shanwan-source

- **What:** [hbiyik/hid-shanwan](https://github.com/hbiyik/hid-shanwan), published by GitHub user hbiyik
- **Edition read:** commit ec33e56, 2022-03-30, read on 2026-12-29
- **Covers:** Report descriptors, button names and two USB recordings, taken from a real device, of a gamepad receiver with the USB numbers 2563:0575 and of its second mode (20BC:0055), into which some requests throw it. Not the robot's receiver.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Wireless gamepad with its receiver ([Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md))
- **Cited by:** [Components](../hardware/components.md); [Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md); [Control board firmware: sensor, display and controls](../rebuild/control-board-firmware-devices.md); [Small devices](../rebuild/small-devices-integration.md)

### hinoonyaso-ros-robot-controller-source

- **What:** [ros_robot_controller_cpp (in AI_secretary_robot)](https://github.com/hinoonyaso/AI_secretary_robot/tree/main/src/control/ros_robot_controller_cpp), published by GitHub user hinoonyaso
- **Edition read:** commit d57805e, read on 2026-12-29
- **Covers:** A rewrite of the maker's Python driver for the control board, written for the JetRover. By an independent developer, who calls it a scaffold; it was not run.
- **Terms found:** package.xml says MIT; no license file at the root
- **Cited by:** [Control board serial protocol](../api/control-board-serial-protocol.md)

### hmarthens1-rrc-lite-firmware-lab

- **What:** [Lab 02 - RRC Lite Firmware (rpi5-ros2-rrclite)](https://github.com/hmarthens1/rpi5-ros2-rrclite/blob/4991dc22cedf46aa15f900b19e5c4e4ce6d7d5d1/Lab_02/index.md), published by GitHub user hmarthens1
- **Edition read:** commit 4991dc2, 2026-10-20, read on 2026-12-29
- **Covers:** Saving, comparing and writing the program of the maker's Lite control board from Linux over its USB cable. Not tried on a ROSpider.
- **Terms found:** none found
- **How this spec uses it:** restated

<details>
<summary>Cited by 10 pages</summary>

- [Control board serial protocol](../api/control-board-serial-protocol.md)
- [Control board microcontroller](../hardware/control-board-microcontroller.md)
- [Control board](../hardware/control-board.md)
- [Hazards](hazards.md)
- [The maker's material](maker-material.md)
- [Open questions to look up or ask](open-questions-other.md)
- [From parts to a walking robot](../rebuild/commissioning.md)
- [Control board firmware design](../rebuild/control-board-firmware-design.md)
- [What a rebuild takes](../rebuild/rebuild-overview.md)
- [The control board's firmware](../software/control-board-firmware.md)

</details>

### huaneng-mlt-8530-data-sheet

- **What:** [Specification, model MLT-8530](https://datasheet.lcsc.com/datasheet/pdf/429a3f1176f34fa8b02d5f08c113d47d.pdf), published by Jiangsu Huaneng Electronics
- **Edition read:** 2017-05-22, read on 2026-12-29
- **Covers:** Ratings, drive signal and size of the buzzer. A distributor's copy (LCSC); the manufacturer's site was not tried.
- **Terms found:** none found
- **Describes:** Buzzer of the control board ([Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md))

<details>
<summary>Cited by 6 pages</summary>

- [Components](../hardware/components.md)
- [Control board](../hardware/control-board.md)
- [Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md)
- [Control board circuit](../rebuild/control-board-circuit.md)
- [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)
- [Small devices](../rebuild/small-devices-integration.md)

</details>

### iflytek-msc-api-documentation

- **What:** [MSC for Windows&Linux API (in Chinese)](https://www.xfyun.cn/doc/mscapi/Windows&Linux/wlapi.html), published by iFLYTEK Open Platform
- **Edition read:** undated, in Chinese, read on 2026-12-29
- **Covers:** The functions of the closed speech library that the maker's program for the six-microphone array uses.
- **Terms found:** none found
- **Describes:** Six-microphone array ([Sound](../hardware/sound.md#documents-and-full-records)); libmsc.so ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); common.jet ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source))
- **Cited by:** [Components](../hardware/components.md); [Sound](../hardware/sound.md); [Software without source](../rebuild/software-without-source.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### injoinic-ip2723t-data-sheet

- **What:** [IP2723T - multi-protocol fast charge IC for USB-C ports (in Chinese)](https://atta.szlcsc.com/upload/public/pdf/source/20210701/C2838875_666915D3270A55C14E1355E28560FD2D.pdf), published by Injoinic
- **Edition read:** V1.0, 2020, in Chinese, read on 2026-12-29
- **Covers:** Charging protocols, pins and circuit of the controller for the USB-C power output. A distributor's copy (LCSC), because the manufacturer's page did not open.
- **Terms found:** none found beyond a copyright line
- **Describes:** IP2723T ([Control board](../hardware/control-board.md#chips))

<details>
<summary>Cited by 8 pages</summary>

- [Control board](../hardware/control-board.md)
- [Power](../hardware/power.md)
- [Wiring](../hardware/wiring.md)
- [Hazards](hazards.md)
- [Control board circuit](../rebuild/control-board-circuit.md)
- [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)
- [Wiring harness](../rebuild/wiring-harness.md)
- [Refitting and first power-on](../teardown/refitting-and-first-power-on.md)

</details>

### introlab-rtabmap-ros-source

- **What:** [introlab/rtabmap_ros (humble-devel branch)](https://github.com/introlab/rtabmap_ros/tree/humble-devel), published by IntRoLab, Universite de Sherbrooke
- **Edition read:** branch humble-devel, read on 2026-12-29
- **Covers:** Mapping with color, depth and lidar together; which settings the installed program still knows. Its tag 0.22.1-humble was read as well.
- **Terms found:** BSD-3-Clause
- **Describes:** ros-humble-rtabmap-ros ([Software stack](../software/software-stack.md#every-listed-package-of-the-container))
- **Cited by:** [Maker applications](../api/maker-applications.md); [ROS 2 launch files](../api/ros2-launch-files.md); [ROS 2 nodes](../api/ros2-nodes.md); [Mapping and navigation set-up](../rebuild/mapping-and-navigation-setup.md); [Software stack](../software/software-stack.md)

### ivmech-ivpid-source

- **What:** [ivmech/ivPID](https://github.com/ivmech/ivPID), published by Ivmech Mechatronics
- **Edition read:** branch master, read on 2026-12-29
- **Covers:** The PID controller that the maker's pid.py is adapted from.
- **Terms found:** GPL-3.0
- **Cited by:** [Python libraries](../api/python-libraries.md); [Maker's shared libraries](../rebuild/maker-libraries.md)

### jacksonw1025-rrc-mini-firmware-source

- **What:** [JetAuto_RCM, folder RosRobotControllerMini](https://github.com/JacksonW1025/JetAuto_RCM), published by GitHub user JacksonW1025; code by Hiwonder
- **Edition read:** commit 69e34f5, 2025-03-11, read on 2026-12-29
- **Covers:** The public source nearest to the ROSpider's firmware file: display task, display command, task structure, servo bus. The maker's code for the JetAuto's board, published by someone else. Never load it on a ROSpider.
- **Terms found:** no license found; it carries the maker's copyright lines. Link only, copy nothing
- **How this spec uses it:** restated
- **Describes:** Firmware of the control board ([The control board's firmware](../software/control-board-firmware.md))
- **Cited by:** [The maker's material](maker-material.md); [The control board's firmware](../software/control-board-firmware.md); [Software stack](../software/software-stack.md)

### jetsonhacks-jetson-nano-header-pinout

- **What:** [NVIDIA Jetson Nano J41 Header Pinout](https://jetsonhacks.com/nvidia-jetson-nano-j41-header-pinout/), published by JetsonHacks
- **Edition read:** undated, read on 2026-12-29
- **Covers:** The pins of the 40-pin header on NVIDIA's own board, from an independent site. Check against the robot before wiring.
- **Terms found:** none found
- **Cited by:** [Lidar serial protocol](../api/lidar-serial-protocol.md); [Buses and registers](../hardware/buses-and-registers.md); [Computer](../hardware/computer.md)

### jravenelco-rrc-extended-firmware-source

- **What:** [Extended firmware for the Hiwonder ROS Robot Controller V1.2](https://github.com/JRavenelco/hiwonder-rrc-extended-firmware), published by GitHub user JRavenelco
- **Edition read:** commit 8b4b73f, 2026-11-22, read on 2026-12-29
- **Covers:** Firmware source for Hiwonder's general-purpose control board V1.2, derived from the maker's, with bench results. By an independent developer. Never load it on a ROSpider: its board is different.
- **Terms found:** no license found; the README says that none is granted for the maker's part
- **Cited by:** [Control board](../hardware/control-board.md)

### jravenelco-rrc-host-protocol

- **What:** [Host protocol](https://github.com/JRavenelco/hiwonder-rrc-extended-firmware/blob/main/docs/PROTOCOL.md), published by GitHub user JRavenelco
- **Edition read:** commit 8b4b73f, 2026-11-22, read on 2026-12-29
- **Covers:** The clearest independent description of the serial frames between computer and control board, with checksum code. By an independent developer for the sister board; at least one function number means something else in newer Hiwonder software.
- **Terms found:** none found for this document
- **Cited by:** [Control board serial protocol](../api/control-board-serial-protocol.md)

### jst-ph-connector-data-sheet

- **What:** [PH Connector, 2.0 mm pitch](https://www.jst-mfg.com/product/pdf/eng/ePH.pdf), published by J.S.T. Mfg. Co., Ltd.
- **Edition read:** created 2026-01-27, 5 pages, sha256 447624f4f2f7d37c58c1eaa7ee314ad757fe7aff48f6186491ef6f69fbc00b96, read on 2026-12-29
- **Covers:** Current and voltage rating and measures of the PH series, the 2.0 mm connector type that the maker names for some bus servo cables.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Wiring](../hardware/wiring.md); [Hazards](hazards.md); [Wiring harness: current limits](../rebuild/wiring-harness-current-limits.md); [Wiring harness: proofs and tests](../rebuild/wiring-harness-tests.md); [Wiring harness](../rebuild/wiring-harness.md)

### jst-sm-connector-data-sheet

- **What:** [SM Connector, 2.5 mm pitch, wire to wire](https://www.jst-mfg.com/product/pdf/eng/eSM.pdf), published by J.S.T. Mfg. Co., Ltd.
- **Edition read:** created 2020-03-04, 5 pages, sha256 05bb0ede946ab6255692e007706c9ac87eece07e2ade4f6dd687723b4a7a3301, read on 2026-12-29
- **Covers:** Current rating and wire range of the SM series, which the plug of the battery in the maker's video resembles.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Wiring harness](../rebuild/wiring-harness.md)

### jst-xh-connector-data-sheet

- **What:** [XH Connector, 2.5 mm pitch](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf), published by J.S.T. Mfg. Co., Ltd.
- **Edition read:** created 2025-07-30, 9 pages, sha256 9426b136902f11900825077535e5c65032b7fbc31ffb59c5e9e1f463bb20fb90, read on 2026-12-29
- **Covers:** Current rating, wire range, order numbers and heights of the XH series, the 2.5 mm connector type that the display's socket looks like.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Wiring harness](../rebuild/wiring-harness.md)

### jst-zh-connector-data-sheet

- **What:** [ZH Connector, 1.5 mm pitch](https://www.jst-mfg.com/product/pdf/eng/eZH.pdf), published by J.S.T. Mfg. Co., Ltd.
- **Edition read:** created 2024-03-11, 6 pages, sha256 ea6ee36db6758fc569e4ae416e89c9db92896482ac3c3a6fb713d66cb513b2c5, read on 2026-12-29
- **Covers:** Current rating, wire range, order numbers and heights of the ZH series, the 1.5 mm connector type of the lidar.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Wiring harness](../rebuild/wiring-harness.md)

### kemet-t52x-data-sheet

- **What:** [KEMET Organic Capacitor (KO-CAP) T52X/T530 Polymer Electrolytic Capacitors](https://content.kemet.com/datasheets/KEM_T2076_T52X-530.pdf), published by KEMET
- **Edition read:** T2076_T52X-530, dated 2026-12-03, 50 pages, read on 2026-12-29
- **Covers:** Examples of the large polarized capacitors of a copy of the control board, with resistance and ripple current. Not the maker's parts.
- **Terms found:** none found on the pages read
- **Cited by:** [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

### kinghelm-kh-sk22f12-data-sheet

- **What:** [KH-SK22F12-G5-8 slide switch, dimension drawing](https://www.kinghelm.net/upload/file/20231220/KH-SK22F12-G5-8.jpg), published by Kinghelm
- **Edition read:** issue A, 2019-08-21, read on 2026-12-29
- **Covers:** Size, contacts and materials of a switch with the type name printed at the power switch S1. It states no current or voltage, and the maker of the fitted switch is not known.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Control board](../hardware/control-board.md); [Control board circuit](../rebuild/control-board-circuit.md); [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

### kitt-ai-snowboy-source

- **What:** [Kitt-AI/snowboy](https://github.com/Kitt-AI/snowboy), published by KITT.AI
- **Edition read:** branch master, commit c9ff036, read on 2026-12-29
- **Covers:** Hotword detector. Its file resources/common.res is byte for byte the common.res in the maker's package speech.
- **Terms found:** Apache License 2.0, also for the compiled detection library and the resource files
- **How this spec uses it:** restated
- **Describes:** detect_jetson_orin.so and seven others ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); common.res ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source))
- **Cited by:** [Software without source](../rebuild/software-without-source.md); [Speech package](../rebuild/speech-package.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### ldrobot-ld06-data-sheet

- **What:** [LD06 data sheet, "Super Mini DTOF Principle Lidar"](https://www.inno-maker.com/wp-content/uploads/2020/11/LDROBOT_LD06_Datasheet.pdf), published by Shenzhen LDROBOT Co., Ltd.
- **Edition read:** not stated, read on 2026-12-29
- **Covers:** Size and mounting holes of the LD06, a lidar without ears whose housing has the shape and the hole pattern that the robot model draws. A reseller's copy (Inno-Maker); none was found at the manufacturer.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Mechanical](../hardware/mechanical.md); [Lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md)

### ldrobot-ld19-data-sheet

- **What:** [LD19 Datasheet (in Chinese)](https://ws.dfrobot.com.cn/Fi2C_5ICX6v1yCkN1mJls6WYbLvt), published by Shenzhen LDROBOT Co., Ltd.
- **Edition read:** V2.5, 2022-04-21, in Chinese, read on 2026-12-29
- **Covers:** Electrical, optical and ranging figures, connector, motor speed control and size of the lidar. That the lidar is an LD19 is not confirmed on its label. A reseller's copy (DFRobot); none was found at the manufacturer.
- **Terms found:** none found
- **Describes:** Lidar (2-D, 360 degrees) ([Lidar](../hardware/lidar.md#socket-position-and-identity)); Lidar ([Lidar](../hardware/lidar.md#socket-position-and-identity))

<details>
<summary>Cited by 9 pages</summary>

- [Lidar serial protocol](../api/lidar-serial-protocol.md)
- [Components](../hardware/components.md)
- [Lidar](../hardware/lidar.md)
- [Mechanical](../hardware/mechanical.md)
- [Sensors](../hardware/sensors.md)
- [Known problems](known-problems.md)
- [The maker's material](maker-material.md)
- [System overview](system-overview.md)
- [Lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md)

</details>

### ldrobot-ld19-development-manual

- **What:** [LD19 Development Manual](https://elecrow.com/download/product/SLD06360F/LD19_Development%20Manual_V2.3.pdf), published by Shenzhen LDROBOT Co., Ltd.
- **Edition read:** V2.3, 2022-03-15, read on 2026-12-29
- **Covers:** Connector, serial settings, packet layout with checksum and a worked example, and coordinates of the lidar. That the lidar is an LD19 is not confirmed on its label. A reseller's copy (Elecrow); none was found at the manufacturer.
- **Terms found:** none found
- **Describes:** Lidar (2-D, 360 degrees) ([Lidar](../hardware/lidar.md#socket-position-and-identity)); Lidar serial protocol ([Software stack](../software/software-stack.md#every-software-part)); Lidar ([Lidar](../hardware/lidar.md#socket-position-and-identity))

<details>
<summary>Cited by 12 pages</summary>

- [Lidar serial protocol](../api/lidar-serial-protocol.md)
- [Buses and registers](../hardware/buses-and-registers.md)
- [Components](../hardware/components.md)
- [Lidar](../hardware/lidar.md)
- [Mechanical](../hardware/mechanical.md)
- [Sensors](../hardware/sensors.md)
- [The maker's material](maker-material.md)
- [System overview](system-overview.md)
- [Lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md)
- [Lidar driver: packets, turns and scans](../rebuild/lidar-and-camera-lidar-driver.md)
- [Software stack](../software/software-stack.md)
- [Teardown plan](../teardown/teardown-plan.md)

</details>

### ldrobot-ldlidar-ros2-source

- **What:** [ldlidar_stl_ros2: LDROBOT DTOF LiDAR ROS2 Package](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2), published by Shenzhen LDROBOT Co., Ltd. (GitHub account ldrobotSensorTeam)
- **Edition read:** master at bf668a8, 2023-05-08, read on 2026-12-29
- **Covers:** The manufacturer's ROS 2 driver, whose package and node names the maker's launch file uses. The robot's copy is this commit; only the port name in one unused launch file was changed.
- **Terms found:** MIT
- **Describes:** Lidar (2-D, 360 degrees) ([Lidar](../hardware/lidar.md#socket-position-and-identity)); Workspaces with other people's ROS packages ([The maker's ROS 2 workspace](../software/ros2-workspace.md)); Lidar driver ([Software stack](../software/software-stack.md#every-software-part)); Lidar serial protocol ([Software stack](../software/software-stack.md#every-software-part)); Lidar ([Lidar](../hardware/lidar.md#socket-position-and-identity)); ldlidar_stl_ros2 ([The maker's ROS 2 workspace](../software/ros2-workspace.md#third-party-packages-built-from-source))

<details>
<summary>Cited by 20 pages</summary>

- [Lidar serial protocol](../api/lidar-serial-protocol.md)
- [ROS 2 launch files](../api/ros2-launch-files.md)
- [ROS 2 message types](../api/ros2-message-types.md)
- [ROS 2 nodes](../api/ros2-nodes.md)
- [ROS 2 parameters](../api/ros2-parameters.md)
- [ROS 2 topics](../api/ros2-topics.md)
- [Sensor interfaces](../api/sensor-interfaces.md)
- [Components](../hardware/components.md)
- [Lidar](../hardware/lidar.md)
- [Mechanical](../hardware/mechanical.md)
- [Sensors](../hardware/sensors.md)
- [Known problems](known-problems.md)
- [The maker's material](maker-material.md)
- [System overview](system-overview.md)
- [Lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md)
- [Lidar driver: packets, turns and scans](../rebuild/lidar-and-camera-lidar-driver.md)
- [ROS 2 set-up: delivery settings](../rebuild/ros-setup-delivery.md)
- [Third-party software](../rebuild/third-party-software.md)
- [The maker's ROS 2 workspace](../software/ros2-workspace.md)
- [Software stack](../software/software-stack.md)

</details>

### ldrobot-stl-19p-data-sheet

- **What:** [LiDAR Sensor STL-19P Datasheet](https://files.waveshare.com/wiki/D500-LiDAR-Kit/LDROBOT_STL-19P_Datasheet_EN_v1.0%281%29.pdf), published by Shenzhen LDROBOT Co., Ltd.
- **Edition read:** V1.0, 2023-09-28, read on 2026-12-29
- **Covers:** Ranging, electrical and optical figures, size, connector, serial settings and axes of the STL-19P, the lidar that Hiwonder's product page names: 5000 readings a second, 0.72 degrees apart at 10 turns a second, 0.03 to 12 m on a white target, 290 mA working current. Which lidar the robot has is not confirmed on its label. A reseller's copy (Waveshare); none was found at the manufacturer.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Lidar (2-D, 360 degrees) ([Lidar](../hardware/lidar.md#socket-position-and-identity)); Lidar ([Lidar](../hardware/lidar.md#socket-position-and-identity))

<details>
<summary>Cited by 8 pages</summary>

- [Components](../hardware/components.md)
- [Lidar](../hardware/lidar.md)
- [Mechanical](../hardware/mechanical.md)
- [Sensors](../hardware/sensors.md)
- [System overview](system-overview.md)
- [Lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md)
- [Wiring harness: current limits](../rebuild/wiring-harness-current-limits.md)
- [Wiring harness](../rebuild/wiring-harness.md)

</details>

### lewisxhe-sensorlib-issue-2

- **What:** [Question: QMI8658 example gets 1/2 of true acceleration value when gyro is disabled](https://github.com/lewisxhe/SensorLib/issues/2), published by GitHub page of lewisxhe/SensorLib, a user's report
- **Edition read:** closed 2024-09-23, read on 2026-12-29
- **Covers:** What the QMI8658's self-test bits do when a program leaves them on.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [IMU](../hardware/imu.md)

### lewisxhe-sensorlib-source

- **What:** [lewisxhe/SensorLib, tag v0.2.1](https://github.com/lewisxhe/SensorLib/tree/v0.2.1), published by GitHub user lewisxhe
- **Edition read:** tag v0.2.1, 2024-09-19, read on 2026-12-29
- **Covers:** A public sensor library whose QMI8658 driver and example settings match those in the ROSpider's firmware file.
- **Terms found:** MIT
- **How this spec uses it:** restated
- **Describes:** QMI8658 ([Control board](../hardware/control-board.md#chips)); IMU (inertial sensor) ([IMU](../hardware/imu.md#at-a-glance))
- **Cited by:** [Control board](../hardware/control-board.md); [IMU](../hardware/imu.md); [Mechanical](../hardware/mechanical.md); [Sensors](../hardware/sensors.md); [The control board's firmware](../software/control-board-firmware.md)

### linux-kernel-gpio-sysfs

- **What:** [GPIO Sysfs Interface for Userspace](https://www.kernel.org/doc/Documentation/gpio/sysfs.txt), published by Linux kernel project
- **Edition read:** undated, read on 2026-12-29
- **Covers:** What the kernel does when a program makes a pin an output through its file direction, and at which level the pin then starts.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Python libraries](../api/python-libraries.md); [Maker's shared libraries](../rebuild/maker-libraries.md)

### linux-max77620-binding

- **What:** [MAX77620 Power management IC from Maxim Semiconductor (device tree binding)](https://www.kernel.org/doc/Documentation/devicetree/bindings/mfd/max77620.txt), published by Linux kernel project
- **Edition read:** undated, read on 2026-12-29
- **Covers:** How the Linux kernel describes the module's power management chip: address, interrupts and power sequence. The chip's data sheet was not found.
- **Terms found:** none found
- **Describes:** MAX77620 ([Computer](../hardware/computer.md#chips-of-the-module)); Computer temperature, PMIC-Die ([Sensors](../hardware/sensors.md#where-each-one-sits))
- **Cited by:** [Computer](../hardware/computer.md); [Sensors](../hardware/sensors.md)

### linux-rts5411-binding

- **What:** [Realtek RTS5411 USB 3.0 hub controller (device tree binding)](https://www.kernel.org/doc/Documentation/devicetree/bindings/usb/realtek%2Crts5411.yaml), published by Linux kernel project
- **Edition read:** undated, read on 2026-12-29
- **Covers:** Which USB numbers belong to the RTS5411 hub family.
- **Terms found:** none found
- **Describes:** Makes the four USB sockets from one USB port of the module. The system sees it twice, once for USB 2 and once for USB 3. ([Computer](../hardware/computer.md#chips-of-the-carrier-board-and-the-radio))
- **Cited by:** [Computer](../hardware/computer.md)

### linux-tegra210-device-tree

- **What:** [tegra210.dtsi: the Linux kernel's description of the processor Tegra X1 (Tegra210)](https://github.com/torvalds/linux/blob/v6.12/arch/arm64/boot/dts/nvidia/tegra210.dtsi), published by Linux kernel project
- **Edition read:** tag v6.12, read on 2027-01-01
- **Covers:** The names and base addresses of the processor's built-in units. NVIDIA's reference manual, which needs a login, may spell the names otherwise.
- **Terms found:** GPL-2.0 in the file's header
- **How this spec uses it:** restated
- **Cited by:** [Buses and registers](../hardware/buses-and-registers.md)

### linux-tty-source

- **What:** [Linux 4.9, the files for serial ports (drivers/tty and the USB modem class driver)](https://github.com/torvalds/linux/tree/v4.9/drivers/tty), published by Linux kernel project
- **Edition read:** tag v4.9; the robot's kernel is NVIDIA's 4.9, whose copy of these files was not compared, read on 2026-12-29
- **Covers:** That Linux switches RTS and DTR on when a serial port is opened.
- **Terms found:** GPL-2.0
- **How this spec uses it:** restated
- **Cited by:** [Board driver library](../rebuild/board-driver-library.md)

### littelfuse-mini-blade-fuse-data-sheet

- **What:** [MINI Blade Fuse Rated 32V, series 297](https://cdn-reichelt.de/documents/datenblatt/C400/297-SERIES_ENG_TDS.pdf), published by Littelfuse
- **Edition read:** 2008, 2 pages, sha256 aa29e8ad40acfc205c0a85407628b312e910cdfebe49b062f020a12af563033d, read on 2026-12-29
- **Covers:** Opening times of a common in-line fuse at several times its rating, for the fuse that this spec adds to the battery lead. It is not a part of the original. A distributor's copy (Reichelt).
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Wiring harness: current limits](../rebuild/wiring-harness-current-limits.md)

### maker-android-app

- **What:** [WonderNex-V1.1.3.apk, the phone program for Android](https://drive.google.com/drive/folders/1SzHDghipgb-eiQit991knCaPnlXYtHrh#WonderNex-V1.1.3.apk), published by Hiwonder
- **Edition read:** 1.1.3 (version code 6), 15306337 bytes, sha256 01b66e8bb6448bc65c6e9910289f1b1a45e85bcbf4ec498a7e53b1d3c798cce2, read on 2026-12-29
- **Covers:** The phone program that controls the ROSpider and other Hiwonder robots: the topics and services it uses. Its code was read, the program was not run.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** WonderNex, phone program for Android ([Software stack](../software/software-stack.md#every-software-part))

<details>
<summary>Cited by 8 pages</summary>

- [Maker applications](../api/maker-applications.md)
- [Network services](../api/network-services.md)
- [ROS 2 topics](../api/ros2-topics.md)
- [Stored motions and stances](../api/stored-motions.md)
- [The maker's material](maker-material.md)
- [Phone app and PC program](../rebuild/phone-app-and-pc-program.md)
- [Stored motion files](../rebuild/stored-motion-files.md)
- [Software stack](../software/software-stack.md)

</details>

### maker-assembly-videos

- **What:** [ROSpider ROS2 Tutorials (YouTube playlist)](https://www.youtube.com/playlist?list=PLFbzd0m6AcmKRgvwlMZkxmDms8BGc_XYk), published by Hiwonder
- **Edition read:** 3 videos, published 2026-03-13, read on 2026-12-29
- **Covers:** Video 1 mounts the arm (1:27), video 2 the depth camera (1:58), video 3 joins the cables and the battery (3:46). The best source for the routes of the cables, the plugs and the battery pack. Watched without sound; seen were video 1 except 0:48 to 0:53, video 2 up to 1:28, and video 3 except short gaps. The robot in them has a Jetson Orin computer and the six-microphone array.
- **Terms found:** not read (YouTube's terms)
- **How this spec uses it:** restated

<details>
<summary>Cited by 6 pages</summary>

- [Power](../hardware/power.md)
- [Wiring](../hardware/wiring.md)
- [The maker's material](maker-material.md)
- [Bill of materials](../rebuild/bill-of-materials.md)
- [Wiring harness](../rebuild/wiring-harness.md)
- [Teardown plan](../teardown/teardown-plan.md)

</details>

### maker-aurora-930-documentation-source

- **What:** [Hiwonder-docs/Aurora930-Pro](https://github.com/Hiwonder-docs/Aurora930-Pro), published by Hiwonder
- **Edition read:** branch main, commit 94acc85, 2025-10-25, read on 2026-12-29
- **Covers:** The text of Hiwonder's pages on the depth camera as files, with the appendix that links to the driver and viewer downloads.
- **Terms found:** none found
- **How this spec uses it:** restated

### maker-aurora-930-introduction

- **What:** [1. Introduction to Depth Camera (Aurora930 Pro Documentation)](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/1.Introduction_to_Depth_Camera.html), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** The parts and specification table of the Aurora930 Pro as Hiwonder sells it. Size, range and frame rate differ from the manufacturer's document.
- **Terms found:** none found
- **Describes:** Depth camera ([Depth camera](../hardware/depth-camera.md#at-a-glance)); Depth camera ([Depth camera](../hardware/depth-camera.md#reference))

<details>
<summary>Cited by 6 pages</summary>

- [Components](../hardware/components.md)
- [Depth camera](../hardware/depth-camera.md)
- [Mechanical](../hardware/mechanical.md)
- [Sensors](../hardware/sensors.md)
- [The maker's material](maker-material.md)
- [System overview](system-overview.md)

</details>

### maker-aurora-930-ros-guide

- **What:** [2. Configuration and Usage in ROS (Aurora930 Pro Documentation)](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/2.Configuration_and_Usage_in_ROS.html), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** Building, installing and starting the depth camera's driver package in ROS 1 and ROS 2. The driver's source is entered as deptrum-aurora-930-ros2-driver-source.
- **Terms found:** none found
- **Describes:** Depth camera ([Depth camera](../hardware/depth-camera.md#reference))

<details>
<summary>Cited by 8 pages</summary>

- [ROS 2 nodes](../api/ros2-nodes.md)
- [ROS 2 parameters](../api/ros2-parameters.md)
- [Sensor interfaces](../api/sensor-interfaces.md)
- [Depth camera](../hardware/depth-camera.md)
- [Mechanical](../hardware/mechanical.md)
- [Sensors](../hardware/sensors.md)
- [The maker's material](maker-material.md)
- [Lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md)

</details>

### maker-buslinker-v3-documentation

- **What:** [BusLinker Documentation (Hiwonder-docs/BusLinker-vite)](https://github.com/Hiwonder-docs/BusLinker-vite), published by Hiwonder
- **Edition read:** commit e9e9066, 2026-12-02, read on 2026-12-29
- **Covers:** The newer debugging board V3.0 with the program ServoStudio, for servos with a magnetic encoder. Not shown to work with the ROSpider's servos.
- **Terms found:** none found

### maker-camera-course-folder

- **What:** [4. Monocular and Depth Camera Foundation Course (Google Drive folder)](https://drive.google.com/drive/folders/170wPjYTfC_3B_QpXjIbL8LHh10Hh2qCQ), published by Hiwonder
- **Edition read:** undated; its PDFs are of 2025, read on 2026-12-29
- **Covers:** Courses for the depth camera and the USB camera, driver source for ROS 1 and ROS 2, and the camera maker's viewer programs. It holds what the two broken shortcuts in folder 4 of the Jetson Nano download folder should lead to.
- **Terms found:** none found on the folder; driver files in it say all rights reserved
- **Cited by:** [The maker's material](maker-material.md)

### maker-code

- **What:** [Hiwonder/ROSpider on GitHub, branch Jetson_Nano_ROS2](https://github.com/Hiwonder/ROSpider), published by Hiwonder
- **Edition read:** commit 0df62456a4b9d780077ccf8d1a7fb6b177e92e7b of 2026-12-14, read on 2026-12-28
- **Covers:** The maker's ROS 2 workspace. An interface definition may be printed unchanged on a page, marked as the maker's; the message and service definitions are copied unchanged into upstream/. Other code is cited by file and function.
- **Terms found:** MIT License, Copyright (c) 2026 Hiwonder (LICENSE file at the root). Most packages' own manifests declare no license yet; three state Apache-2.0. Compiled third-party files in it may carry other terms.
- **How this spec uses it:** copied
- **Describes:** Body and six legs ([Mechanical](../hardware/mechanical.md)); Arm with its gripper ([Mechanical](../hardware/mechanical.md)); The maker's ROS 2 workspace ([The maker's ROS 2 workspace](../software/ros2-workspace.md)); Serial protocol between computer and control board ([Software stack](../software/software-stack.md#who-made-which-part)); kinematics.so ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); forward_kinematics.so ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); inverse_kinematics.so ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); app ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-package-of-the-makers)); bringup ([The maker's ROS 2 workspace](../software/ros2-workspace.md#packages-at-work-after-power-on)); arm_kinematics ([The maker's ROS 2 workspace](../software/ros2-workspace.md#packages-at-work-after-power-on)); arm_kinematics_msgs ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-package-of-the-makers)); controller ([The maker's ROS 2 workspace](../software/ros2-workspace.md#packages-at-work-after-power-on)); kinematics ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-package-of-the-makers)); kinematics_msgs ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-package-of-the-makers)); ros_robot_controller ([The maker's ROS 2 workspace](../software/ros2-workspace.md#packages-at-work-after-power-on)); ros_robot_controller_msgs ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-package-of-the-makers)); sdk ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-package-of-the-makers)); servo_controller ([The maker's ROS 2 workspace](../software/ros2-workspace.md#packages-at-work-after-power-on)); servo_controller_msgs ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-package-of-the-makers)); interfaces ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-package-of-the-makers)); example ([The maker's ROS 2 workspace](../software/ros2-workspace.md#packages-that-you-start-yourself)); large_models ([The maker's ROS 2 workspace](../software/ros2-workspace.md#packages-that-you-start-yourself)); large_models_msgs ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-package-of-the-makers)); large_models_examples ([The maker's ROS 2 workspace](../software/ros2-workspace.md#packages-that-you-start-yourself)); navigation ([The maker's ROS 2 workspace](../software/ros2-workspace.md#packages-that-you-start-yourself)); peripherals ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-package-of-the-makers)); rospider_description ([The maker's ROS 2 workspace](../software/ros2-workspace.md#packages-at-work-after-power-on)); slam ([The maker's ROS 2 workspace](../software/ros2-workspace.md#packages-that-you-start-yourself)); xf_mic_asr_offline ([The maker's ROS 2 workspace](../software/ros2-workspace.md#packages-that-you-start-yourself)); xf_mic_asr_offline_msgs ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-package-of-the-makers)); competition ([The maker's ROS 2 workspace](../software/ros2-workspace.md#packages-that-you-start-yourself)); robot_moveit_config ([The maker's ROS 2 workspace](../software/ros2-workspace.md#packages-that-you-start-yourself))

<details>
<summary>Cited by 135 pages</summary>

- [Control board reports](../api/control-board-reports.md)
- [Control board serial protocol](../api/control-board-serial-protocol.md)
- [Control layers](../api/control-layers.md)
- [Lidar serial protocol](../api/lidar-serial-protocol.md)
- [Maker applications](../api/maker-applications.md)
- [Manipulator](../api/manipulator.md)
- [Network services](../api/network-services.md)
- [Python call reference](../api/python-call-reference.md)
- [Python libraries](../api/python-libraries.md)
- [ROS 2 basics on this robot](../api/ros2-basics.md)
- [ROS 2 launch files](../api/ros2-launch-files.md)
- [ROS 2 message types](../api/ros2-message-types.md)
- [ROS 2 nodes](../api/ros2-nodes.md)
- [ROS 2 parameters](../api/ros2-parameters.md)
- [ROS 2 services and actions](../api/ros2-services.md)
- [ROS 2 topics](../api/ros2-topics.md)
- [Sensor interfaces](../api/sensor-interfaces.md)
- [Servo bus protocol](../api/servo-bus-protocol.md)
- [Servo control](../api/servo-control.md)
- [Stored motions and stances](../api/stored-motions.md)
- [Display, buzzer, lights, buttons and gamepad from a program](../api/using-display-and-controls.md)
- [Walking](../api/walking.md)
- [Buses and registers](../hardware/buses-and-registers.md)
- [Components](../hardware/components.md)
- [Computer](../hardware/computer.md)
- [Control board microcontroller](../hardware/control-board-microcontroller.md)
- [Control board](../hardware/control-board.md)
- [Depth camera](../hardware/depth-camera.md)
- [Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md)
- [Expansion board](../hardware/expansion-board.md)
- [IMU](../hardware/imu.md)
- [Lidar](../hardware/lidar.md)
- [Mechanical](../hardware/mechanical.md)
- [Power](../hardware/power.md)
- [Sensors](../hardware/sensors.md)
- [Servos](../hardware/servos.md)
- [Sound](../hardware/sound.md)
- [Specifications](../hardware/specifications.md)
- [As examined](as-examined.md)
- [Conventions](conventions.md)
- [Hazards](hazards.md)
- [Known problems](known-problems.md)
- [The maker's material](maker-material.md)
- [Open questions to look up or ask](open-questions-other.md)
- [Open questions for the robot switched on](open-questions-robot-on.md)
- [Quick start](quick-start.md)
- [System overview](system-overview.md)
- [Check a rebuilt robot against the original](../rebuild/acceptance-tests.md)
- [App programs: dances](../rebuild/app-programs-dances.md)
- [App programs: ball kicking and hand signs](../rebuild/app-programs-kick-gestures-actions.md)
- [App programs: ball kicking and hand signs, tests](../rebuild/app-programs-kick-gestures-tests.md)
- [App programs: package and launch files](../rebuild/app-programs-launch-files.md)
- [App programs: frame, lidar and balancing](../rebuild/app-programs-lidar-line-tracking.md)
- [App programs: line following and object tracking](../rebuild/app-programs-line-and-object.md)
- [Bill of materials](../rebuild/bill-of-materials.md)
- [Board driver library](../rebuild/board-driver-library.md)
- [Board driver program](../rebuild/board-driver-program.md)
- [Board driver: tests](../rebuild/board-driver-tests.md)
- [Camera calibrations](../rebuild/camera-calibrations.md)
- [Fill the container](../rebuild/commissioning-container.md)
- [First movements: directions, travel and a program](../rebuild/commissioning-joints.md)
- [From parts to a walking robot](../rebuild/commissioning.md)
- [Control board firmware design](../rebuild/control-board-firmware-design.md)
- [Example programs: the package, walking and posture](../rebuild/example-programs-body-and-vision.md)
- [Example programs: camera pictures, tests](../rebuild/example-programs-camera-pictures-tests.md)
- [Example programs: camera pictures](../rebuild/example-programs-camera-pictures.md)
- [Example programs: depth camera](../rebuild/example-programs-depth-and-detection.md)
- [Example programs: hands, faces and bodies](../rebuild/example-programs-hands-and-bodies.md)
- [Example programs: object detection](../rebuild/example-programs-object-detection.md)
- [Example programs: shape sorting and volume](../rebuild/example-programs-shapes-and-volume.md)
- [Example programs that carry objects: tests for picking a block](../rebuild/example-programs-transport-picking-tests.md)
- [Example programs that carry objects: picking a block](../rebuild/example-programs-transport-picking.md)
- [Example programs that carry objects: what to repair](../rebuild/example-programs-transport-repairs.md)
- [Example programs that carry objects](../rebuild/example-programs-transport.md)
- [File formats](../rebuild/file-formats.md)
- [Frame and legs](../rebuild/frame-and-legs.md)
- [Frame: arm and gripper parts](../rebuild/frame-arm-parts.md)
- [Frame: body parts](../rebuild/frame-body-parts.md)
- [Frame: faces, bends and flat blanks](../rebuild/frame-faces-and-blanks.md)
- [Frame: leg parts](../rebuild/frame-leg-parts.md)
- [Frame: corrections, screws and pivots](../rebuild/frame-screws-and-fits.md)
- [Gamepad and keyboard programs](../rebuild/gamepad-and-keyboard-programs.md)
- [Helper scripts: files the robot works without](../rebuild/helper-scripts-spare-files.md)
- [Helper scripts](../rebuild/helper-scripts.md)
- [Interface definitions](../rebuild/interface-definitions.md)
- [Large-model programs: function calling](../rebuild/large-model-programs-functions-and-demonstrations.md)
- [Large-model programs: places and carrying](../rebuild/large-model-programs-places-and-carrying.md)
- [Large-model programs: the pick-up program](../rebuild/large-model-programs-the-pick-up-program.md)
- [Large-model programs: walking and seeing](../rebuild/large-model-programs-walking-and-seeing.md)
- [Large-model programs: speech and answers](../rebuild/large-model-programs.md)
- [Launch tree: views on a screen](../rebuild/launch-tree-views.md)
- [Launch tree](../rebuild/launch-tree.md)
- [Lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md)
- [Picture helpers of the examples](../rebuild/maker-libraries-picture-helpers.md)
- [Voice helpers](../rebuild/maker-libraries-voice-helpers.md)
- [Maker's shared libraries](../rebuild/maker-libraries.md)
- [Manipulator kinematics program: tests](../rebuild/manipulator-kinematics-program-tests.md)
- [Manipulator kinematics program](../rebuild/manipulator-kinematics-program.md)
- [Mapping and navigation: maps and views](../rebuild/mapping-and-navigation-maps-and-views.md)
- [Mapping and navigation set-up](../rebuild/mapping-and-navigation-setup.md)
- [Mapping and navigation: repairs and tests](../rebuild/mapping-and-navigation-tests.md)
- [Phone app and PC program](../rebuild/phone-app-and-pc-program.md)
- [What a rebuild takes](../rebuild/rebuild-overview.md)
- [Robot description](../rebuild/robot-description.md)
- [ROS 2 set-up: delivery settings](../rebuild/ros-setup-delivery.md)
- [ROS 2 set-up: processes and start order](../rebuild/ros-setup-processes.md)
- [ROS 2 set-up](../rebuild/ros-setup.md)
- [Servo behavior and bus adapter](../rebuild/servo-behavior-and-adapter.md)
- [Servo program](../rebuild/servo-program.md)
- [Servo set-up](../rebuild/servo-setup.md)
- [Settings of programs started by hand](../rebuild/settings-and-calibration-programs-by-hand.md)
- [Settings and calibration](../rebuild/settings-and-calibration.md)
- [Small devices](../rebuild/small-devices-integration.md)
- [Software without source](../rebuild/software-without-source.md)
- [Start-up chain](../rebuild/start-up-chain.md)
- [Stored motion files: public copies and stairs](../rebuild/stored-motion-files-public-and-described.md)
- [Stored motion files](../rebuild/stored-motion-files.md)
- [Voice programs](../rebuild/voice-programs.md)
- [Walking program: commands](../rebuild/walking-program-commands.md)
- [Walking program: gaits](../rebuild/walking-program-gaits.md)
- [Walking program: leg geometry](../rebuild/walking-program-leg-geometry.md)
- [Walking program](../rebuild/walking-program.md)
- [Wiring harness](../rebuild/wiring-harness.md)
- [Accounts and security](../software/accounts-and-security.md)
- [Configuration](../software/configuration.md)
- [The control board's firmware](../software/control-board-firmware.md)
- [Network](../software/network.md)
- [Operations](../software/operations.md)
- [The maker's ROS 2 workspace](../software/ros2-workspace.md)
- [Scripts on the computer and in the container](../software/scripts.md)
- [Software stack](../software/software-stack.md)
- [Start-up](../software/startup.md)
- [Systemd services](../software/systemd-services.md)
- [Refitting and first power-on](../teardown/refitting-and-first-power-on.md)
- [Teardown plan](../teardown/teardown-plan.md)

</details>

### maker-code-issue-1

- **What:** [Asymmetric RM leg geometry in rospider_description](https://github.com/Hiwonder/ROSpider/issues/1), published by Hiwonder's GitHub page, an owner's report
- **Edition read:** opened 2026-08-06, still open and unanswered, read on 2026-12-29
- **Covers:** An owner's report that the right middle foot of the official robot model sits higher than the others and that joint limits are not mirrored. A separate student team reports the same foot fault (rospider-2nd-model-audit).
- **Terms found:** none found
- **Describes:** Body and six legs ([Mechanical](../hardware/mechanical.md))
- **Cited by:** [Components](../hardware/components.md); [Mechanical](../hardware/mechanical.md); [Known problems](known-problems.md); [The maker's material](maker-material.md)

### maker-code-pull-request-2

- **What:** [ros_robot_controller: fix recv thread self-restart crash at boot](https://github.com/Hiwonder/ROSpider/pull/2), published by Hiwonder's GitHub page, an owner's change
- **Edition read:** opened 2026-08-19, still open and unanswered, read on 2026-12-29
- **Covers:** An owner's account and repair of a fault in the control board driver: a read timeout early in start-up ends reception for good. Seen on a robot with an Orin Nano.
- **Terms found:** none found
- **Cited by:** [Control board serial protocol](../api/control-board-serial-protocol.md); [Known problems](known-problems.md); [The maker's material](maker-material.md)

### maker-code-pull-request-3

- **What:** [ros_robot_controller: fix get_state crash on voltage/torque_state query](https://github.com/Hiwonder/ROSpider/pull/3), published by Hiwonder's GitHub page, an owner's change
- **Edition read:** opened 2026-08-19, still open and unanswered, read on 2026-12-29
- **Covers:** An owner's account and repair of a fault that stops the control board driver when servo voltage or torque state is asked for. A second team reports the same cause.
- **Terms found:** none found

<details>
<summary>Cited by 16 pages</summary>

- [ROS 2 message types](../api/ros2-message-types.md)
- [ROS 2 nodes](../api/ros2-nodes.md)
- [ROS 2 services and actions](../api/ros2-services.md)
- [Servo control](../api/servo-control.md)
- [Sensors](../hardware/sensors.md)
- [Servos](../hardware/servos.md)
- [Hazards](hazards.md)
- [Known problems](known-problems.md)
- [The maker's material](maker-material.md)
- [Open questions for the robot switched on](open-questions-robot-on.md)
- [Quick start](quick-start.md)
- [Check a rebuilt robot against the original](../rebuild/acceptance-tests.md)
- [Board driver program](../rebuild/board-driver-program.md)
- [Interface definitions](../rebuild/interface-definitions.md)
- [Operations](../software/operations.md)
- [Teardown plan](../teardown/teardown-plan.md)

</details>

### maker-control-board-firmware

- **What:** [ROSpiderControllerM4.hex, the control board's program](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex), published by Hiwonder
- **Edition read:** no version stated; 295853 bytes, sha256 d5cac1d133d90ec6110f015cfd20cb748b33c4870a4348913efe112984a1e923, read on 2026-12-29
- **Covers:** The program that the maker publishes for the ROSpider's control board: which commands it answers, pins, IMU settings, display, buttons, buzzer, battery alarm. In the download folder under 2. Softwares, 4. Firmware Download Tool. Cited by address in the chip's memory. The examined board probably holds another version (inferred).
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Firmware of the control board ([The control board's firmware](../software/control-board-firmware.md)); Serial protocol between computer and control board ([Software stack](../software/software-stack.md#who-made-which-part)); STM32F407VET6 ([Control board](../hardware/control-board.md#chips)); IMU (inertial sensor) ([IMU](../hardware/imu.md#at-a-glance)); Battery voltage measurement ([Sensors](../hardware/sensors.md#where-each-one-sits)); Wireless gamepad with its receiver ([Sensors](../hardware/sensors.md#where-each-one-sits))

<details>
<summary>Cited by 48 pages</summary>

- [Control board reports](../api/control-board-reports.md)
- [Control board serial protocol](../api/control-board-serial-protocol.md)
- [Control layers](../api/control-layers.md)
- [Python call reference](../api/python-call-reference.md)
- [Python libraries](../api/python-libraries.md)
- [ROS 2 message types](../api/ros2-message-types.md)
- [ROS 2 nodes](../api/ros2-nodes.md)
- [ROS 2 services and actions](../api/ros2-services.md)
- [ROS 2 topics](../api/ros2-topics.md)
- [Sensor interfaces](../api/sensor-interfaces.md)
- [Servo bus protocol](../api/servo-bus-protocol.md)
- [Servo control](../api/servo-control.md)
- [Display, buzzer, lights, buttons and gamepad from a program](../api/using-display-and-controls.md)
- [Buses and registers](../hardware/buses-and-registers.md)
- [Components](../hardware/components.md)
- [Computer](../hardware/computer.md)
- [Control board microcontroller](../hardware/control-board-microcontroller.md)
- [Control board](../hardware/control-board.md)
- [Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md)
- [IMU](../hardware/imu.md)
- [Mechanical](../hardware/mechanical.md)
- [Power](../hardware/power.md)
- [Sensors](../hardware/sensors.md)
- [Servos](../hardware/servos.md)
- [Specifications](../hardware/specifications.md)
- [Wiring](../hardware/wiring.md)
- [As examined](as-examined.md)
- [Conventions](conventions.md)
- [Hazards](hazards.md)
- [Known problems](known-problems.md)
- [The maker's material](maker-material.md)
- [Open questions to look up or ask](open-questions-other.md)
- [Open questions for the robot switched on](open-questions-robot-on.md)
- [Quick start](quick-start.md)
- [System overview](system-overview.md)
- [Bill of materials](../rebuild/bill-of-materials.md)
- [Board driver library](../rebuild/board-driver-library.md)
- [Board driver program](../rebuild/board-driver-program.md)
- [Board driver: tests](../rebuild/board-driver-tests.md)
- [From parts to a walking robot](../rebuild/commissioning.md)
- [Control board firmware design](../rebuild/control-board-firmware-design.md)
- [Interface definitions](../rebuild/interface-definitions.md)
- [What a rebuild takes](../rebuild/rebuild-overview.md)
- [Servo behavior and bus adapter](../rebuild/servo-behavior-and-adapter.md)
- [The control board's firmware](../software/control-board-firmware.md)
- [Software stack](../software/software-stack.md)
- [Start-up](../software/startup.md)
- [Refitting and first power-on](../teardown/refitting-and-first-power-on.md)

</details>

### maker-control-board-installation-guide

- **What:** [ROSpider Controller Installation Guide](https://drive.google.com/drive/folders/1HM3E9xxl7PZJHqrnvMKtVOu6GwA3-yYU#ROSpider%20Controller%20Installation%20Guide.pdf), published by Hiwonder
- **Edition read:** created 2026-05-14, 5 pages, sha256 d74924f079988f55cf2f671d10c6c373b36cf817c999d4e530ced7d94d030f35, read on 2026-12-29
- **Covers:** Pictures of the cables between the control board and each computer (page 3 for the Jetson Nano), and of the order in which the computer and its boards are mounted. Not part of the web manual.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Control board ([Control board](../hardware/control-board.md#identity-and-photographs))

<details>
<summary>Cited by 13 pages</summary>

- [Components](../hardware/components.md)
- [Control board](../hardware/control-board.md)
- [Mechanical](../hardware/mechanical.md)
- [Wiring](../hardware/wiring.md)
- [The maker's material](maker-material.md)
- [System overview](system-overview.md)
- [Bill of materials](../rebuild/bill-of-materials.md)
- [From parts to a walking robot](../rebuild/commissioning.md)
- [Control board circuit](../rebuild/control-board-circuit.md)
- [Frame and legs](../rebuild/frame-and-legs.md)
- [Frame: body parts](../rebuild/frame-body-parts.md)
- [Wiring harness](../rebuild/wiring-harness.md)
- [Teardown plan](../teardown/teardown-plan.md)

</details>

### maker-depth-camera-introduction

- **What:** [1 Introduction to Deptrum Depth Camera](https://drive.google.com/drive/folders/1bd7zg2JFq-uzFDHSLXaKPBB5euOoWMF-#1%20Introduction%20to%20Deptrum%20Depth%20Camera.pdf), published by Hiwonder
- **Edition read:** created 2025-07-25, 3 pages, sha256 42ba7ef0883bc8c229d8b39a2e52fcc44a48d62ff9785ef840e726de5c8f07e9, read on 2026-12-29
- **Covers:** The Aurora 930's parts and specification table in the camera course, with its working range.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Depth camera ([Depth camera](../hardware/depth-camera.md#at-a-glance)); Depth camera ([Depth camera](../hardware/depth-camera.md#reference))
- **Cited by:** [Components](../hardware/components.md); [Depth camera](../hardware/depth-camera.md); [Mechanical](../hardware/mechanical.md); [Sensors](../hardware/sensors.md); [System overview](system-overview.md)

### maker-dimension-drawing

- **What:** [ROSpider dimension drawing (picture on the product page)](https://cdn.shopify.com/s/files/1/0084/2799/5187/files/23_9e091d6f-2760-4c2a-b608-6fb70c047dba.jpg?v=1769676007), published by Hiwonder
- **Edition read:** undated, sha256 dab163099c3a812606604677166f4f550c8125cf5de7448194c1acd852c463bd, read on 2026-12-29
- **Covers:** Outside measures of the robot: body, legs, span, height with the arm up, arm length, and the gripper's opening and width.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Body and six legs ([Mechanical](../hardware/mechanical.md)); Arm with its gripper ([Mechanical](../hardware/mechanical.md))
- **Cited by:** [Components](../hardware/components.md); [Mechanical](../hardware/mechanical.md); [Specifications](../hardware/specifications.md); [The maker's material](maker-material.md)

### maker-download-folder

- **What:** [Jetson Nano Version (Google Drive folder, linked as 'ROSpider Resources')](https://drive.google.com/drive/folders/16146f_RCAapVrkL4OKF5-CwgUN1dSrgG?usp=sharing), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** The public folder that the manual's appendix links to: the manual as PDFs, the simulation package, voice module and microphone files, the phone and PC programs, the control board's firmware file and its schematic. The files used here have entries of their own. The system image is not in it; the maker sends that on request. No CAD file of the robot is in it.
- **Terms found:** none found on the folder
- **How this spec uses it:** restated
- **Cited by:** [The maker's material](maker-material.md); [The control board's firmware](../software/control-board-firmware.md); [Storage and boot](../software/storage-and-boot.md)

### maker-forum

- **What:** [Hiwonder forum](https://forum.hiwonder.com), published by Hiwonder
- **Edition read:** topics as read on the date given, read on 2026-12-28
- **Covers:** Replies by the maker's staff, cited by topic number.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [The maker's material](maker-material.md); [Open questions to look up or ask](open-questions-other.md)

### maker-forum-topic-244

- **What:** [ROSpider + Jetson Orin Nano - cable & connector guide (things the written manual leaves out)](https://forum.hiwonder.com/t/rospider-jetson-orin-nano-cable-connector-guide-things-the-written-manual-leaves-out/244), published by Hiwonder forum, an owner's post
- **Edition read:** 2026-08-13, read on 2026-12-29
- **Covers:** An owner's guide to what each USB-C port of the control board does, the power path and the lidar socket. Written for the Orin Nano version; one owner's account, no reply by the maker.
- **Terms found:** none found
- **Cited by:** [Expansion board](../hardware/expansion-board.md); [Wiring](../hardware/wiring.md); [Lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md)

### maker-forum-topic-348

- **What:** [ROSpider (Jetson Orin NX): recommended bench power supply for development](https://forum.hiwonder.com/t/rospider-jetson-orin-nx-recommended-bench-power-supply-for-development/348), published by Hiwonder forum, staff answer
- **Edition read:** 2026-11-16, read on 2026-12-29
- **Covers:** The maker's staff state the ratings of the battery pack. Their two discharge figures do not agree with each other. The advice on a bench supply is for the Orin NX only.
- **Terms found:** none found
- **Describes:** Battery pack ([Power](../hardware/power.md#battery-charger-and-voltage-limits))

<details>
<summary>Cited by 9 pages</summary>

- [Components](../hardware/components.md)
- [Supply of the computer](../hardware/computer-supply.md)
- [Control board](../hardware/control-board.md)
- [Power](../hardware/power.md)
- [Specifications](../hardware/specifications.md)
- [System overview](system-overview.md)
- [Bill of materials](../rebuild/bill-of-materials.md)
- [Wiring harness: current limits](../rebuild/wiring-harness-current-limits.md)
- [Wiring harness](../rebuild/wiring-harness.md)

</details>

### maker-forum-topic-542

- **What:** [ROSpider ROS2 (Ultimate kit) - request for source code / x86_64 builds of precompiled modules](https://forum.hiwonder.com/t/rospider-ros2-ultimate-kit-request-for-source-code-x86-64-builds-of-precompiled-modules/542), published by Hiwonder forum, staff answer
- **Edition read:** staff answer of 2026-12-02, read on 2026-12-29
- **Covers:** The compiled leg and arm motion libraries and their functions. The maker's staff decline to release source or builds for other processors.
- **Terms found:** none found
- **Describes:** kinematics.so ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); forward_kinematics.so ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); inverse_kinematics.so ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); nanotrack_backbone_exam.engine, nanotrack_backbone_temp.engine and nanotrack_head.engine ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source))

<details>
<summary>Cited by 7 pages</summary>

- [Python libraries](../api/python-libraries.md)
- [The maker's material](maker-material.md)
- [Open questions to look up or ask](open-questions-other.md)
- [Bill of materials](../rebuild/bill-of-materials.md)
- [What a rebuild takes](../rebuild/rebuild-overview.md)
- [Software without source](../rebuild/software-without-source.md)
- [The maker's ROS 2 workspace](../software/ros2-workspace.md)

</details>

### maker-hardware-materials-folder

- **What:** [4. Hardware Materials (Google Drive folder)](https://drive.google.com/drive/folders/1SHBySUxUyhu8klCVsFCp_3jWskAuYuTP?usp=sharing), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** The part of the download folder that manual section 1.8 points to. It holds the control board's schematic and files on the microphone array.
- **Terms found:** none found

### maker-hts-20h-3d-model

- **What:** [HTS-20H.stp, 3-D model of the HTS-20H](https://drive.google.com/drive/folders/1Jg3rr1bHqlsrXCy77NkF_iNH-kvabgvT#HTS-20H.stp), published by Hiwonder
- **Edition read:** 8491531 bytes, sha256 e75fcaaf7c6a484d70732f41d8d034890612e17bf0c2a8f0d64cf6303c641324, read on 2026-12-29
- **Covers:** Shape and measures of the HTS-20H's body with its mounting ears and three sockets.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** HTS-20H ([Servos](../hardware/servos.md#models))
- **Cited by:** [Mechanical](../hardware/mechanical.md); [Servos](../hardware/servos.md); [Bill of materials](../rebuild/bill-of-materials.md); [Servo set-up](../rebuild/servo-setup.md)

### maker-hts-20h-product-page

- **What:** [Hiwonder HTS-20H Serial Bus High Voltage Servo](https://www.hiwonder.com/products/hts-20h), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** A second specification table. The weight differs from the user manual, which is the better source.
- **Terms found:** none found
- **Describes:** HTS-20H ([Servos](../hardware/servos.md#models))
- **Cited by:** [Servos](../hardware/servos.md); [Bill of materials](../rebuild/bill-of-materials.md); [Servo set-up](../rebuild/servo-setup.md)

### maker-hts-20h-user-manual

- **What:** [HTS-20H Bus Servo User Manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view), published by Hiwonder
- **Edition read:** V1.0, 30 pages, read on 2026-12-29
- **Covers:** Specification table, pins, precautions and load advice for the HTS-20H servo.
- **Terms found:** none found
- **Describes:** Serial bus servos (24) ([Servos](../hardware/servos.md#more-about-each-model)); Servo position (one in each of the 24 servos) ([Sensors](../hardware/sensors.md#where-each-one-sits)); Servo temperature (one in each of the 24 servos) ([Sensors](../hardware/sensors.md#where-each-one-sits)); Servo voltage (one in each of the 24 servos) ([Sensors](../hardware/sensors.md#where-each-one-sits)); HTS-20H ([Servos](../hardware/servos.md#models))

<details>
<summary>Cited by 13 pages</summary>

- [Servo bus protocol](../api/servo-bus-protocol.md)
- [Components](../hardware/components.md)
- [Mechanical](../hardware/mechanical.md)
- [Sensors](../hardware/sensors.md)
- [Servos](../hardware/servos.md)
- [Wiring](../hardware/wiring.md)
- [Hazards](hazards.md)
- [Open questions to look up or ask](open-questions-other.md)
- [System overview](system-overview.md)
- [Servo set-up](../rebuild/servo-setup.md)
- [Wiring harness: current limits](../rebuild/wiring-harness-current-limits.md)
- [Wiring harness](../rebuild/wiring-harness.md)
- [Refitting and first power-on](../teardown/refitting-and-first-power-on.md)

</details>

### maker-hx-12h-3d-model

- **What:** [0_DS-LH8A_stp.stp, 3-D model of the HX-12H](https://drive.google.com/drive/folders/18tfe3FYh8atPqspz2GA8Oftxx52cNQA0#0_DS-LH8A_stp.stp), published by Hiwonder
- **Edition read:** 2022-01-10, 2402102 bytes, sha256 79003e23c18b3ef5e0044dd3cd77dd6d9de0c069d4bd8a638c04e327ba3b0f12, read on 2026-12-29
- **Covers:** Shape and measures of the HX-12H with its horns, motor and gears. The file bears another type name but lies in the HX-12H's folder.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** HX-12H ([Servos](../hardware/servos.md#models))

<details>
<summary>Cited by 6 pages</summary>

- [Mechanical](../hardware/mechanical.md)
- [Servos](../hardware/servos.md)
- [Bill of materials](../rebuild/bill-of-materials.md)
- [Frame: corrections, screws and pivots](../rebuild/frame-screws-and-fits.md)
- [Servo set-up](../rebuild/servo-setup.md)
- [Wiring harness](../rebuild/wiring-harness.md)

</details>

### maker-hx-12h-product-page

- **What:** [Hiwonder HX-12H Serial Bus High Voltage Servo](https://www.hiwonder.com/products/hx-12h), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** A second specification table. Its voltage and torque contradict the page's own title and the user manual, which is the better source.
- **Terms found:** none found
- **Describes:** HX-12H ([Servos](../hardware/servos.md#models))
- **Cited by:** [Servos](../hardware/servos.md); [Known problems](known-problems.md); [Bill of materials](../rebuild/bill-of-materials.md); [Servo set-up](../rebuild/servo-setup.md)

### maker-hx-12h-user-manual

- **What:** [HX-12H Bus Servo User Manual](https://drive.google.com/file/d/1r_L8-aj1H0S94IMv0RAg3v7i0OkexT0r/view), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** Specification table, pins and Arduino examples for the HX-12H servo.
- **Terms found:** none found
- **Describes:** Serial bus servos (24) ([Servos](../hardware/servos.md#more-about-each-model)); Servo position (one in each of the 24 servos) ([Sensors](../hardware/sensors.md#where-each-one-sits)); Servo temperature (one in each of the 24 servos) ([Sensors](../hardware/sensors.md#where-each-one-sits)); Servo voltage (one in each of the 24 servos) ([Sensors](../hardware/sensors.md#where-each-one-sits)); HX-12H ([Servos](../hardware/servos.md#models))

<details>
<summary>Cited by 9 pages</summary>

- [Components](../hardware/components.md)
- [Mechanical](../hardware/mechanical.md)
- [Sensors](../hardware/sensors.md)
- [Servos](../hardware/servos.md)
- [Known problems](known-problems.md)
- [System overview](system-overview.md)
- [Servo set-up](../rebuild/servo-setup.md)
- [Wiring harness](../rebuild/wiring-harness.md)
- [Refitting and first power-on](../teardown/refitting-and-first-power-on.md)

</details>

### maker-hx-35h-3d-model

- **What:** [HX-35H.stp, 3-D model of the HX-35H](https://drive.google.com/drive/folders/1_tpJxnGVpeM9kDzE4QAY48hutJIl4CJP#HX-35H.stp), published by Hiwonder
- **Edition read:** 7350909 bytes, sha256 75247d0c58bb891642abfab696f87857bc05465656da9aeb095a9b437e969894, read on 2026-12-29
- **Covers:** Shape and measures of the HX-35H with its metal horns. The same folder holds three brackets for it.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** HX-35H ([Servos](../hardware/servos.md#models))

<details>
<summary>Cited by 6 pages</summary>

- [Mechanical](../hardware/mechanical.md)
- [Servos](../hardware/servos.md)
- [Conventions](conventions.md)
- [Bill of materials](../rebuild/bill-of-materials.md)
- [Frame: corrections, screws and pivots](../rebuild/frame-screws-and-fits.md)
- [Servo set-up](../rebuild/servo-setup.md)

</details>

### maker-hx-35h-product-page

- **What:** [Hiwonder HX-35H Serial Bus High Voltage Servo](https://www.hiwonder.com/products/hx-35h), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** A second specification table. Voltage, no-load current and size differ from the user manual, which is the better source. Its pictures include a dimension drawing and one of the horns and screws.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** HX-35H ([Servos](../hardware/servos.md#models))

<details>
<summary>Cited by 6 pages</summary>

- [Mechanical](../hardware/mechanical.md)
- [Servos](../hardware/servos.md)
- [Bill of materials](../rebuild/bill-of-materials.md)
- [Frame and legs](../rebuild/frame-and-legs.md)
- [Frame: corrections, screws and pivots](../rebuild/frame-screws-and-fits.md)
- [Servo set-up](../rebuild/servo-setup.md)

</details>

### maker-hx-35h-user-manual

- **What:** [HX-35H Bus Servo User Manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view), published by Hiwonder
- **Edition read:** V1.0, 29 pages, read on 2026-12-29
- **Covers:** Specification table, pins, precautions and load advice for the HX-35H servo. Its pictures show the horn at counts 0, 500 and 1000 and the settings of an example servo; chapter 5 sets ID, limits and offset with the debugging board.
- **Terms found:** none found
- **Describes:** Serial bus servos (24) ([Servos](../hardware/servos.md#more-about-each-model)); Servo position (one in each of the 24 servos) ([Sensors](../hardware/sensors.md#where-each-one-sits)); Servo temperature (one in each of the 24 servos) ([Sensors](../hardware/sensors.md#where-each-one-sits)); Servo voltage (one in each of the 24 servos) ([Sensors](../hardware/sensors.md#where-each-one-sits)); HX-35H ([Servos](../hardware/servos.md#models))

<details>
<summary>Cited by 16 pages</summary>

- [Servo bus protocol](../api/servo-bus-protocol.md)
- [Servo control](../api/servo-control.md)
- [Components](../hardware/components.md)
- [Expansion board](../hardware/expansion-board.md)
- [Mechanical](../hardware/mechanical.md)
- [Sensors](../hardware/sensors.md)
- [Servos](../hardware/servos.md)
- [Wiring](../hardware/wiring.md)
- [Hazards](hazards.md)
- [Open questions to look up or ask](open-questions-other.md)
- [System overview](system-overview.md)
- [Servo behavior and bus adapter](../rebuild/servo-behavior-and-adapter.md)
- [Servo set-up](../rebuild/servo-setup.md)
- [Wiring harness: current limits](../rebuild/wiring-harness-current-limits.md)
- [Wiring harness](../rebuild/wiring-harness.md)
- [Refitting and first power-on](../teardown/refitting-and-first-power-on.md)

</details>

### maker-iphone-app

- **What:** [WonderNex (App Store entry)](https://apps.apple.com/us/app/wondernex/id6474991135), published by Shenzhen Hiwonder Technology Co.,Ltd
- **Edition read:** 1.1.2, 2026-04-17, read on 2026-12-29
- **Covers:** That the phone program exists for the iPhone, and its version. Only the store's entry was read, not the program.
- **Terms found:** not read (Apple's App Store terms)
- **Describes:** WonderNex, phone program for the iPhone ([Software stack](../software/software-stack.md#every-software-part))
- **Cited by:** [Maker applications](../api/maker-applications.md); [The maker's material](maker-material.md); [Software stack](../software/software-stack.md)

### maker-jetacker-getting-ready

- **What:** [1. Getting Ready (JetAcker manual, Jetson Nano version)](https://github.com/Hiwonder-docs/JetAcker-vite/blob/main/content/jetacker-jetson-nano/docs/1.getting_ready.md), published by Hiwonder
- **Edition read:** commit b162883, 2026-12-02, read on 2026-12-29
- **Covers:** List and numbered drawing of the expansion board's sockets. Written for the JetAcker, a wheeled Hiwonder robot.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Expansion board on the computer's 40-pin header ([Expansion board](../hardware/expansion-board.md#at-a-glance))
- **Cited by:** [Components](../hardware/components.md); [Expansion board](../hardware/expansion-board.md)

### maker-jetacker-source

- **What:** [Hiwonder/JetAcker, branch Jetson_Orin_Nano](https://github.com/Hiwonder/JetAcker/tree/Jetson_Orin_Nano), published by Hiwonder
- **Edition read:** branch Jetson_Orin_Nano, commit f76c632, 2026-12-14, read on 2026-12-29
- **Covers:** Names the firmware project RosRobotControllerMini, which the maker has not published, and holds the same copy of the board driver as the robot's computer outside the container.
- **Terms found:** MIT
- **How this spec uses it:** restated

### maker-jethexa-manual-source

- **What:** [Hiwonder-docs/JetHexa-vite, JetHexa User Manual](https://github.com/Hiwonder-docs/JetHexa-vite), published by Hiwonder
- **Edition read:** commit 8e65edc, 2026-12-02, read on 2026-12-29
- **Covers:** The manual of the maker's older six-legged robot, which shows the same expansion board. Its chapter 6 describes an older one, with sockets named 5264-4AW.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Expansion board](../hardware/expansion-board.md)

### maker-jethexa-source

- **What:** [Hiwonder/JetHexa](https://github.com/Hiwonder/JetHexa), published by Hiwonder
- **Edition read:** branch jetson_nano, commit a5f6dea, 2026-12-14, read on 2026-12-29
- **Covers:** ROS 1 code of the maker's older six-legged robot, from which the ROSpider's leg code comes: gait code, servo numbering, robot model and stored motions. Its display and servo bus are wired to the computer, not to a control board.
- **Terms found:** MIT
- **How this spec uses it:** restated
- **Cited by:** [The maker's material](maker-material.md); [Stored motion files: public copies and stairs](../rebuild/stored-motion-files-public-and-described.md); [Stored motion files](../rebuild/stored-motion-files.md)

### maker-jetrover-code-ros1

- **What:** [Hiwonder/JetRover, branch Jetson_nano_ros1](https://github.com/Hiwonder/JetRover/tree/Jetson_nano_ros1), published by Hiwonder
- **Edition read:** branch Jetson_nano_ros1, commit 77b9b05, 2026-12-14, read on 2026-12-29
- **Covers:** Holds a .display.sh with the name and size of the script on this robot.
- **Terms found:** license file at the root
- **How this spec uses it:** restated
- **Cited by:** [Start-up chain](../rebuild/start-up-chain.md); [Scripts on the computer and in the container](../software/scripts.md)

### maker-jetrover-code-ros2

- **What:** [Hiwonder/JetRover, branch Jetson_nano_ros2](https://github.com/Hiwonder/JetRover/tree/Jetson_nano_ros2), published by Hiwonder
- **Edition read:** branch Jetson_nano_ros2, commit d9f6516, 2026-12-14, read on 2026-12-29
- **Covers:** Holds an .update.sh with the name and size of the script in this robot's workspace.
- **Terms found:** license file at the root
- **How this spec uses it:** restated
- **Cited by:** [Helper scripts: files the robot works without](../rebuild/helper-scripts-spare-files.md); [Scripts on the computer and in the container](../software/scripts.md)

### maker-jetrover-voice-course

- **What:** [9. Voice Control Course (JetRover documentation)](https://wiki.hiwonder.com/projects/JetRover/en/jetson-orin-nano/docs/9.Voice_Control_Course.html), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** Ports and use of the six-microphone ring and its R818 board. Written for the JetRover, a sister robot; that the ROSpider's array is the same is not confirmed.
- **Terms found:** none found
- **Describes:** Six-microphone array ([Sound](../hardware/sound.md#mounting-and-cable))
- **Cited by:** [Sensors](../hardware/sensors.md); [Sound](../hardware/sound.md)

### maker-jetson-nano-basic-lesson

- **What:** [1. Jetson Nano Basic Lesson (Jetson Nano Development Board manual)](https://github.com/Hiwonder-docs/Jetson-Nano-Development-Board/blob/main/source/docs/1_Jetson_Nano_Basic_Lesson.md), published by Hiwonder
- **Edition read:** commit 9f3490e, 2025-09-30, read on 2026-12-29
- **Covers:** Photograph of NVIDIA's second carrier board (B01) with its sockets and headers. For comparison: the examined robot's carrier board is another one.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Computer](../hardware/computer.md); [Expansion board](../hardware/expansion-board.md); [Small devices](../rebuild/small-devices-integration.md)

### maker-jetson-orin-nano-hardware-course

- **What:** [5. Hardware Control Course (Jetson Orin Nano manual)](https://github.com/Hiwonder-docs/Jetson-Orin-Nano/blob/Offical-Version/source/docs/5_Hardware_Control_Course.md), published by Hiwonder
- **Edition read:** commit 6854b1d, 2025-11-12, read on 2026-12-29
- **Covers:** Photographs of the expansion board JetsonAdapter V1.0 on which its printed pin names can be read, and sample programs for its buttons and light. Written for another Hiwonder product with the same board.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Expansion board on the computer's 40-pin header ([Expansion board](../hardware/expansion-board.md#at-a-glance))
- **Cited by:** [Components](../hardware/components.md); [Expansion board](../hardware/expansion-board.md); [Mechanical](../hardware/mechanical.md); [The maker's material](maker-material.md); [Small devices](../rebuild/small-devices-integration.md)

### maker-manual

- **What:** [ROSpider documentation, Jetson Nano version](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/), published by Hiwonder
- **Edition read:** as published in December 2026, read on 2026-12-28
- **Covers:** The maker's manual in eleven chapters and an appendix. Facts are restated in this spec's own words and cited by section.
- **Terms found:** none found
- **How this spec uses it:** restated

<details>
<summary>Cited by 10 pages</summary>

- [Manipulator](../api/manipulator.md)
- [Components](../hardware/components.md)
- [Depth camera](../hardware/depth-camera.md)
- [Expansion board](../hardware/expansion-board.md)
- [Lidar](../hardware/lidar.md)
- [Servos](../hardware/servos.md)
- [Specifications](../hardware/specifications.md)
- [The maker's material](maker-material.md)
- [System overview](system-overview.md)
- [Bill of materials](../rebuild/bill-of-materials.md)

</details>

### maker-manual-chapter-1

- **What:** [1. ROSpider User Manual](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html), published by Hiwonder
- **Edition read:** undated, last changed 2026-12-02, read on 2026-12-29
- **Covers:** The robot itself: assembly and wiring, first use and charging, development set-up, quick mapping, software layout, the hardware (section 1.8) and writing the system image. The PDF in the maker's download folder (109 pages, created 2026-08-26) has the same text; a page number in a citation means that PDF, a section number holds for both.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Control board ([Control board](../hardware/control-board.md#identity-and-photographs)); Expansion board on the computer's 40-pin header ([Expansion board](../hardware/expansion-board.md#at-a-glance)); Battery pack ([Power](../hardware/power.md#battery-charger-and-voltage-limits)); Battery charger ([Power](../hardware/power.md#battery-charger-and-voltage-limits)); Display of the robot (OLED) ([Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md)); Wireless gamepad with its receiver ([Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md)); The maker's settings program ([Software stack](../software/software-stack.md#who-made-which-part)); WonderNex, phone program for Android ([Software stack](../software/software-stack.md#every-software-part)); Wireless gamepad with its receiver ([Sensors](../hardware/sensors.md#where-each-one-sits)); nomachine ([Operating system](../software/operating-system.md#reference))

<details>
<summary>Cited by 64 pages</summary>

- [Control board reports](../api/control-board-reports.md)
- [Control layers](../api/control-layers.md)
- [Maker applications](../api/maker-applications.md)
- [ROS 2 launch files](../api/ros2-launch-files.md)
- [ROS 2 nodes](../api/ros2-nodes.md)
- [ROS 2 topics](../api/ros2-topics.md)
- [Sensor interfaces](../api/sensor-interfaces.md)
- [Display, buzzer, lights, buttons and gamepad from a program](../api/using-display-and-controls.md)
- [Walking](../api/walking.md)
- [Components](../hardware/components.md)
- [Supply of the computer](../hardware/computer-supply.md)
- [Computer](../hardware/computer.md)
- [Control board](../hardware/control-board.md)
- [Depth camera](../hardware/depth-camera.md)
- [Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md)
- [Expansion board](../hardware/expansion-board.md)
- [IMU](../hardware/imu.md)
- [Lidar](../hardware/lidar.md)
- [Mechanical](../hardware/mechanical.md)
- [Power](../hardware/power.md)
- [Sensors](../hardware/sensors.md)
- [Servos](../hardware/servos.md)
- [Sound](../hardware/sound.md)
- [Specifications](../hardware/specifications.md)
- [Wiring](../hardware/wiring.md)
- [As examined](as-examined.md)
- [Hazards](hazards.md)
- [Known problems](known-problems.md)
- [Open questions for the teardown](open-questions-teardown.md)
- [Quick start](quick-start.md)
- [System overview](system-overview.md)
- [Check a rebuilt robot against the original](../rebuild/acceptance-tests.md)
- [App programs: ball kicking and hand signs](../rebuild/app-programs-kick-gestures-actions.md)
- [Bill of materials](../rebuild/bill-of-materials.md)
- [From parts to a walking robot](../rebuild/commissioning.md)
- [Control board circuit](../rebuild/control-board-circuit.md)
- [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)
- [Example programs: object detection](../rebuild/example-programs-object-detection.md)
- [Frame and legs](../rebuild/frame-and-legs.md)
- [Frame: arm and gripper parts](../rebuild/frame-arm-parts.md)
- [Frame: body parts](../rebuild/frame-body-parts.md)
- [Frame: leg parts](../rebuild/frame-leg-parts.md)
- [Frame: corrections, screws and pivots](../rebuild/frame-screws-and-fits.md)
- [Lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md)
- [Servo set-up](../rebuild/servo-setup.md)
- [Settings and calibration](../rebuild/settings-and-calibration.md)
- [Small devices](../rebuild/small-devices-integration.md)
- [Voice devices](../rebuild/voice-devices.md)
- [Wiring harness: proofs and tests](../rebuild/wiring-harness-tests.md)
- [Wiring harness](../rebuild/wiring-harness.md)
- [Accounts and security](../software/accounts-and-security.md)
- [Configuration](../software/configuration.md)
- [The control board's firmware](../software/control-board-firmware.md)
- [Network](../software/network.md)
- [Operating system](../software/operating-system.md)
- [Operations](../software/operations.md)
- [Scripts on the computer and in the container](../software/scripts.md)
- [Software stack](../software/software-stack.md)
- [Start-up](../software/startup.md)
- [Storage and boot](../software/storage-and-boot.md)
- [Systemd services](../software/systemd-services.md)
- [Refitting and first power-on](../teardown/refitting-and-first-power-on.md)
- [Teardown plan](../teardown/teardown-plan.md)
- [Teardown record](../teardown/teardown-record.md)

</details>

### maker-manual-chapter-10

- **What:** [10. Movelt & Gazebo Simulation](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/10_Movelt_&_Gazebo_Simulation.html), published by Hiwonder
- **Edition read:** undated, last changed 2026-12-02, read on 2026-12-29
- **Covers:** The virtual machine, the robot model, MoveIt 2 and Gazebo. The page's own title spells MoveIt with an l. The PDF in the maker's download folder (73 pages, created 2026-04-01) has the same text; a page number in a citation means that PDF, a section number holds for both.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Maker applications](../api/maker-applications.md); [Manipulator](../api/manipulator.md); [Mechanical](../hardware/mechanical.md); [Configuration](../software/configuration.md)

### maker-manual-chapter-11

- **What:** [11. Large AI Model Courses](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/11_Large_AI_Model_Course.html), published by Hiwonder
- **Edition read:** undated, last changed 2026-12-02, read on 2026-12-29
- **Covers:** The programs that use large language and vision models. The PDF in the maker's download folder (118 pages, created 2026-04-01) has the same text; a page number in a citation means that PDF, a section number holds for both.
- **Terms found:** none found
- **How this spec uses it:** restated

<details>
<summary>Cited by 7 pages</summary>

- [Maker applications](../api/maker-applications.md)
- [Sound](../hardware/sound.md)
- [Known problems](known-problems.md)
- [Camera calibrations](../rebuild/camera-calibrations.md)
- [Accounts and security](../software/accounts-and-security.md)
- [Configuration](../software/configuration.md)
- [Software stack](../software/software-stack.md)

</details>

### maker-manual-chapter-2

- **What:** [2. Motion Control Course](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html), published by Hiwonder
- **Edition read:** undated, last changed 2026-12-02, read on 2026-12-29
- **Covers:** Gaits, movement and speed, the OLED display, the PC software and action editing, IMU calibration, leg coordinates, inverse kinematics, posture and self-balancing. The PDF in the maker's download folder (97 pages, created 2026-04-01) has the same text; a page number in a citation means that PDF, a section number holds for both.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Display of the robot (OLED) ([Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md)); The maker's window programs for servos, motions and colors ([Software stack](../software/software-stack.md#who-made-which-part)); WonderNex, phone program for Android ([Software stack](../software/software-stack.md#every-software-part)); RoSpider Terminal, PC program ([Software stack](../software/software-stack.md#who-made-which-part)); IMU (inertial sensor) ([IMU](../hardware/imu.md#at-a-glance))

<details>
<summary>Cited by 25 pages</summary>

- [Maker applications](../api/maker-applications.md)
- [Manipulator](../api/manipulator.md)
- [Python libraries](../api/python-libraries.md)
- [ROS 2 message types](../api/ros2-message-types.md)
- [Sensor interfaces](../api/sensor-interfaces.md)
- [Servo control](../api/servo-control.md)
- [Stored motions and stances](../api/stored-motions.md)
- [Display, buzzer, lights, buttons and gamepad from a program](../api/using-display-and-controls.md)
- [Walking](../api/walking.md)
- [Components](../hardware/components.md)
- [Control board](../hardware/control-board.md)
- [Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md)
- [IMU](../hardware/imu.md)
- [Mechanical](../hardware/mechanical.md)
- [Sensors](../hardware/sensors.md)
- [Servos](../hardware/servos.md)
- [Specifications](../hardware/specifications.md)
- [Known problems](known-problems.md)
- [First movements: directions, travel and a program](../rebuild/commissioning-joints.md)
- [Desktop tools](../rebuild/desktop-tools.md)
- [Servo set-up](../rebuild/servo-setup.md)
- [Settings and calibration](../rebuild/settings-and-calibration.md)
- [Small devices](../rebuild/small-devices-integration.md)
- [Stored motion files](../rebuild/stored-motion-files.md)
- [Software stack](../software/software-stack.md)

</details>

### maker-manual-chapter-3

- **What:** [3. LiDAR Course](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/3_LiDAR_Course.html), published by Hiwonder
- **Edition read:** undated, last changed 2026-12-02, read on 2026-12-29
- **Covers:** How the lidar measures, and the obstacle avoidance, following and guarding programs. The text does not name the lidar's model. The PDF in the maker's download folder (10 pages, created 2026-04-01) has the same text; a page number in a citation means that PDF, a section number holds for both.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Lidar ([Lidar](../hardware/lidar.md#socket-position-and-identity))
- **Cited by:** [Maker applications](../api/maker-applications.md); [Lidar](../hardware/lidar.md); [Mechanical](../hardware/mechanical.md); [Sensors](../hardware/sensors.md)

### maker-manual-chapter-4

- **What:** [4. Camera Basic Course](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/4_Camera_Basic_Lesson.html), published by Hiwonder
- **Edition read:** undated, last changed 2026-12-02, read on 2026-12-29
- **Covers:** The depth camera and the USB camera. The page holds little more than links to the camera's own documentation and to the USB camera's folder; there is no PDF of it.
- **Terms found:** none found
- **Describes:** Color camera without depth (USB) ([Components](../hardware/components.md#parts-whose-origin-is-not-known)); Color camera without depth (USB) ([Sensors](../hardware/sensors.md#where-each-one-sits))
- **Cited by:** [Components](../hardware/components.md); [Sensors](../hardware/sensors.md)

### maker-manual-chapter-5

- **What:** [5. Mapping and Navigation Course](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/5_Mapping_and_Navigation_Course.html), published by Hiwonder
- **Edition read:** undated, last changed 2026-12-02, read on 2026-12-29
- **Covers:** Mapping and navigation. The PDF in the maker's download folder (44 pages, created 2026-04-01) has the same text; a page number in a citation means that PDF, a section number holds for both.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Maker applications](../api/maker-applications.md); [ROS 2 basics on this robot](../api/ros2-basics.md); [ROS 2 launch files](../api/ros2-launch-files.md); [Configuration](../software/configuration.md); [Software stack](../software/software-stack.md)

### maker-manual-chapter-6

- **What:** [6. ROS+OpenCV Course](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/6_ROS+OpenCV_Course.html), published by Hiwonder
- **Edition read:** undated, last changed 2026-12-02, read on 2026-12-29
- **Covers:** The camera examples: color thresholds, recognition and tracking, AprilTag markers, augmented reality and line following. The PDF in the maker's download folder (54 pages, created 2026-04-01) has the same text; a page number in a citation means that PDF, a section number holds for both.
- **Terms found:** none found
- **How this spec uses it:** restated

<details>
<summary>Cited by 6 pages</summary>

- [Maker applications](../api/maker-applications.md)
- [ROS 2 services and actions](../api/ros2-services.md)
- [Desktop tools: color tool and picture collector](../rebuild/desktop-tools-camera-programs.md)
- [Example programs: camera pictures](../rebuild/example-programs-camera-pictures.md)
- [Configuration](../software/configuration.md)
- [Systemd services](../software/systemd-services.md)

</details>

### maker-manual-chapter-7

- **What:** [7. ROS + Machine Learning Course](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/7_ROS+Machine_Learning_Course.html), published by Hiwonder
- **Edition read:** undated, last changed 2026-12-02, read on 2026-12-29
- **Covers:** The machine-learning and MediaPipe examples. The PDF in the maker's download folder (60 pages, created 2026-04-01) has the same text; a page number in a citation means that PDF, a section number holds for both.
- **Terms found:** none found
- **How this spec uses it:** restated

<details>
<summary>Cited by 7 pages</summary>

- [Maker applications](../api/maker-applications.md)
- [Stored motions and stances](../api/stored-motions.md)
- [Desktop tools: color tool and picture collector](../rebuild/desktop-tools-camera-programs.md)
- [Example programs: object detection](../rebuild/example-programs-object-detection.md)
- [File formats](../rebuild/file-formats.md)
- [Software without source](../rebuild/software-without-source.md)
- [Stored motion files](../rebuild/stored-motion-files.md)

</details>

### maker-manual-chapter-8

- **What:** [8 Robotic Arm Vision Applications](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/8_Robotic_Arm_Vision_Applications.html), published by Hiwonder
- **Edition read:** undated, last changed 2026-12-02, read on 2026-12-29
- **Covers:** The arm programs that use the camera. Section 8.1 is about correcting servo offsets. The PDF in the maker's download folder (53 pages, created 2026-04-01) has the same text; a page number in a citation means that PDF, a section number holds for both.
- **Terms found:** none found
- **How this spec uses it:** restated

<details>
<summary>Cited by 16 pages</summary>

- [Maker applications](../api/maker-applications.md)
- [Manipulator](../api/manipulator.md)
- [ROS 2 services and actions](../api/ros2-services.md)
- [Stored motions and stances](../api/stored-motions.md)
- [Mechanical](../hardware/mechanical.md)
- [Check a rebuilt robot against the original](../rebuild/acceptance-tests.md)
- [App programs: ball kicking and hand signs](../rebuild/app-programs-kick-gestures-actions.md)
- [Bill of materials](../rebuild/bill-of-materials.md)
- [Camera calibrations](../rebuild/camera-calibrations.md)
- [From parts to a walking robot](../rebuild/commissioning.md)
- [Example programs that carry objects: picking a block](../rebuild/example-programs-transport-picking.md)
- [Example programs that carry objects](../rebuild/example-programs-transport.md)
- [Servo set-up](../rebuild/servo-setup.md)
- [Settings and calibration](../rebuild/settings-and-calibration.md)
- [Stored motion files](../rebuild/stored-motion-files.md)
- [Configuration](../software/configuration.md)

</details>

### maker-manual-chapter-9

- **What:** [9. Voice Control Course](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html), published by Hiwonder
- **Edition read:** undated, last changed 2026-12-02, read on 2026-12-29
- **Covers:** Setting up the voice devices, wake words, the six-microphone array and moving by voice. The PDF in the maker's download folder (16 pages, created 2026-05-13) has the same text but for one passage at the end of section 9.1; a page number in a citation means that PDF, a section number holds for both.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** WonderEcho Pro voice box ([Sound](../hardware/sound.md#documents-and-full-records)); Six-microphone array ([Sound](../hardware/sound.md#documents-and-full-records)); Microphone of the WonderEcho Pro voice box ([Sound](../hardware/sound.md#mounting-and-cable)); Six-microphone array ([Sound](../hardware/sound.md#mounting-and-cable)); common.jet ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source))

<details>
<summary>Cited by 11 pages</summary>

- [Maker applications](../api/maker-applications.md)
- [Sensor interfaces](../api/sensor-interfaces.md)
- [Components](../hardware/components.md)
- [Sensors](../hardware/sensors.md)
- [Sound](../hardware/sound.md)
- [Known problems](known-problems.md)
- [Software without source](../rebuild/software-without-source.md)
- [Voice programs](../rebuild/voice-programs.md)
- [Accounts and security](../software/accounts-and-security.md)
- [Configuration](../software/configuration.md)
- [The maker's ROS 2 workspace](../software/ros2-workspace.md)

</details>

### maker-manual-source

- **What:** [Hiwonder-docs/ROSpider](https://github.com/Hiwonder-docs/ROSpider), published by Hiwonder
- **Edition read:** branch Jetson_Nano at b10339d, 2026-07-13, read on 2026-12-29
- **Covers:** The text of the manual's chapters as files with a history. Use it to cite one fixed edition of a page; the pages online may be newer.
- **Terms found:** none found (no license file detected by GitHub)
- **Cited by:** [The maker's material](maker-material.md)

### maker-mentorpi-source

- **What:** [Hiwonder/MentorPi-ROS, branch MentorPi-M1](https://github.com/Hiwonder/MentorPi-ROS/tree/MentorPi-M1), published by Hiwonder
- **Edition read:** branch MentorPi-M1, commit ce87d36, 2026-12-14, read on 2026-12-29
- **Covers:** An older public build of the compiled speech library that the ROSpider's language-model programs import (folder large_models/large_models/speech_pkg).
- **Terms found:** MIT
- **How this spec uses it:** restated
- **Describes:** speech.so ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); detect_jetson_orin.so and seven others ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source))

<details>
<summary>Cited by 6 pages</summary>

- [Python call reference](../api/python-call-reference.md)
- [Python libraries](../api/python-libraries.md)
- [Voice helpers](../rebuild/maker-libraries-voice-helpers.md)
- [Software without source](../rebuild/software-without-source.md)
- [Speech package](../rebuild/speech-package.md)
- [The maker's ROS 2 workspace](../software/ros2-workspace.md)

</details>

### maker-microros-source

- **What:** [Hiwonder/MicroROS, folder large_models/speech_pkg](https://github.com/Hiwonder/MicroROS/tree/main/large_models/speech_pkg), published by Hiwonder
- **Edition read:** branch main, commit dd70036, read on 2026-12-29
- **Covers:** A later version, 2.1.0, of the Python package speech, in large_models/speech_pkg: compiled builds, stored with Git LFS, and beside them a readable version of most calls in plain Python, in the folders speech/x86 and speech/fallback, which are alike. The names and texts of the compiled one show how the classes for OpenAI's speech service work.
- **Terms found:** MIT License for the repository as a whole
- **How this spec uses it:** restated
- **Describes:** speech.so ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); vad.jit ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source))
- **Cited by:** [Python call reference](../api/python-call-reference.md); [Python libraries](../api/python-libraries.md); [Software without source](../rebuild/software-without-source.md); [Speech package](../rebuild/speech-package.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### maker-oled-module-manual

- **What:** [1. OLED Display Module Manual](https://wiki.hiwonder.com/projects/OLED-Display-Module/en/latest/docs/1_OLED_Display_Module_Manual.html), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** Size, pins, driver chip and care of the 0.91 inch display module that the maker sells separately. Whether the robot's display is this module is not known.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Display of the robot (OLED) ([Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md))

<details>
<summary>Cited by 6 pages</summary>

- [Components](../hardware/components.md)
- [Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md)
- [Mechanical](../hardware/mechanical.md)
- [The maker's material](maker-material.md)
- [Small devices](../rebuild/small-devices-integration.md)
- [Teardown plan](../teardown/teardown-plan.md)

</details>

### maker-oled-module-product-page

- **What:** [OLED Display Module: Hiwonder Robot Module](https://www.hiwonder.com/products/oled-display), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** The 0.91 inch display module, sold alone with a four-wire cable, order number 21090039. A drawing gives the board, 50 x 20 mm, with three holes of 4.2 mm, 8.00 mm apart; pictures show the module lit in robots.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Display of the robot (OLED) ([Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md))
- **Cited by:** [Components](../hardware/components.md); [Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md); [Bill of materials](../rebuild/bill-of-materials.md); [Small devices](../rebuild/small-devices-integration.md)

### maker-oled-module-schematic

- **What:** [OLED sensor schematic.pdf](https://drive.google.com/drive/folders/1f4Pgdm6XijGD6d7hDXVE1p-5W8wsKSsq#OLED%20sensor%20schematic.pdf), published by Hiwonder
- **Edition read:** 2023-11-07, 1 sheet, sha256 614260d59d84eddc9a035fc0e9d56412b7efcdfdd53af4c65f3832b0da7a47e9, read on 2026-12-29
- **Covers:** Pins, supply and pull-up resistors of that separate module.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md); [Wiring](../hardware/wiring.md); [Small devices](../rebuild/small-devices-integration.md)

### maker-orin-download-folder

- **What:** [Jetson Orin Nano/NX Version (Google Drive folder)](https://drive.google.com/drive/folders/1QyAc-yD6L8jeZ0Vc2YKaD2uVBy3EqQrz), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** The same collection for the robot with an Orin computer. It holds the same control board firmware file and schematic, and the complete camera course.
- **Terms found:** none found on the folder
- **Cited by:** [The maker's material](maker-material.md)

### maker-orin-manual

- **What:** [ROSpider documentation, Jetson Orin Nano version](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-orin-nano-version/), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** The manual's edition for the robot with a Jetson Orin Nano. For comparison only: the examined robot has a Jetson Nano.
- **Terms found:** none found
- **Cited by:** [The maker's material](maker-material.md)

### maker-pc-program

- **What:** [RoSpider Terminal Setup 1.0.0.exe, the PC program](https://drive.google.com/drive/folders/1bSe7b36dKtH4FgoWORtREqIzb5oGVoOl#RoSpider%20Terminal%20Setup%201.0.0.exe), published by Hiwonder
- **Edition read:** 1.0.0, 59145879 bytes, sha256 96ecddec9c4822ae84744008e1472d45ef5269fd038010a1f44dd86bfdd9cf3c, read on 2026-12-29
- **Covers:** The Windows program that drives walking and body posture over the network: the topics and messages it sends. Its code was read, the program was not run.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** RoSpider Terminal, PC program ([Software stack](../software/software-stack.md#who-made-which-part))

<details>
<summary>Cited by 12 pages</summary>

- [Maker applications](../api/maker-applications.md)
- [Network services](../api/network-services.md)
- [Python libraries](../api/python-libraries.md)
- [ROS 2 message types](../api/ros2-message-types.md)
- [ROS 2 topics](../api/ros2-topics.md)
- [Walking](../api/walking.md)
- [Hazards](hazards.md)
- [The maker's material](maker-material.md)
- [Check a rebuilt robot against the original](../rebuild/acceptance-tests.md)
- [Phone app and PC program](../rebuild/phone-app-and-pc-program.md)
- [Walking program: commands](../rebuild/walking-program-commands.md)
- [Software stack](../software/software-stack.md)

</details>

### maker-product-page

- **What:** [ROSpider product page](https://www.hiwonder.com/products/rospider), published by Hiwonder
- **Edition read:** as published in December 2026, read on 2026-12-28
- **Covers:** Nominal specifications and the kits on sale.
- **Terms found:** none found
- **How this spec uses it:** restated

<details>
<summary>Cited by 16 pages</summary>

- [Servo bus protocol](../api/servo-bus-protocol.md)
- [Components](../hardware/components.md)
- [Expansion board](../hardware/expansion-board.md)
- [Lidar](../hardware/lidar.md)
- [Mechanical](../hardware/mechanical.md)
- [Power](../hardware/power.md)
- [Sensors](../hardware/sensors.md)
- [Servos](../hardware/servos.md)
- [Specifications](../hardware/specifications.md)
- [As examined](as-examined.md)
- [Known problems](known-problems.md)
- [System overview](system-overview.md)
- [Bill of materials](../rebuild/bill-of-materials.md)
- [Wiring harness: current limits](../rebuild/wiring-harness-current-limits.md)
- [Wiring harness](../rebuild/wiring-harness.md)
- [Operating system](../software/operating-system.md)

</details>

### maker-ps2-gamepad-product-page

- **What:** [Hiwonder PS2 Wireless Controller Remote Control with USB Receiver](https://www.hiwonder.com/products/ps2-wireless-handle-with-usb-receiver), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** The wireless gamepad with a USB receiver that the maker sells separately, order number 21090170. The page names no USB numbers, no battery size and no robot, and says that the pad works only with the maker's own servo controller.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Wireless gamepad with its receiver ([Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md))
- **Cited by:** [Components](../hardware/components.md); [Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md); [Bill of materials](../rebuild/bill-of-materials.md); [Small devices](../rebuild/small-devices-integration.md)

### maker-ring-microphone-lesson

- **What:** [Voice Control Basic Lesson (Ring Microphone Array)](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#Voice%20Control%20Basic%20Lesson%20%28Ring%20Microphone%20Array%29.pdf), published by Hiwonder
- **Edition read:** V1.0, created 2025-06-07, 61 pages, sha256 1877cc479b12b2e7629a04aea7f159fdd6d478b1812020743521921b88bc4dcd, read on 2026-12-29
- **Covers:** The six-microphone ring and its processing board of the Ultimate kit: connectors, supply, serial settings, wake word and offline recognition.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Six-microphone array ([Sound](../hardware/sound.md#documents-and-full-records)); Six-microphone array ([Sound](../hardware/sound.md#mounting-and-cable))

<details>
<summary>Cited by 12 pages</summary>

- [Buses and registers](../hardware/buses-and-registers.md)
- [Components](../hardware/components.md)
- [Mechanical](../hardware/mechanical.md)
- [Sensors](../hardware/sensors.md)
- [Sound](../hardware/sound.md)
- [Known problems](known-problems.md)
- [The maker's material](maker-material.md)
- [Voice helpers](../rebuild/maker-libraries-voice-helpers.md)
- [Voice devices](../rebuild/voice-devices.md)
- [Voice programs](../rebuild/voice-programs.md)
- [Wiring harness](../rebuild/wiring-harness.md)
- [Configuration](../software/configuration.md)

</details>

### maker-ring-microphone-package

- **What:** [xf_mic.zip, software for the six-microphone array](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#xf_mic.zip), published by Hiwonder
- **Edition read:** undated, 28658149 bytes, sha256 60538e10ef4d6b9ff7109b2cbc2ae53f5859159648730344272b7b3a6cabbc17, read on 2026-12-29
- **Covers:** The array's software for a Linux PC, with compiled libraries of iFLYTEK. It is not the package that runs on the robot.
- **Terms found:** none found
- **Describes:** Six-microphone array ([Sound](../hardware/sound.md#documents-and-full-records)); Six-microphone array ([Sound](../hardware/sound.md#mounting-and-cable)); libmsc.so ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); liboffline_record_lib.so ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); libaiui.so ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source))

<details>
<summary>Cited by 6 pages</summary>

- [Components](../hardware/components.md)
- [Sensors](../hardware/sensors.md)
- [Sound](../hardware/sound.md)
- [The maker's material](maker-material.md)
- [Software without source](../rebuild/software-without-source.md)
- [The maker's ROS 2 workspace](../software/ros2-workspace.md)

</details>

### maker-rosorin-manual

- **What:** [1. ROSOrin User Manual (Jetson Nano version)](https://github.com/Hiwonder-docs/ROSOrin-vite/blob/main/content/jetson-nano-version/docs/1_ROSOrin_User_Manual.md), published by Hiwonder
- **Edition read:** commit 23dbf8f, 2026-12-02, read on 2026-12-30
- **Covers:** A close photograph of the expansion board JetsonAdapter V1.0 on which the shape of a white socket can be seen. Written for the ROSOrin, a wheeled Hiwonder robot.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Expansion board](../hardware/expansion-board.md)

### maker-rosorin-pro-firmware

- **What:** [RosRobotControllerM4-20260414.hex (Hiwonder/ROSOrin-Pro, branch jetson-nano)](https://github.com/Hiwonder/ROSOrin-Pro/blob/jetson-nano/STM32/RosRobotControllerM4-20260414.hex), published by Hiwonder
- **Edition read:** commit d81f181; 184408 bytes, sha256 b5c26b3ac5e973b0dfaf3a40ba7582bb7ee18b0a6cf227910ce092109f9fc55f, read on 2026-12-29
- **Covers:** Firmware of the control board family for a wheeled robot. For comparison only: never load it on a ROSpider.
- **Terms found:** MIT (license file of the repository)
- **How this spec uses it:** restated

### maker-rosorin-pro-source

- **What:** [Hiwonder/ROSOrin-Pro, branch orin-nano](https://github.com/Hiwonder/ROSOrin-Pro/tree/orin-nano), published by Hiwonder
- **Edition read:** branch orin-nano, commit c155130, 2026-12-14, read on 2026-12-29
- **Covers:** The newest copy of the control board's Python driver, with commands for another board and other servos that the ROSpider's driver does not have.
- **Terms found:** MIT
- **How this spec uses it:** restated
- **Cited by:** [The maker's material](maker-material.md)

### maker-rosorin-source

- **What:** [Hiwonder/ROSOrin, branch ROS1](https://github.com/Hiwonder/ROSOrin/tree/ROS1), published by Hiwonder
- **Edition read:** branch ROS1, commit 5d350ec, 2026-12-14, read on 2026-12-29
- **Covers:** Holds the nearest public copy of ascamera_listener, a driver for another camera that lies unused in the robot's container.
- **Terms found:** MIT
- **How this spec uses it:** restated
- **Describes:** libAngstrongCameraSdk.so and others ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); ascamera_listener ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package))
- **Cited by:** [Software without source](../rebuild/software-without-source.md); [Third-party software](../rebuild/third-party-software.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### maker-rospug-source

- **What:** [Hiwonder/ROSpug](https://github.com/Hiwonder/ROSpug), published by Hiwonder
- **Edition read:** branch Jetson_nano_ros1, commit a56b9a8, 2026-12-14, read on 2026-12-29
- **Covers:** The board driver of the maker's four-legged robot, in which command function 11 means walking. An example of why another robot's driver must not be used on the ROSpider.
- **Terms found:** MIT
- **How this spec uses it:** restated
- **Cited by:** [Control board serial protocol](../api/control-board-serial-protocol.md); [The maker's material](maker-material.md)

### maker-rrc-3d-model

- **What:** [STM32.stp, 3-D model of the general-purpose control board](https://drive.google.com/drive/folders/1g5qMTyI8g89oh4g0G07QECDzxdjJ-Bx-#STM32.stp), published by Hiwonder
- **Edition read:** 2023-10-31, 38124811 bytes, sha256 f0fb03e40fc7753a547c8bc701607915e4e2e74bf74c7569feca3fd48f80d244, read on 2026-12-29
- **Covers:** Outline, hole places and part heights of the sister board (RRC). It is not the ROSpider's board, for which no 3-D model was found.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Mechanical](../hardware/mechanical.md); [The maker's material](maker-material.md)

### maker-rrc-development-course

- **What:** [2. STM32 Development Fundamentals (ROS-Robot-Control-Board Documentation)](https://wiki.hiwonder.com/projects/ROS-Robot-Control-Board/en/latest/docs/2_STM32_Development_Fundamentals.html), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** Tools, compiling, loading and debugging firmware on the sister board (RRC). Not checked on the ROSpider's board.
- **Terms found:** none found

### maker-rrc-hardware-course

- **What:** [1. Controller Hardware Course (ROS-Robot-Control-Board Documentation)](https://wiki.hiwonder.com/projects/ROS-Robot-Control-Board/en/latest/docs/1_Controller_Hardware_Course.html), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** The circuits of Hiwonder's general-purpose ROS Robot Control Board (RRC), a sister of the robot's control board. It has motor drivers, which the ROSpider's board lacks, and versions 1.0 and 1.1 have another IMU and crystal, so check everything against the ROSpider's schematic.
- **Terms found:** none found

### maker-rrc-host-protocol

- **What:** [Lesson 14 RRC Communication Protocol with the Host Computer Analysis](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t#Lesson%2014%20RRC%20Communication%20Protocol%20with%20the%20Host%20Computer%20Analysis.pdf), published by Hiwonder
- **Edition read:** created 2024-08-15, 34 pages, sha256 a3cbab54bcdd397a0227ca34621b0d9deef6a4e46fc864c9b72354e964699728, read on 2026-12-29
- **Covers:** Packets between a computer and the sister board (RRC): frame, checksum, functions 1 to 9 with sub-commands and sample frames. It does not describe functions 0 (battery) and 10 (display). The copy for board version 1.2 has the same text.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Serial protocol between computer and control board ([Software stack](../software/software-stack.md#who-made-which-part))

<details>
<summary>Cited by 17 pages</summary>

- [Control board reports](../api/control-board-reports.md)
- [Control board serial protocol](../api/control-board-serial-protocol.md)
- [Python libraries](../api/python-libraries.md)
- [ROS 2 message types](../api/ros2-message-types.md)
- [ROS 2 topics](../api/ros2-topics.md)
- [Servo bus protocol](../api/servo-bus-protocol.md)
- [Servo control](../api/servo-control.md)
- [Servos](../hardware/servos.md)
- [Hazards](hazards.md)
- [The maker's material](maker-material.md)
- [Open questions for the robot switched on](open-questions-robot-on.md)
- [Board driver library](../rebuild/board-driver-library.md)
- [Board driver program](../rebuild/board-driver-program.md)
- [Board driver: tests](../rebuild/board-driver-tests.md)
- [Interface definitions](../rebuild/interface-definitions.md)
- [Servo behavior and bus adapter](../rebuild/servo-behavior-and-adapter.md)
- [Software stack](../software/software-stack.md)

</details>

### maker-rrc-lite-hardware-introduction

- **What:** [RRCLite hardware introduction (title translated from Chinese)](https://github.com/ZamesNg/Mentor_Pi_ROS2/blob/main/docs/hardware/%E7%AC%AC1%E8%8A%82%20RRCLite%E7%A1%AC%E4%BB%B6%E4%BB%8B%E7%BB%8D_V1.1.pdf), published by Hiwonder; copy published by GitHub user ZamesNg
- **Edition read:** V1.1, created 2024-09-10, 2 pages, in Chinese, sha256 2d37ecf76acb11a01db30ced64c32b5d2a70494ca6dd5465439b759da0b8da41; repository commit 44ab1fe, read on 2026-12-29
- **Covers:** Sockets, buttons, lights and input voltage of the Lite board.
- **Terms found:** No terms of the maker found. A third party published it in its own repository; link only
- **How this spec uses it:** restated

### maker-rrc-lite-schematic

- **What:** [Ros Robot Controller Lite, schematic (RRCLite Schematic.pdf)](https://github.com/OPEN-SOURCE-UPIITA/C-ROS-Automodel_Car/blob/main/documentacion/RRCLite%20Schematic.pdf), published by Hiwonder; copy published by OPEN-SOURCE-UPIITA
- **Edition read:** V1.0 of 2024-06-06, 2 sheets, sha256 09be561154d7a9aee930a20cee57fcb6f0705c17c2aa0cdf8d713112dc80fdad; repository commit 9fca11e, read on 2026-12-29
- **Covers:** The circuits of the maker's Lite control board, which the ROSpider's board resembles most closely. Check every circuit against the ROSpider's own schematic.
- **Terms found:** No terms of the maker found. A third party published it in its own repository; link only
- **How this spec uses it:** restated
- **Cited by:** [The maker's material](maker-material.md)

### maker-rrc-lite-schematic-explanation

- **What:** [RRCLite Schematic Explanation](https://github.com/OPEN-SOURCE-UPIITA/C-ROS-Automodel_Car/blob/main/documentacion/RRCLite%20Schematic%20Explanation.pdf), published by Hiwonder; copy published by OPEN-SOURCE-UPIITA
- **Edition read:** 16 pages, sha256 107db92816d70ee512afe3f2d1d17b6da681ea4d1946312a2eabc88c49fb4d11; repository commit 9fca11e, read on 2026-12-29
- **Covers:** The Lite board's circuits in words: lights, crystal, boot pins, IMU, serial chip, supplies.
- **Terms found:** No terms of the maker found. A third party published it in its own repository; link only
- **How this spec uses it:** restated
- **Cited by:** [The maker's material](maker-material.md)

### maker-rrc-program-analysis

- **What:** [3. RosRobot Controller Program Analysis (ROS-Robot-Control-Board Documentation)](https://wiki.hiwonder.com/projects/ROS-Robot-Control-Board/en/latest/docs/3_RosRobot_Controller_Program_Analysis.html), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** The sister board's (RRC) firmware explained: section 3.14 is the serial protocol to the computer, 3.8.3 the servo bus, 3.5 the IMU. The ROSpider's driver uses the same frame layout; not every command was compared.
- **Terms found:** none found
- **Cited by:** [Control board serial protocol](../api/control-board-serial-protocol.md)

### maker-rrc-program-loading-lesson

- **What:** [Lesson 3 Project Compilation and Download](https://drive.google.com/drive/folders/1UEWBc_WsQfAEktpN9uxKva2REhd_cugR#Lesson%203%20Project%20Compilation%20and%20Download.pdf), published by Hiwonder
- **Edition read:** created 2024-08-15, 8 pages, read on 2026-12-29
- **Covers:** Building a program and writing it to the sister board (RRC) over USB from a Windows computer. Not tried on the ROSpider's board.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [The maker's material](maker-material.md); [The control board's firmware](../software/control-board-firmware.md)

### maker-rrc-qmi8658-lesson

- **What:** [Lesson 5 RRC QMI8658 Accelerometer and Gyroscope Source Code Analysis (board version 1.2 only)](https://drive.google.com/drive/folders/1KHyzFXYtwhziyLUGY2UJh47ooNYSlke-#Lesson%205%20RRC%20QMI8658%20Accelerometer%20and%20Gyroscope%20Source%20Code%20Analysis.pdf), published by Hiwonder
- **Edition read:** created 2025-07-12, 8 pages, sha256 a870782db1e5f747c487766a538458bf5d52a124db9f5d9fa48b122ecc1da053, read on 2026-12-29
- **Covers:** Wiring and driver of the QMI8658 IMU on the sister board (RRC) version 1.2, and what must change to move an older project to that board.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** QMI8658 ([Control board](../hardware/control-board.md#chips))
- **Cited by:** [Control board](../hardware/control-board.md)

### maker-rrc-qmi8658-source

- **What:** [rosrobotcontrollerm4_IMU.rar (lesson 5, board version 1.2)](https://drive.google.com/drive/folders/10YHbPCggtZNZQUWcW0gMFTe9HW6KREEw#rosrobotcontrollerm4_IMU.rar), published by Hiwonder
- **Edition read:** 94373991 bytes, sha256 1017ce2f24c367336b7f5e6aac861841f2b30eb7a3e4f99d4e960aa971d18652, read on 2026-12-29
- **Covers:** The source project of that lesson. Its IMU driver and settings differ from those in the ROSpider's firmware file.
- **Terms found:** none found; third-party libraries in it have their own terms
- **How this spec uses it:** restated
- **Cited by:** [IMU](../hardware/imu.md); [Control board firmware: sensor, display and controls](../rebuild/control-board-firmware-devices.md)

### maker-rrc-ros2-package

- **What:** [ros_robot_controller-ros2.zip](https://drive.google.com/drive/folders/1hi9rp6s8iOGknzTpQk7J9Co5rTV0DjQN#ros_robot_controller-ros2.zip), published by Hiwonder
- **Edition read:** 21081 bytes, sha256 2ed22354fd2e9e36bfad5c57f054daae4746e054ea8b2358f27f3e871c4b002b, read on 2026-12-29
- **Covers:** The computer's side for the sister board (RRC): the Python driver and its ROS 2 node. The ROSpider has its own edition of both in the maker's code.
- **Terms found:** none found
- **How this spec uses it:** restated

### maker-rrc-schematic

- **What:** [Ros Robot ControllerV1.1.pdf, schematic of the general-purpose control board](https://drive.google.com/drive/folders/1TqwfYaTUUbAR0qwMXtI8T3rz0LooR8t5#Ros%20Robot%20ControllerV1.1.pdf), published by Hiwonder
- **Edition read:** V1.1, created 2023-10-16, 3 sheets, sha256 71c3148f7b61a05f400221c78e2a106d406f1aac8eb9e59508dd23e72c8764f2, read on 2026-12-29
- **Covers:** The circuits of the sister board (RRC) version 1.1. The folder for version 1.2 holds the same file; no drawing of version 1.2 was found. It is not the ROSpider's board: see maker-schematic for that.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Control board](../hardware/control-board.md); [The maker's material](maker-material.md)

### maker-rrc-tutorial-folder

- **What:** [ROS Robot Control Board STM32 (Google Drive folder)](https://drive.google.com/drive/folders/1XBL2pdDXOVoiNNGgitFoBGrAt86nP8Ex), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** Everything the maker publishes for the general-purpose control board (RRC), in one half for board versions 1.0 and 1.1 and one for version 1.2: courses, schematic, source projects, firmware files, ROS packages. The ROSpider's download folder links to it for the control board, which is a different board.
- **Terms found:** none found on the folder
- **Cited by:** [Control board](../hardware/control-board.md); [The maker's material](maker-material.md); [The control board's firmware](../software/control-board-firmware.md)

### maker-rrc-v1-1-hardware-introduction

- **What:** [1. ROS Robot Controller Hardware Introduction (board versions 1.0 and 1.1)](https://drive.google.com/drive/folders/1TqwfYaTUUbAR0qwMXtI8T3rz0LooR8t5#1.%20ROS%20Robot%20Controller%20Hardware%20Introduction.pdf), published by Hiwonder
- **Edition read:** created 2024-05-22, 4 pages, sha256 2355c1ebaabb932decc8b3c1f70b00afab8772db447ccb697acd531200f7ca96, read on 2026-12-29
- **Covers:** Parts, sockets and limits of the sister board (RRC), versions 1.0 and 1.1.
- **Terms found:** none found
- **How this spec uses it:** restated

### maker-rrc-v1-1-lesson-sources

- **What:** [3. RosRobot Controller Program Analysis (board versions 1.0 and 1.1): lessons and source projects](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t), published by Hiwonder
- **Edition read:** undated; lessons of 2024, read on 2026-12-29
- **Covers:** One folder for each lesson, with its text and its firmware project in C: lights, buzzer, buttons, supply voltage, IMU, servos, gamepad, display screen. Cite the lesson and the source file.
- **Terms found:** none found
- **How this spec uses it:** restated

<details>
<summary>Cited by 10 pages</summary>

- [Control board serial protocol](../api/control-board-serial-protocol.md)
- [Control board microcontroller](../hardware/control-board-microcontroller.md)
- [Control board](../hardware/control-board.md)
- [Hazards](hazards.md)
- [The maker's material](maker-material.md)
- [Open questions to look up or ask](open-questions-other.md)
- [From parts to a walking robot](../rebuild/commissioning.md)
- [Control board firmware design](../rebuild/control-board-firmware-design.md)
- [What a rebuild takes](../rebuild/rebuild-overview.md)
- [The control board's firmware](../software/control-board-firmware.md)

</details>

### maker-rrc-v1-1-routines

- **What:** [Routines (appendix, board versions 1.0 and 1.1)](https://drive.google.com/drive/folders/1EVSvyAyYXwWV6nFqIH4uZ19OWZksGE2J), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** Firmware projects of the sister board (RRC) for several wheeled and tracked vehicles, such as the 5-in-1 switching routine.
- **Terms found:** none found
- **How this spec uses it:** restated

### maker-rrc-v1-1-schematic-explanation

- **What:** [2. ROS Robot Controller Schematic Explanation (board versions 1.0 and 1.1)](https://drive.google.com/drive/folders/1TqwfYaTUUbAR0qwMXtI8T3rz0LooR8t5#2.%20ROS%20Robot%20Controller%20Schematic%20Explanation.pdf), published by Hiwonder
- **Edition read:** created 2024-05-23, 22 pages, sha256 91cb61ebec7a1f8f79169527af306cf32dba604971264116a733a66a482ca915, read on 2026-12-29
- **Covers:** The circuits of the sister board (RRC), versions 1.0 and 1.1, in words.
- **Terms found:** none found
- **How this spec uses it:** restated

### maker-rrc-v1-1-servo-source

- **What:** [RosRobotControllerM4_serial_servo_read.zip (lesson 8, board versions 1.0 and 1.1)](https://drive.google.com/drive/folders/1NNj1YK20OBNgSl2enp-57IqNQyy8qWRx#RosRobotControllerM4_serial_servo_read.zip), published by Hiwonder
- **Edition read:** 21255231 bytes, sha256 a9c0b04ef224321dbae6763d8f2c29c22d95b22e701bec298228fe5529a8c2ce, read on 2026-12-29
- **Covers:** The most complete source for board version 1.1 that was read: servo bus, protocol, supply voltage, buzzer, buttons, lights.
- **Terms found:** none found
- **How this spec uses it:** restated

### maker-rrc-v1-2-factory-firmware

- **What:** [RosRobotControllerM4.hex (Factory Firmware, board version 1.2)](https://drive.google.com/drive/folders/1Tv_p8UivuweyRRbqFKGUDKg1OQ-9QI7N#RosRobotControllerM4.hex), published by Hiwonder
- **Edition read:** 231098 bytes, sha256 c1b9983050d2d192809850d1e548bcfae2adf544eed1f90e9df87198c38394c2, read on 2026-12-29
- **Covers:** A relative of the ROSpider's firmware file, with the same display task and alarm tone. For comparison only: never load it on a ROSpider.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [The control board's firmware](../software/control-board-firmware.md)

### maker-rrc-v1-2-firmware-source

- **What:** [RosRobotControllerM4-armclang.rar (lesson 16, board version 1.2)](https://drive.google.com/drive/folders/1aiteOKENV2LRGudNa0ktd-nDvCHS4nhR#RosRobotControllerM4-armclang.rar), published by Hiwonder
- **Edition read:** 31975157 bytes, sha256 21b51bbea734a791bd10816dbf7c0a9dd7d4fb284a050fd420529bb7db87a55a, read on 2026-12-29
- **Covers:** The maker's own published source nearest to the ROSpider's firmware file: servo bus, protocol, voltage report, buttons, QMI8658. It has no display task, and its servo bus switching is opposite to the ROSpider's board, so never load it there.
- **Terms found:** none found; third-party libraries in it have their own terms
- **How this spec uses it:** restated
- **Cited by:** [Control board serial protocol](../api/control-board-serial-protocol.md); [The maker's material](maker-material.md); [Control board firmware design](../rebuild/control-board-firmware-design.md); [The control board's firmware](../software/control-board-firmware.md)

### maker-rrc-v1-2-hardware-introduction

- **What:** [1. ROS Robot Controller Hardware Introduction (board version 1.2)](https://drive.google.com/drive/folders/1veQpjctcZdG6AKbEzQzA222D5pS6ygZm#1.%20ROS%20Robot%20Controller%20Hardware%20Introduction.pdf), published by Hiwonder
- **Edition read:** created 2026-10-21, 4 pages, sha256 3c5f4b592ea25913602e432791b590f708db4d026ded2d4d83946077fb2ca4f1, read on 2026-12-29
- **Covers:** Parts, sockets and limits of the sister board (RRC), version 1.2.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Control board](../hardware/control-board.md)

### maker-rrc-v1-2-lesson-sources

- **What:** [3. RosRobot Controller Program Analysis (board version 1.2): lessons and source projects](https://drive.google.com/drive/folders/18fUX7Z_yzEXgcqC1sU9rbgQgTdsgZqLz), published by Hiwonder
- **Edition read:** undated; lessons of 2024 and 2025, read on 2026-12-29
- **Covers:** The same lessons for board version 1.2. Of 29 texts compared, 27 are word for word those for version 1.1.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [The maker's material](maker-material.md)

### maker-rrc-v1-2-routines

- **What:** [Routine (appendix, board version 1.2)](https://drive.google.com/drive/folders/1LexpSeSm3ClNTJDXfTlP-Klvjfrts4CS), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** The same kind of projects for board version 1.2 (5-in-1, 7-in-1, differential drive).
- **Terms found:** none found
- **How this spec uses it:** restated

### maker-rrc-v1-2-schematic-explanation

- **What:** [2. ROS Robot Controller Schematic Explanation (board version 1.2)](https://drive.google.com/drive/folders/1veQpjctcZdG6AKbEzQzA222D5pS6ygZm#2.%20ROS%20Robot%20Controller%20Schematic%20Explanation.pdf), published by Hiwonder
- **Edition read:** created 2026-10-21, 22 pages, sha256 5fb5ffa80645cf270560f6059ba286e2f42102b663004a6cc6e5d74f47794cf2, read on 2026-12-29
- **Covers:** The circuits of the sister board (RRC), version 1.2, in words. It names the 16 MHz crystal and the QMI8658, which the ROSpider's board also has.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Control board](../hardware/control-board.md)

### maker-schematic

- **What:** [ROSpider control board schematic, revision V1.0, dated 2025-07-07, two sheets](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html), published by Hiwonder
- **Edition read:** V1.0 of 2025-07-07, read on 2026-12-28
- **Covers:** Chips, nets and connectors of the control board. Connections are restated as tables and drawn anew; the file itself is only linked (through the manual's appendix). In the maker's download folder it is SCH_Ros pider Controller V1.0.pdf under 4. Hardware Materials (409056 bytes).
- **Terms found:** none found
- **How this spec uses it:** redrawn
- **Describes:** Control board ([Control board](../hardware/control-board.md#identity-and-photographs)); Buzzer of the control board ([Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md)); Battery voltage measurement ([Sensors](../hardware/sensors.md#where-each-one-sits))

<details>
<summary>Cited by 55 pages</summary>

- [Control board reports](../api/control-board-reports.md)
- [Control board serial protocol](../api/control-board-serial-protocol.md)
- [Control layers](../api/control-layers.md)
- [Python libraries](../api/python-libraries.md)
- [ROS 2 message types](../api/ros2-message-types.md)
- [ROS 2 topics](../api/ros2-topics.md)
- [Servo bus protocol](../api/servo-bus-protocol.md)
- [Servo control](../api/servo-control.md)
- [Display, buzzer, lights, buttons and gamepad from a program](../api/using-display-and-controls.md)
- [Buses and registers](../hardware/buses-and-registers.md)
- [Components](../hardware/components.md)
- [Supply of the computer](../hardware/computer-supply.md)
- [Computer](../hardware/computer.md)
- [Control board microcontroller](../hardware/control-board-microcontroller.md)
- [Control board](../hardware/control-board.md)
- [Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md)
- [IMU](../hardware/imu.md)
- [Power](../hardware/power.md)
- [Sensors](../hardware/sensors.md)
- [Servos](../hardware/servos.md)
- [Specifications](../hardware/specifications.md)
- [Wiring](../hardware/wiring.md)
- [Hazards](hazards.md)
- [Known problems](known-problems.md)
- [The maker's material](maker-material.md)
- [Open questions to look up or ask](open-questions-other.md)
- [Open questions for the robot switched on](open-questions-robot-on.md)
- [Open questions for the teardown](open-questions-teardown.md)
- [Quick start](quick-start.md)
- [System overview](system-overview.md)
- [Check a rebuilt robot against the original](../rebuild/acceptance-tests.md)
- [Bill of materials](../rebuild/bill-of-materials.md)
- [Board driver library](../rebuild/board-driver-library.md)
- [Board driver program](../rebuild/board-driver-program.md)
- [Board driver: tests](../rebuild/board-driver-tests.md)
- [From parts to a walking robot](../rebuild/commissioning.md)
- [Control board circuit](../rebuild/control-board-circuit.md)
- [Control board firmware design](../rebuild/control-board-firmware-design.md)
- [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)
- [Desktop tools: servo tool](../rebuild/desktop-tools-servo-tool.md)
- [Desktop tools](../rebuild/desktop-tools.md)
- [What a rebuild takes](../rebuild/rebuild-overview.md)
- [Servo set-up](../rebuild/servo-setup.md)
- [Small devices](../rebuild/small-devices-integration.md)
- [Wiring harness: current limits](../rebuild/wiring-harness-current-limits.md)
- [Wiring harness: proofs and tests](../rebuild/wiring-harness-tests.md)
- [Wiring harness](../rebuild/wiring-harness.md)
- [The control board's firmware](../software/control-board-firmware.md)
- [Operations](../software/operations.md)
- [Scripts on the computer and in the container](../software/scripts.md)
- [Start-up](../software/startup.md)
- [Systemd services](../software/systemd-services.md)
- [Refitting and first power-on](../teardown/refitting-and-first-power-on.md)
- [Teardown plan](../teardown/teardown-plan.md)
- [Teardown record](../teardown/teardown-record.md)

</details>

### maker-servo-bus-protocol

- **What:** [Hiwonder Bus Servo Communication Protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view), published by Hiwonder
- **Edition read:** created 2024-09-21, 14 pages, sha256 c6ed885f2c41fe1430feadfe3ad5120adea9c610cc2278fc05b0aebfdabefdb2, read on 2026-12-29
- **Covers:** The protocol of the serial servo bus: packet layout, checksum, IDs and every read and write command. This copy is from the HX-35H's folder; the text does not name the servo models. The HTS-20H's folder holds the same file. The copies in the HX-12H's folder and in the control board family's lesson 8 (created 2022-04-25) have the same text but lack one note of this copy, which says that a new command interrupts a movement that has not ended.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Serial bus servos (24) ([Servos](../hardware/servos.md#more-about-each-model)); Servo bus protocol ([Software stack](../software/software-stack.md#every-software-part)); Servo position (one in each of the 24 servos) ([Sensors](../hardware/sensors.md#where-each-one-sits)); Servo temperature (one in each of the 24 servos) ([Sensors](../hardware/sensors.md#where-each-one-sits)); Servo voltage (one in each of the 24 servos) ([Sensors](../hardware/sensors.md#where-each-one-sits)); HX-35H ([Servos](../hardware/servos.md#models)); HTS-20H ([Servos](../hardware/servos.md#models)); HX-12H ([Servos](../hardware/servos.md#models))

<details>
<summary>Cited by 30 pages</summary>

- [Control board serial protocol](../api/control-board-serial-protocol.md)
- [Python libraries](../api/python-libraries.md)
- [ROS 2 message types](../api/ros2-message-types.md)
- [ROS 2 topics](../api/ros2-topics.md)
- [Servo bus protocol](../api/servo-bus-protocol.md)
- [Servo control](../api/servo-control.md)
- [Components](../hardware/components.md)
- [Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md)
- [Power](../hardware/power.md)
- [Sensors](../hardware/sensors.md)
- [Servos at work](../hardware/servos-at-work.md)
- [Servos](../hardware/servos.md)
- [Specifications](../hardware/specifications.md)
- [Hazards](hazards.md)
- [Known problems](known-problems.md)
- [Open questions to look up or ask](open-questions-other.md)
- [Open questions for the robot switched on](open-questions-robot-on.md)
- [System overview](system-overview.md)
- [Check a rebuilt robot against the original](../rebuild/acceptance-tests.md)
- [Board driver library](../rebuild/board-driver-library.md)
- [Board driver program](../rebuild/board-driver-program.md)
- [Board driver: tests](../rebuild/board-driver-tests.md)
- [From parts to a walking robot](../rebuild/commissioning.md)
- [Desktop tools: servo tool](../rebuild/desktop-tools-servo-tool.md)
- [Desktop tools](../rebuild/desktop-tools.md)
- [Interface definitions](../rebuild/interface-definitions.md)
- [Servo behavior and bus adapter](../rebuild/servo-behavior-and-adapter.md)
- [Servo set-up](../rebuild/servo-setup.md)
- [Scripts on the computer and in the container](../software/scripts.md)
- [Software stack](../software/software-stack.md)

</details>

### maker-servo-debug-board-manual

- **What:** [Servo Debugging Board User Manual](https://drive.google.com/drive/folders/1aN-HyCQpXY6WlqDwE30ecHcXu8R1BxdS#Servo%20Debugging%20Board%20User%20Manual.pdf), published by Hiwonder
- **Edition read:** V1.0, created 2024-09-21, 22 pages, sha256 c04dd46b3b4ec4a36c0e38fa347160708497aaf9bdba0f43e2d0459d6aed3309, read on 2026-12-29
- **Covers:** The BusLinker V2 board and the Windows program Bus Servo Terminal, with which one servo at a time is read and set: ID, limits, alarms, light, offset.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Control layers](../api/control-layers.md); [Servo bus protocol](../api/servo-bus-protocol.md); [Servos](../hardware/servos.md); [Servo set-up](../rebuild/servo-setup.md)

### maker-servo-debug-board-schematic

- **What:** [Schematic Diagram for Debugging Board](https://drive.google.com/drive/folders/1QYqTrM3dYajJ5f5t7PsK_riE_VOobWUt#Schematic%20Diagram%20for%20Debugging%20Board.JPG), published by Hiwonder
- **Edition read:** undated, sha256 ed9737bc208d1c7ce1d50f008dc433948c0c2685a6e37cb94dce72ceb71c3f2e, read on 2026-12-29
- **Covers:** The circuit of the BusLinker board, with the pin order of its servo sockets.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Servo behavior and bus adapter](../rebuild/servo-behavior-and-adapter.md)

### maker-servo-driving-circuit-guide

- **What:** [Servo Secondary Development-Driving Circuit Instruction](https://drive.google.com/drive/folders/1nYdyOBrV4LQEjBDFGiHTb9yw-bD2LAx6#Servo%20Secondary%20Development-Driving%20Cuircuit%20Instruction%20.pdf), published by Hiwonder
- **Edition read:** V1.0, created 2024-09-21, 8 pages, sha256 e74874ce49c84ddf0af494e044ddc54ae682060eee48668d653cf14498a8acec, read on 2026-12-29
- **Covers:** How to build a circuit that drives the servo bus, and the supply current to allow for each servo. From the HX-35H's folder.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Power](../hardware/power.md); [Servo behavior and bus adapter](../rebuild/servo-behavior-and-adapter.md); [Wiring harness: current limits](../rebuild/wiring-harness-current-limits.md); [Wiring harness](../rebuild/wiring-harness.md)

### maker-servo-folder

- **What:** [Hiwonder Serial Bus Servo (Google Drive folder)](https://drive.google.com/drive/folders/1yaZ8iRYgWncdHPopioo7OYuHoGhrMxCi?usp=sharing), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** One folder per servo model with its manual, the protocol, the debugging board's manual and schematic, examples for several computers, and 3-D models of servos and brackets.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Serial bus servos (24) ([Servos](../hardware/servos.md#more-about-each-model)); HX-35H ([Servos](../hardware/servos.md#models)); HTS-20H ([Servos](../hardware/servos.md#models)); HX-12H ([Servos](../hardware/servos.md#models))

<details>
<summary>Cited by 7 pages</summary>

- [Servo bus protocol](../api/servo-bus-protocol.md)
- [Components](../hardware/components.md)
- [Servos](../hardware/servos.md)
- [The maker's material](maker-material.md)
- [System overview](system-overview.md)
- [Servo behavior and bus adapter](../rebuild/servo-behavior-and-adapter.md)
- [Servo set-up](../rebuild/servo-setup.md)

</details>

### maker-servo-id-setting-guide

- **What:** [Servo ID Setting Method (BusLinker Debugging Board)](https://drive.google.com/drive/folders/1QCxap8D4mqGYGRTbqA97uHhhzbMHkmtm#Servo%20ID%20Setting%20Method.pdf), published by Hiwonder
- **Edition read:** created 2024-06-25, 11 pages, sha256 357d5489985713ab0fc988f96cdc7de56bff86a1ad1b92f88512caaaf54eede9, read on 2026-12-29
- **Covers:** Giving a servo its ID with the BusLinker board. Its example is another servo with a lower supply voltage than the ROSpider's.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Servos](../hardware/servos.md)

### maker-servo-sdk-source

- **What:** [Hiwonder/hiwonder-servo-sdk](https://github.com/Hiwonder/hiwonder-servo-sdk), published by Hiwonder
- **Edition read:** branch main, commit 07ca3dd, 2026-12-14, read on 2026-12-29
- **Covers:** Protocol and libraries for the HX-30HM servo only. Listed as a warning: that servo speaks another protocol, so this does not fit the ROSpider's servos.
- **Terms found:** MIT
- **How this spec uses it:** restated
- **Cited by:** [Servo bus protocol](../api/servo-bus-protocol.md); [The maker's material](maker-material.md)

### maker-servo-wire-specification

- **What:** [Wire Specification](https://drive.google.com/drive/folders/1D73JTO6mecfFVXBRFmzTqvqdP-nhZKh3#Wire%20Specification.pdf), published by Hiwonder
- **Edition read:** created 2024-09-21, 3 pages, sha256 b1e2c8d1fe2e381ada76cf1974177ad14e3a50a7ed9dc6a43a9cb0115c2ef34f, read on 2026-12-29
- **Covers:** The names of the servo cables and their connectors. From the HX-35H's folder.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Servos](../hardware/servos.md); [Wiring](../hardware/wiring.md); [Bill of materials](../rebuild/bill-of-materials.md)

### maker-simulation-package

- **What:** [simulations.zip: robot model, MoveIt set-up and Gazebo package](https://drive.google.com/drive/folders/14vpqxGBRmrJOEMnqXS1iwp8ipDndMqwE#simulations.zip), published by Hiwonder
- **Edition read:** newest file of 2025-11-27, 35447346 bytes, sha256 b32878669e1edc6911f76f608499ab9e3132cf65fa6542eeda179fa9fdc344a8, read on 2026-12-29
- **Covers:** The packages rospider_description, robot_moveit_config and robot_gazebo for the simulation of manual chapter 10. The public code repository lacks robot_gazebo.
- **Terms found:** No license file. robot_moveit_config's manifest says BSD; the other two say TODO
- **How this spec uses it:** restated
- **Describes:** robot_moveit_config ([The maker's ROS 2 workspace](../software/ros2-workspace.md#packages-that-you-start-yourself))

<details>
<summary>Cited by 7 pages</summary>

- [Maker applications](../api/maker-applications.md)
- [Manipulator](../api/manipulator.md)
- [Stored motions and stances](../api/stored-motions.md)
- [Mechanical](../hardware/mechanical.md)
- [The maker's material](maker-material.md)
- [The maker's ROS 2 workspace](../software/ros2-workspace.md)
- [Software stack](../software/software-stack.md)

</details>

### maker-simulation-settings-file

- **What:** [.typerc, the settings file for the simulation computer](https://drive.google.com/drive/folders/14vpqxGBRmrJOEMnqXS1iwp8ipDndMqwE#.typerc), published by Hiwonder
- **Edition read:** V1.1.0 of 2025-11-25 by its own text, 1272 bytes, sha256 4e065a2d8a1592eb3fb9cb936419debacc12a26ea895196e3c69c04fa76f763e, read on 2026-12-29
- **Covers:** The published edition of the file in which the robot's kit, sensors, language and ROS 2 domain are set. The examined robot has a later one with other values.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [ROS 2 basics on this robot](../api/ros2-basics.md); [Sound](../hardware/sound.md); [The maker's material](maker-material.md); [Settings and calibration](../rebuild/settings-and-calibration.md); [Configuration](../software/configuration.md)

### maker-six-microphone-product-page

- **What:** [Hiwonder 6-Microphone Far-Field Array Module for ROS Robots](https://www.hiwonder.com/products/6-microphone), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** The ring of six microphones with its processing board and housing, sold alone as order number 21090477, or as 21090478 with a USB sound card and a loudspeaker. Ring 79.5 mm in diameter, processing board 90 x 50 mm, as in the maker's lesson; it names another microphone type (SM0102B-TD381-M02), another current (50 mA) and a range of 6 m.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Six-microphone array ([Sound](../hardware/sound.md#documents-and-full-records))
- **Cited by:** [Components](../hardware/components.md); [Sound](../hardware/sound.md); [Voice devices](../rebuild/voice-devices.md)

### maker-spiderpi-pro-source

- **What:** [Hiwonder/SpiderPi-Pro](https://github.com/Hiwonder/SpiderPi-Pro), published by Hiwonder
- **Edition read:** branch main, commit 06c632e, 2026-12-14, read on 2026-12-29
- **Covers:** Code of a six-legged robot with an arm on the same control board family but with another servo numbering. The stored motion wave_and_grip comes from it.
- **Terms found:** MIT
- **How this spec uses it:** restated

<details>
<summary>Cited by 7 pages</summary>

- [Python libraries](../api/python-libraries.md)
- [ROS 2 topics](../api/ros2-topics.md)
- [Stored motions and stances](../api/stored-motions.md)
- [Walking](../api/walking.md)
- [Hazards](hazards.md)
- [Stored motion files: public copies and stairs](../rebuild/stored-motion-files-public-and-described.md)
- [Stored motion files](../rebuild/stored-motion-files.md)

</details>

### maker-system-image-notice

- **What:** [Important Notice (system image and source code)](https://drive.google.com/drive/folders/1QUbFZpGfYVjWeUPN7r8Nz1EgTxNAuO9s#Important%20Notice.pdf), published by Hiwonder
- **Edition read:** created 2025-09-25, 1 page, sha256 22af186f099b19f7ab8a271eb92676aea0d8602983713060404728a8f9c8ca89, read on 2026-12-29
- **Covers:** The maker's conditions for the system image and source code that customers receive.
- **Terms found:** It states terms for the system image and source code given to customers: personal use only, no public sharing or redistribution
- **How this spec uses it:** restated
- **Cited by:** [The maker's material](maker-material.md); [Bill of materials](../rebuild/bill-of-materials.md); [What a rebuild takes](../rebuild/rebuild-overview.md); [Storage and boot](../software/storage-and-boot.md)

### maker-usb-camera-introduction

- **What:** [1. Monocular Camera Introduction](https://drive.google.com/drive/folders/11e-FhxtnCvKmplEkv_zn7u1UKFz-VsZ3#1.%20Monocular%20Camera%20Introduction.pdf), published by Hiwonder
- **Edition read:** created 2025-09-04, 4 pages, sha256 3c0dbc078502b829be7bbf55ff96d032025dff815a3e4dca5161ccca03fe7b3a, read on 2026-12-29
- **Covers:** The USB camera of the Starter kit, for three lens angles. The examined robot has the depth camera instead.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Color camera without depth (USB) ([Components](../hardware/components.md#parts-whose-origin-is-not-known)); Color camera without depth (USB) ([Sensors](../hardware/sensors.md#where-each-one-sits))
- **Cited by:** [Components](../hardware/components.md); [Mechanical](../hardware/mechanical.md); [Sensors](../hardware/sensors.md)

### maker-wonderecho-pro-command-words

- **What:** [Command Word Broadcast Protocol English Template.xlsx](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#Command%20Word%20Broadcast%20Protocol%20English%20Template.xlsx), published by Hiwonder
- **Edition read:** undated, 19417 bytes, sha256 0969801f37cf87b0e437797125f74ccc5044eee8e9ad6292e8a8e0ac2e149fd5, read on 2026-12-29
- **Covers:** The words that the published English firmware of the voice box knows, and the bytes it sends for each.
- **Terms found:** none found
- **How this spec uses it:** restated

<details>
<summary>Cited by 17 pages</summary>

- [Maker applications](../api/maker-applications.md)
- [ROS 2 nodes](../api/ros2-nodes.md)
- [ROS 2 parameters](../api/ros2-parameters.md)
- [Sensor interfaces](../api/sensor-interfaces.md)
- [Display, buzzer, lights, buttons and gamepad from a program](../api/using-display-and-controls.md)
- [Sound](../hardware/sound.md)
- [Hazards](hazards.md)
- [The maker's material](maker-material.md)
- [Large-model programs: speech and answers](../rebuild/large-model-programs.md)
- [Voice helpers](../rebuild/maker-libraries-voice-helpers.md)
- [Small devices](../rebuild/small-devices-integration.md)
- [Start-up chain](../rebuild/start-up-chain.md)
- [Voice devices](../rebuild/voice-devices.md)
- [Voice programs](../rebuild/voice-programs.md)
- [Configuration](../software/configuration.md)
- [Operations](../software/operations.md)
- [Start-up](../software/startup.md)

</details>

### maker-wonderecho-pro-factory-firmware-folder

- **What:** [Appendix (Google Drive folder linked from manual chapter 11 as 'Source Code')](https://drive.google.com/drive/folders/1Na86By9er9Jj1_1YXz3sxAwePrIgSUcN), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** Tools, two factory firmware files (English and Chinese) for the voice box, and their two word lists as spreadsheets. The word lists and the readable texts of the firmware files were read. In both, the numbers mean other words than the robot's voice program expects. In spite of the link's name there is no source code in it.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [The maker's material](maker-material.md); [Voice devices](../rebuild/voice-devices.md)

### maker-wonderecho-pro-firmware

- **What:** [English firmware (wake word hello hiwonder).bin](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#English%20firmware%20%28wake%20word%20hello%20hiwonder%29.bin), published by Hiwonder
- **Edition read:** undated, 1505191 bytes, sha256 4c611a915ec136bf7e0358ed053562d9c3818b951e9f89383eaf71135f03637c, read on 2026-12-29
- **Covers:** The English firmware for the voice box. Only the readable texts in it were looked at; its words are not the ones that the robot's voice program expects.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [The maker's material](maker-material.md)

### maker-wonderecho-pro-firmware-guide

- **What:** [03 Firmware Creation (WonderEcho Pro)](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#03%20Firmware%20Creation.pdf), published by Hiwonder
- **Edition read:** created 2025-11-21, 6 pages, sha256 71b9db6e4886d7a0610c6da8b1400e7ebb17e75201671fbff1b56255765a9bc5, read on 2026-12-29
- **Covers:** Making firmware with other wake words and command words on the chip maker's web site, and the pin settings to choose there.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Sound](../hardware/sound.md); [The maker's material](maker-material.md); [Voice devices](../rebuild/voice-devices.md)

### maker-wonderecho-pro-flashing-guide

- **What:** [02 Firmware Flashing (WonderEcho Pro)](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#02%20Firmware%20Flashing.pdf), published by Hiwonder
- **Edition read:** created 2025-11-21, 5 pages, sha256 b87f4c7fcc85c4fa52857968c7572679bb334b1ed6833949c9264754e6888c32, read on 2026-12-29
- **Covers:** Writing the voice box's firmware from a Windows computer, its serial settings, and the bytes it sends for the wake word.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Buses and registers](../hardware/buses-and-registers.md); [Wiring](../hardware/wiring.md); [The maker's material](maker-material.md); [Voice devices](../rebuild/voice-devices.md)

### maker-wonderecho-pro-introduction

- **What:** [01 Introduction to WonderEcho Pro](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#01%20Introduction%20to%20WonderEcho%20Pro.pdf), published by Hiwonder
- **Edition read:** created 2025-06-24, 4 pages, sha256 74bb4b0c37cbd7c3002eecca681c2d2a1a4f7a2f8bea7277d337c51307331db5, read on 2026-12-29
- **Covers:** The voice box of the Advanced kit: chip, supply, loudspeaker power, recording and playback test.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** WonderEcho Pro voice box ([Sound](../hardware/sound.md#documents-and-full-records)); Microphone of the WonderEcho Pro voice box ([Sound](../hardware/sound.md#mounting-and-cable))
- **Cited by:** [Components](../hardware/components.md); [Sensors](../hardware/sensors.md); [Sound](../hardware/sound.md); [The maker's material](maker-material.md); [Voice devices](../rebuild/voice-devices.md)

### maker-wonderecho-pro-overview

- **What:** [10. Voice Control Course (ROSOrin Pro documentation)](https://wiki.hiwonder.com/projects/rosorin-pro/en/latest/docs/10_Voice_Control_Course.html), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** Section 10.1 gives features, specification, sound tests and firmware writing of the WonderEcho Pro voice module. Written for the ROSOrin Pro, another Hiwonder robot with the same module.
- **Terms found:** none found
- **Describes:** WonderEcho Pro voice box ([Sound](../hardware/sound.md#documents-and-full-records)); Microphone of the WonderEcho Pro voice box ([Sound](../hardware/sound.md#mounting-and-cable))
- **Cited by:** [Components](../hardware/components.md); [Sensors](../hardware/sensors.md); [Sound](../hardware/sound.md)

### maker-wonderecho-product-page

- **What:** [Hiwonder WonderEcho AI Voice Recognition Module](https://www.hiwonder.com/products/wonderecho), published by Hiwonder
- **Edition read:** undated, read on 2026-12-29
- **Covers:** The small voice module WonderEcho, 48 x 24 mm, order number 21090150, which speaks over I2C. It has the same speech chip as the WonderEcho Pro, but is another device.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Voice devices](../rebuild/voice-devices.md)

### mapir-rf2o-laser-odometry-source

- **What:** [MAPIRlab/rf2o_laser_odometry (ros2 branch)](https://github.com/MAPIRlab/rf2o_laser_odometry/tree/ros2), published by MAPIR Lab, University of Malaga
- **Edition read:** branch ros2, commit b38c68e, 2023-04-28 (0.1.0), read on 2026-12-29
- **Covers:** Works out movement from one lidar scan to the next. The robot's copy is this commit with changes in one source file.
- **Terms found:** GPL-3.0
- **Describes:** Workspaces with other people's ROS packages ([The maker's ROS 2 workspace](../software/ros2-workspace.md)); rf2o_laser_odometry ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package))

<details>
<summary>Cited by 6 pages</summary>

- [ROS 2 launch files](../api/ros2-launch-files.md)
- [ROS 2 nodes](../api/ros2-nodes.md)
- [Mapping and navigation set-up](../rebuild/mapping-and-navigation-setup.md)
- [Third-party software](../rebuild/third-party-software.md)
- [The maker's ROS 2 workspace](../software/ros2-workspace.md)
- [Software stack](../software/software-stack.md)

</details>

### maximkulkin-servo-bus-source

- **What:** [LewanSoul LX-16A servos driver & GUI](https://github.com/maximkulkin/lewansoul-lx16a), published by GitHub user maximkulkin
- **Edition read:** commit 0654bdd, 2023-03-06, read on 2026-12-29
- **Covers:** Python library and window program for setting servo IDs and limits. By an independent developer for the LX-16A, a lower-voltage servo of the same protocol family.
- **Terms found:** MIT
- **Cited by:** [Servo bus protocol](../api/servo-bus-protocol.md)

### mcc-bzt52b3v3js-data-sheet

- **What:** [BZT52B3V0JS THRU BZT52B75JS](https://datasheet.lcsc.com/datasheet/pdf/8004cd9b9d8e2ee9283ba07adaa53920.pdf), published by Micro Commercial Components (MCC)
- **Edition read:** Rev 3-5, 2020-12-01, read on 2026-12-29
- **Covers:** Ratings of the 3.3 V Zener diode on the servo bus line. A distributor's copy (LCSC), because the manufacturer's site did not open.
- **Terms found:** none found
- **Describes:** BZT52B3V3JS ([Control board](../hardware/control-board.md#chips))
- **Cited by:** [Control board](../hardware/control-board.md); [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

### mediapipe-package-record

- **What:** [mediapipe on the Python Package Index](https://pypi.org/project/mediapipe/), published by Google, on the Python Package Index
- **Edition read:** as of 2026-12-29, read on 2026-12-29
- **Covers:** Which versions can still be installed on arm64, and what they need. The robot's 0.10.9 is no longer there.
- **Terms found:** Apache 2.0, by the package record
- **How this spec uses it:** restated
- **Cited by:** [Fill the container](../rebuild/commissioning-container.md); [Example programs: hands, faces and bodies](../rebuild/example-programs-hands-and-bodies.md)

### moby-docker-engine-source

- **What:** [moby/moby, tag v20.10.21](https://github.com/moby/moby/tree/v20.10.21), published by Moby project
- **Edition read:** tag v20.10.21, the version on the robot, read on 2026-12-29
- **Covers:** What Docker does with a shared /dev folder, with a privileged container and with a missing folder.
- **Terms found:** Apache-2.0
- **How this spec uses it:** restated
- **Cited by:** [The container](../software/container.md)

### molex-5264-product-specification

- **What:** [Product Specification: 2.5 Pitch Low Profile Connector](https://www.farnell.com/datasheets/2649112.pdf), published by Molex
- **Edition read:** PS-5264-001, revision G of 2015-10-20, 17 pages, read on 2026-12-29
- **Covers:** Current rating by wire size and handling limits of the 5264 series, a 2.5 mm connector type. A distributor's copy (Farnell).
- **Terms found:** Marked proprietary to Molex, not to be used without written permission: link only, copy nothing
- **How this spec uses it:** restated

<details>
<summary>Cited by 7 pages</summary>

- [Servos](../hardware/servos.md)
- [Wiring](../hardware/wiring.md)
- [Hazards](hazards.md)
- [Bill of materials](../rebuild/bill-of-materials.md)
- [Wiring harness: current limits](../rebuild/wiring-harness-current-limits.md)
- [Wiring harness: proofs and tests](../rebuild/wiring-harness-tests.md)
- [Wiring harness](../rebuild/wiring-harness.md)

</details>

### moveit-task-constructor-source

- **What:** [moveit/moveit_task_constructor (humble branch)](https://github.com/moveit/moveit_task_constructor/tree/humble), published by MoveIt project
- **Edition read:** branch humble, 0.1.3, read on 2026-12-29
- **Covers:** Arm movements in several stages; built on the robot, but no launch file of the maker's starts it. All files of the robot's copy are the project's own; no single commit equals it, commit 0857351 of 2024-04-14 is the nearest.
- **Terms found:** BSD-3-Clause
- **Describes:** moveit_task_constructor_capabilities ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package)); moveit_task_constructor_core ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package)); moveit_task_constructor_demo ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package)); moveit_task_constructor_msgs ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package)); rviz_marker_tools ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package)); moveit_task_constructor_visualization ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package))
- **Cited by:** [Third-party software](../rebuild/third-party-software.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### moveit2-documentation

- **What:** [MoveIt 2 Documentation - MoveIt Documentation: Humble](https://moveit.picknik.ai/humble/index.html), published by MoveIt project / PickNik Robotics
- **Edition read:** Humble, read on 2026-12-29
- **Covers:** Planning of arm movements: concepts, tutorials and settings files.
- **Terms found:** BSD-3-Clause (moveit2 and moveit2_tutorials repositories)
- **Describes:** ros-humble-moveit ([Software stack](../software/software-stack.md#every-listed-package-of-the-container))
- **Cited by:** [Manipulator](../api/manipulator.md); [Software stack](../software/software-stack.md)

### moveit2-source

- **What:** [moveit/moveit2 (humble branch)](https://github.com/moveit/moveit2/tree/humble), published by MoveIt project
- **Edition read:** branch humble, read on 2026-12-29
- **Covers:** Source of the arm planner and of the assistant that generated the maker's MoveIt settings.
- **Terms found:** BSD-3-Clause
- **Describes:** ros-humble-moveit ([Software stack](../software/software-stack.md#every-listed-package-of-the-container))
- **Cited by:** [Software stack](../software/software-stack.md)

### moveit2-tutorials-source

- **What:** [moveit/moveit2_tutorials](https://github.com/moveit/moveit2_tutorials/tree/20be39797b17e460fda48975a0a8ee25f8ad87ac), published by MoveIt project
- **Edition read:** commit 20be397, 2024-02-21, read on 2026-12-29
- **Covers:** Example packages that lie unused in the container, unchanged.
- **Terms found:** BSD-3-Clause
- **How this spec uses it:** restated
- **Describes:** moveit2_tutorials ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package))
- **Cited by:** [Third-party software](../rebuild/third-party-software.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### nav2-documentation

- **What:** [NAV2 - Nav2 Docs](https://docs.nav2.org/rolling/index.html), published by Nav2 project
- **Edition read:** rolling edition, read on 2026-12-29
- **Covers:** Concepts, set-up and settings of Nav2. No Humble edition was found, so settings may differ from the robot's.
- **Terms found:** Apache-2.0 (documentation source repository)
- **Describes:** ros-humble-navigation2 and ros-humble-nav2-bringup ([Software stack](../software/software-stack.md#every-listed-package-of-the-container))
- **Cited by:** [Maker applications](../api/maker-applications.md); [ROS 2 parameters](../api/ros2-parameters.md); [Software stack](../software/software-stack.md)

### nav2-source

- **What:** [ros-navigation/navigation2, tag 1.1.14](https://github.com/ros-navigation/navigation2/tree/1.1.14), published by Nav2 project
- **Edition read:** tag 1.1.14, the version in the container, read on 2026-12-29
- **Covers:** The navigation packages; the maker's launch and settings files are edited copies of theirs. Also the default values of settings that those files leave out.
- **Terms found:** Mixed; LICENSE lists LGPL-2.1-or-later and Apache-2.0 among others (nav2_amcl is LGPL)
- **Describes:** ros-humble-navigation2 and ros-humble-nav2-bringup ([Software stack](../software/software-stack.md#every-listed-package-of-the-container))

<details>
<summary>Cited by 15 pages</summary>

- [Control layers](../api/control-layers.md)
- [Maker applications](../api/maker-applications.md)
- [ROS 2 launch files](../api/ros2-launch-files.md)
- [ROS 2 message types](../api/ros2-message-types.md)
- [ROS 2 nodes](../api/ros2-nodes.md)
- [ROS 2 services and actions](../api/ros2-services.md)
- [ROS 2 topics](../api/ros2-topics.md)
- [Known problems](known-problems.md)
- [Example programs that carry objects](../rebuild/example-programs-transport.md)
- [File formats](../rebuild/file-formats.md)
- [Launch tree: views on a screen](../rebuild/launch-tree-views.md)
- [Mapping and navigation: maps and views](../rebuild/mapping-and-navigation-maps-and-views.md)
- [Mapping and navigation set-up](../rebuild/mapping-and-navigation-setup.md)
- [Mapping and navigation: repairs and tests](../rebuild/mapping-and-navigation-tests.md)
- [Software stack](../software/software-stack.md)

</details>

### nce-ncep3040q-data-sheet

- **What:** [NCEP3040Q: NCE N-Channel Super Trench Power MOSFET](https://www.ncepower.com/upload/cn/propdf/NCEP3040Q.pdf), published by Wuxi NCE Power Co., Ltd
- **Edition read:** V2.1, 6 pages, read on 2026-12-29
- **Covers:** Limits of the transistor that the schematic names for place U8 in the control board's 5 V output. The schematic marks it as not fitted, and the maker's photograph shows the place empty.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Empty place for a transistor (NCEP3040Q) with which U4 could switch the computer's supply. A copper link (PP1) bridges it. ([Control board](../hardware/control-board.md#chips))
- **Cited by:** [Control board](../hardware/control-board.md)

### nodesource-setup-22-script

- **What:** [NodeSource set-up script for Node.js 22.x](https://deb.nodesource.com/setup_22.x), published by NodeSource
- **Edition read:** as served on 2026-12-29, read on 2026-12-29
- **Covers:** Where the key of the Node.js archive comes from, and the two apt preference files that the container holds.
- **Terms found:** none found
- **How this spec uses it:** restated

### nomachine-product-lifecycle

- **What:** [Supported branch versions and product lifecycle](https://kb.nomachine.com/AR06P00985), published by NoMachine
- **Edition read:** AR06P00985, 2026-11-24, read on 2026-12-29
- **Covers:** Support dates of each version of the remote desktop program.
- **Terms found:** none found
- **Describes:** NoMachine ([Operating system](../software/operating-system.md#at-a-glance)); nomachine ([Operating system](../software/operating-system.md#reference))
- **Cited by:** [Operating system](../software/operating-system.md); [Software stack](../software/software-stack.md)

### nvidia-container-mount-plugins-documentation

- **What:** [Mount Plugins Specification](https://github.com/NVIDIA/libnvidia-container/blob/jetson/design/mount_plugins.md), published by NVIDIA
- **Edition read:** jetson branch, format V1, read on 2026-12-29
- **Covers:** How lists on the computer decide which libraries and devices NVIDIA's runtime adds to a container.
- **Terms found:** Repository license: Apache-2.0; the document calls itself alpha

### nvidia-container-toolkit-documentation

- **What:** [NVIDIA Container Toolkit documentation: Overview](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/index.html), published by NVIDIA
- **Edition read:** latest edition, newer than 1.7.0, read on 2026-12-29
- **Covers:** How containers get access to the graphics processor.
- **Terms found:** not noted; the manual has a license section
- **Describes:** nvidia-container-toolkit ([Operating system](../software/operating-system.md#reference))
- **Cited by:** [Operating system](../software/operating-system.md)

### nvidia-container-toolkit-source

- **What:** [Release v1.7.0, NVIDIA/nvidia-container-toolkit](https://github.com/NVIDIA/nvidia-container-toolkit/releases/tag/v1.7.0), published by NVIDIA
- **Edition read:** v1.7.0, commit f10f533, read on 2026-12-29
- **Covers:** The release that supports Jetson boards, with the versions of its companion packages.
- **Terms found:** none found on the page
- **Describes:** nvidia-container-toolkit ([Operating system](../software/operating-system.md#reference))
- **Cited by:** [Operating system](../software/operating-system.md)

### nvidia-developer-kit-identification-post

- **What:** [Guidance to tell if you are using a NV developer kit](https://forums.developer.nvidia.com/t/guidance-to-tell-if-you-are-using-a-nv-developer-kit/316012), published by NVIDIA (developer forum, pinned post by NVIDIA staff)
- **Edition read:** 2024-12-07, read on 2026-12-29
- **Covers:** How NVIDIA's staff tell their own carrier board from another maker's: the marks underneath and where the card slot sits.
- **Terms found:** none found
- **Describes:** Carrier board under the computer module ([Computer](../hardware/computer.md#at-a-glance))
- **Cited by:** [Components](../hardware/components.md); [Computer](../hardware/computer.md); [Teardown plan](../teardown/teardown-plan.md)

### nvidia-forum-nano-card-slot

- **What:** [MicroSD card not detected on Jetson Nano production module](https://forums.developer.nvidia.com/t/microsd-card-not-detected-on-jetson-nano-production-module/80776), published by NVIDIA developer forum
- **Edition read:** thread of 2019-08-28, read on 2026-12-29
- **Covers:** NVIDIA's staff say which node of the device tree is the card slot of a carrier board for the module with built-in memory, and how to switch it on.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Computer system image](../rebuild/computer-system-image.md)

### nvidia-jetpack-461-card-image

- **What:** [Jetson Nano Developer Kit SD Card Image, JetPack 4.6.1](https://developer.nvidia.com/jetson-nano-sd-card-image), published by NVIDIA
- **Edition read:** JetPack 4.6.1, L4T R32.7.1, 2022-02-22; jetson-nano-jp461-sd-card-image.zip, 6561246401 bytes, sha256 735fea3df2509436ce43e480f2e70d633f0adfe84007ed9ce7f43910e3814168, read on 2026-12-29
- **Covers:** The stock system from which the memory card of the examined robot was made; its partition table, its package database and its settings files were compared with the robot's.
- **Terms found:** NVIDIA's software license agreement for Jetson; the image was opened and compared, nothing was copied
- **How this spec uses it:** restated

<details>
<summary>Cited by 7 pages</summary>

- [Hazards](hazards.md)
- [Computer system image](../rebuild/computer-system-image.md)
- [Computer system packages](../rebuild/computer-system-packages.md)
- [Start-up chain: first start of a memory card](../rebuild/start-up-chain-first-start.md)
- [Operating system](../software/operating-system.md)
- [Storage and boot](../software/storage-and-boot.md)
- [Systemd services](../software/systemd-services.md)

</details>

### nvidia-jetpack-release-page

- **What:** [JetPack SDK 4.6.6](https://developer.nvidia.com/jetpack-sdk-466), published by NVIDIA
- **Edition read:** 4.6.6, read on 2026-12-29
- **Covers:** The JetPack release that Jetson Linux R32.7.6 belongs to, and what it contains.
- **Terms found:** none found

### nvidia-jetson-document-list

- **What:** [Related Documentation](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/downloads.html), published by NVIDIA
- **Edition read:** R32.7.6, read on 2026-12-29
- **Covers:** Number, revision and date of NVIDIA's hardware documents, among them those that need a login.
- **Terms found:** none found

### nvidia-jetson-eeprom-layout

- **What:** [Jetson Module EEPROM Layout](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/jetson_eeprom_layout.html), published by NVIDIA
- **Edition read:** R32.7.6, read on 2026-12-29
- **Covers:** What the module's identity memory holds and how the part number is built.
- **Terms found:** none found
- **Describes:** Small memory (EEPROM) that holds the module's part number and its network addresses. ([Computer](../hardware/computer.md#chips-of-the-module))
- **Cited by:** [Buses and registers](../hardware/buses-and-registers.md); [Computer](../hardware/computer.md)

### nvidia-jetson-expansion-header-guide

- **What:** [Configuring Jetson Expansion Header](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/hw_setup_jetson_io.html), published by NVIDIA
- **Edition read:** R32.7.6, read on 2026-12-29
- **Covers:** The tool that assigns functions to the pins of the 40-pin header.
- **Terms found:** none found
- **Cited by:** [Computer](../hardware/computer.md)

### nvidia-jetson-gpio-source

- **What:** [Jetson.GPIO - Linux for Tegra](https://github.com/NVIDIA/jetson-gpio), published by NVIDIA
- **Edition read:** tag v2.0.17, the version on the robot's computer, and master at d46fefb, read on 2026-12-29
- **Covers:** Python library for the pins of the 40-pin header; the maker's button and light programs import it. Its table of the Jetson Nano's pins gives the same pin numbers in both editions.
- **Terms found:** MIT
- **Describes:** Jetson.GPIO ([Operating system](../software/operating-system.md#packages-worth-knowing))

<details>
<summary>Cited by 7 pages</summary>

- [Display, buzzer, lights, buttons and gamepad from a program](../api/using-display-and-controls.md)
- [Computer](../hardware/computer.md)
- [Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md)
- [Expansion board](../hardware/expansion-board.md)
- [Maker's shared libraries](../rebuild/maker-libraries.md)
- [Small devices](../rebuild/small-devices-integration.md)
- [Operating system](../software/operating-system.md)

</details>

### nvidia-jetson-header-drive-strength-thread

- **What:** [Regarding Jetson nano GPIO drive strength & level translator (forum topic)](https://forums.developer.nvidia.com/t/regarding-jetson-nano-gpio-drive-strength-level-translator/157701), published by NVIDIA developer forum
- **Edition read:** topic 157701, read on 2026-12-29
- **Covers:** How little current a signal pin of the 40-pin header can supply on NVIDIA's own carrier board.
- **Terms found:** forum terms, not read
- **How this spec uses it:** restated
- **Cited by:** [Computer](../hardware/computer.md)

### nvidia-jetson-linux-developer-guide

- **What:** [NVIDIA Jetson Linux Developer Guide (32.7.6)](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/index.html), published by NVIDIA
- **Edition read:** PR-06076-R32, R32.7.6, read on 2026-12-29
- **Covers:** Boot, kernel, power, writing the storage and hardware set-up for the release. Four of its topics have entries of their own.
- **Terms found:** "All rights reserved. Subject to change"
- **Describes:** Start-up code of the computer ([Storage and boot](../software/storage-and-boot.md)); Operating system of the computer ([Operating system](../software/operating-system.md#at-a-glance)); nvidia-l4t-kernel ([Operating system](../software/operating-system.md#packages-worth-knowing)); nvidia-l4t-kernel-headers ([Operating system](../software/operating-system.md#packages-worth-knowing))

<details>
<summary>Cited by 7 pages</summary>

- [Computer](../hardware/computer.md)
- [The maker's material](maker-material.md)
- [System overview](system-overview.md)
- [Operating system](../software/operating-system.md)
- [Software stack](../software/software-stack.md)
- [Start-up](../software/startup.md)
- [Storage and boot](../software/storage-and-boot.md)

</details>

### nvidia-jetson-linux-r3275-package

- **What:** [Jetson Linux R32.7.5: driver package and sample root file system](https://developer.nvidia.com/embedded/linux-tegra-r3275), published by NVIDIA
- **Edition read:** R32.7.5, package version 32.7.5-20240611161210; Jetson-210_Linux_R32.7.5_aarch64.tbz2, sha256 e9e532f90d3168d2af0fbe3ce56e37c2f079845c6e1b7ebffbf497008bc5a6e6; Tegra_Linux_Sample-Root-Filesystem_R32.7.5_aarch64.tbz2, sha256 c0c25188be529b8e12ce33cda573451d8f63d580810f1e7dfe5406c1b088ca41, read on 2026-12-29
- **Covers:** The release whose kernel runs on the examined robot; its board settings, partition layouts, kernel file and device tree were read.
- **Terms found:** NVIDIA's software license agreement for Jetson; the files were opened and compared, nothing was copied
- **How this spec uses it:** restated
- **Cited by:** [Computer system image](../rebuild/computer-system-image.md); [Storage and boot](../software/storage-and-boot.md)

### nvidia-jetson-linux-release-notes

- **What:** [NVIDIA Jetson Linux Driver Package: 32.7.6 Release Notes](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/pdf/Jetson_Linux_Release_Notes_R32.7.6_GA.pdf), published by NVIDIA
- **Edition read:** RN_05071-R32, R32.7.6, 2024-11-21, read on 2026-12-29
- **Covers:** Supported modules, kernel version, fixed and known issues of the release.
- **Terms found:** "Subject to Change"
- **Describes:** Linux kernel of the computer ([Operating system](../software/operating-system.md#at-a-glance)); Operating system of the computer ([Operating system](../software/operating-system.md#at-a-glance)); nvidia-l4t-core ([Operating system](../software/operating-system.md#packages-worth-knowing))
- **Cited by:** [System overview](system-overview.md); [Operating system](../software/operating-system.md); [Software stack](../software/software-stack.md)

### nvidia-jetson-linux-release-page

- **What:** [Jetson Linux R32.7.6](https://developer.nvidia.com/embedded/linux-tegra-r3276), published by NVIDIA
- **Edition read:** R32.7.6, read on 2026-12-29
- **Covers:** Downloads, kernel source and documents of NVIDIA's system release on the computer; says that it is the last release of its line.
- **Terms found:** Page links a "Software License Agreement"; none found for the page itself
- **Describes:** nvidia-l4t-kernel ([Operating system](../software/operating-system.md#packages-worth-knowing)); nvidia-l4t-core ([Operating system](../software/operating-system.md#packages-worth-knowing))
- **Cited by:** [Accounts and security](../software/accounts-and-security.md); [Operating system](../software/operating-system.md)

### nvidia-jetson-nano-board-ids-thread

- **What:** [How to determine which Nano?](https://forums.developer.nvidia.com/t/how-to-determine-which-nano/122822), published by NVIDIA developer forum
- **Edition read:** 2020, read on 2026-12-29
- **Covers:** An example of the identity entries that a complete NVIDIA kit shows, to compare with the robot's.
- **Terms found:** none found

### nvidia-jetson-nano-bring-up-guide

- **What:** [Jetson Nano Adaptation and Bring-Up](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/adaptation_and_bringup_nano.html), published by NVIDIA
- **Edition read:** R32.7.6, read on 2026-12-29
- **Covers:** Part numbers of module and carrier board, and how the software is fitted to a carrier that is not NVIDIA's.
- **Terms found:** none found
- **Describes:** Start-up code of the computer ([Storage and boot](../software/storage-and-boot.md))
- **Cited by:** [Software stack](../software/software-stack.md); [Storage and boot](../software/storage-and-boot.md)

### nvidia-jetson-nano-developer-kit-user-guide

- **What:** [Jetson Nano Developer Kit User Guide](https://developer.download.nvidia.com/embedded/L4T/r32-3-1_Release_v1.0/Jetson_Nano_Developer_Kit_User_Guide.pdf), published by NVIDIA
- **Edition read:** DA_09402_003, 2019-12-17, read on 2026-12-29
- **Covers:** Connectors, power options, header signals and recovery pins of NVIDIA's own kit. For comparison: the robot's carrier board has not been identified and may not be NVIDIA's.
- **Terms found:** "All rights reserved"; provided "AS IS"
- **Describes:** Carrier board under the computer module ([Computer](../hardware/computer.md#at-a-glance))

<details>
<summary>Cited by 12 pages</summary>

- [Buses and registers](../hardware/buses-and-registers.md)
- [Components](../hardware/components.md)
- [Supply of the computer](../hardware/computer-supply.md)
- [Computer](../hardware/computer.md)
- [Power](../hardware/power.md)
- [Wiring](../hardware/wiring.md)
- [Hazards](hazards.md)
- [Quick start](quick-start.md)
- [Bill of materials](../rebuild/bill-of-materials.md)
- [From parts to a walking robot](../rebuild/commissioning.md)
- [Wiring harness: current limits](../rebuild/wiring-harness-current-limits.md)
- [Wiring harness](../rebuild/wiring-harness.md)

</details>

### nvidia-jetson-nano-document-links

- **What:** [Jetson Nano Hardware Design Documentation](https://forums.developer.nvidia.com/t/jetson-nano-hardware-design-documentation/76329), published by NVIDIA (developer forum, NVIDIA staff post)
- **Edition read:** 2019-06-13, read on 2026-12-29
- **Covers:** A post by NVIDIA's staff with the links to the module's data sheet, design guides, 3-D models, pin tables and reference schematics. Most of the links need a login.
- **Terms found:** none found

### nvidia-jetson-nano-eeprom-thread

- **What:** [Need clarification about EEPROM on Jetson Nano](https://forums.developer.nvidia.com/t/need-clarification-about-eeprom-on-jetson-nano/163780), published by NVIDIA developer forum
- **Edition read:** undated, read on 2026-12-29
- **Covers:** At which bus addresses the module and NVIDIA's carrier board keep their identity.
- **Terms found:** none found
- **Describes:** Small memory (EEPROM) that holds the module's part number and its network addresses. ([Computer](../hardware/computer.md#chips-of-the-module))
- **Cited by:** [Computer](../hardware/computer.md)

### nvidia-jetson-nano-ethernet-chip-thread

- **What:** [Ethernet Phy for Jetson Nano](https://forums.developer.nvidia.com/t/ethernet-phy-for-jetson-nano/121832), published by NVIDIA developer forum
- **Edition read:** May 2020, read on 2026-12-29
- **Covers:** A user's reading of NVIDIA's design documents that names the module's network chip as RTL8119I-CG. The chip on this robot is not confirmed.
- **Terms found:** none found
- **Describes:** computer-module-ethernet ([Computer](../hardware/computer.md#chips-of-the-module))
- **Cited by:** [Computer](../hardware/computer.md)

### nvidia-jetson-nano-fan-thread

- **What:** [Jetson nano devtree for fan temp control (forum topic)](https://forums.developer.nvidia.com/t/jeston-nano-devtree-for-fan-temp-control/144363), published by NVIDIA developer forum
- **Edition read:** July 2020, read on 2026-12-29
- **Covers:** NVIDIA staff name the file that holds the fan's steps.
- **Terms found:** forum terms, not read
- **How this spec uses it:** restated
- **Describes:** Cooling fan of the computer ([Computer](../hardware/computer.md#at-a-glance))
- **Cited by:** [Components](../hardware/components.md); [Computer](../hardware/computer.md)

### nvidia-jetson-nano-module-data-sheet

- **What:** [NVIDIA Jetson Nano System-on-Module: Maxwell GPU + ARM Cortex-A57 + 4GB LPDDR4 + 16GB eMMC (Data Sheet)](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf), published by NVIDIA
- **Edition read:** DA-09366-001, v1.1, May 2022, read on 2026-12-29
- **Covers:** The module's processor, memory, storage, power input, connector pins, network and size. A reseller's copy (OpenZeka), because NVIDIA's own link needs a login; a v1.2 is said to exist.
- **Terms found:** "Copyright 2014 - 2022 NVIDIA Corporation. All rights reserved"
- **Describes:** Computer module ([Computer](../hardware/computer.md#at-a-glance)); Tegra X1 (T210, chip identity 0x21) ([Computer](../hardware/computer.md#chips-of-the-module)); computer-module-memory ([Computer](../hardware/computer.md#chips-of-the-module)); Built-in storage (eMMC) of 14.7 GiB. It holds a second set of system partitions; the robot does not run from it. ([Computer](../hardware/computer.md#chips-of-the-module)); computer-module-ethernet ([Computer](../hardware/computer.md#chips-of-the-module))

<details>
<summary>Cited by 16 pages</summary>

- [Buses and registers](../hardware/buses-and-registers.md)
- [Components](../hardware/components.md)
- [Supply of the computer](../hardware/computer-supply.md)
- [Computer](../hardware/computer.md)
- [Expansion board](../hardware/expansion-board.md)
- [Mechanical](../hardware/mechanical.md)
- [Power](../hardware/power.md)
- [Wiring](../hardware/wiring.md)
- [Hazards](hazards.md)
- [The maker's material](maker-material.md)
- [Quick start](quick-start.md)
- [System overview](system-overview.md)
- [Bill of materials](../rebuild/bill-of-materials.md)
- [From parts to a walking robot](../rebuild/commissioning.md)
- [Wiring harness: current limits](../rebuild/wiring-harness-current-limits.md)
- [Wiring harness](../rebuild/wiring-harness.md)

</details>

### nvidia-jetson-nano-power-guide

- **What:** [Power Management for Jetson Nano and Jetson TX1 Devices](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/power_management_nano.html), published by NVIDIA
- **Edition read:** R32.7.6, read on 2026-12-29
- **Covers:** Power modes, clocks, fan, temperature limits and the reading of the power monitor.
- **Terms found:** none found
- **Describes:** Cooling fan of the computer ([Computer](../hardware/computer.md#at-a-glance)); INA3221 ([Computer](../hardware/computer.md#chips-of-the-module)); Computer temperature, AO-therm ([Sensors](../hardware/sensors.md#where-each-one-sits)); Computer temperature, CPU-therm ([Sensors](../hardware/sensors.md#where-each-one-sits)); Computer temperature, GPU-therm ([Sensors](../hardware/sensors.md#where-each-one-sits)); Computer temperature, PLL-therm ([Sensors](../hardware/sensors.md#where-each-one-sits)); Computer temperature, PMIC-Die ([Sensors](../hardware/sensors.md#where-each-one-sits)); Computer power monitor ([Sensors](../hardware/sensors.md#where-each-one-sits)); Computer fan speed ([Sensors](../hardware/sensors.md#where-each-one-sits))
- **Cited by:** [Components](../hardware/components.md); [Computer](../hardware/computer.md); [Sensors](../hardware/sensors.md); [Operating system](../software/operating-system.md)

### nvidia-jetson-product-lifecycle

- **What:** [Jetson Product Lifecycle](https://developer.nvidia.com/embedded/lifecycle), published by NVIDIA
- **Edition read:** undated, read on 2026-12-29
- **Covers:** How long NVIDIA offers each module, and which kits have ended.
- **Terms found:** none found
- **Describes:** Computer module ([Computer](../hardware/computer.md#at-a-glance))
- **Cited by:** [Components](../hardware/components.md); [Computer](../hardware/computer.md); [System overview](system-overview.md); [Accounts and security](../software/accounts-and-security.md)

### nvidia-jetson-uart-level-thread

- **What:** [Is UART1_RXD (Pin 10) 5V-tolerant? (forum topic)](https://forums.developer.nvidia.com/t/is-uart1-rxd-pin-10-5v-tolerant/187796), published by NVIDIA developer forum
- **Edition read:** August 2021, read on 2026-12-29
- **Covers:** The voltage of the header's serial pins on NVIDIA's Xavier NX carrier board, and the advice against 5 V. Another computer than the robot's.
- **Terms found:** forum terms, not read
- **How this spec uses it:** restated
- **Cited by:** [Computer](../hardware/computer.md)

### nvidia-l4t-r3276-packages

- **What:** [Jetson Linux R32.7.6: Debian packages for the T210 family](https://repo.download.nvidia.com/jetson/t210), published by NVIDIA
- **Edition read:** archive r32.7, package version 32.7.6-20241104234540, read on 2026-12-29
- **Covers:** What the packages nvidia-l4t-bootloader, -xusb-firmware, -initrd, -init, -kernel and -oem-config do when they are installed, which computer modules their start-up code is for, and which services they enable.
- **Terms found:** NVIDIA's software license agreement for Jetson; the packages were opened and their installation scripts read, nothing was copied
- **How this spec uses it:** restated
- **Cited by:** [Computer system image](../rebuild/computer-system-image.md); [Computer system services and files](../rebuild/computer-system-services-and-files.md); [Systemd services](../software/systemd-services.md)

### nvidia-tegra-x1-white-paper

- **What:** [NVIDIA Tegra X1: NVIDIA's New Mobile Superchip (Whitepaper)](https://images.nvidia.com/content/pdf/tegra/Tegra-X1-whitepaper-v1.0.pdf), published by NVIDIA
- **Edition read:** V1.0, 2015, read on 2026-12-29
- **Covers:** An overview of the processor family. The Jetson Nano has a reduced version of it, so the module's data sheet comes first.
- **Terms found:** "All rights reserved"; provided "AS IS"
- **Describes:** Tegra X1 (T210, chip identity 0x21) ([Computer](../hardware/computer.md#chips-of-the-module))
- **Cited by:** [Computer](../hardware/computer.md)

### nvidia-tensorrt-documentation

- **What:** [NVIDIA TensorRT Documentation](https://docs.nvidia.com/deeplearning/tensorrt/latest/index.html), published by NVIDIA
- **Edition read:** latest edition, read on 2026-12-29
- **Covers:** The format of the maker's .engine model files, which work only with a matching version and graphics processor. The version they were made with is not known.
- **Terms found:** none read
- **Describes:** tensorrt ([Operating system](../software/operating-system.md#reference))
- **Cited by:** [Operating system](../software/operating-system.md)

### oe4t-linux-tegra-source

- **What:** [OE4T/linux-tegra-4.9: NVIDIA's kernel and device tree sources for L4T R32.7.6](https://github.com/OE4T/linux-tegra-4.9/tree/6944a5ce1dae5947ff24ada6b6592d9e3062d38c/nvidia/platform/t210/porg/kernel-dts), published by OE4T community, from NVIDIA's sources
- **Edition read:** branch oe4t-patches-l4t-r32.7.6, commit 6944a5c, 2025-11-05, read on 2026-12-29
- **Covers:** What NVIDIA's own set-up for a Jetson Nano says about the fan, the header's pins, camera sockets, card slots and keys. Not read back from the robot.
- **Terms found:** GPL-2.0 in the headers of the files read
- **How this spec uses it:** restated
- **Describes:** Cooling fan of the computer ([Computer](../hardware/computer.md#at-a-glance)); Linux kernel of the computer ([Operating system](../software/operating-system.md#at-a-glance))
- **Cited by:** [Components](../hardware/components.md); [Computer](../hardware/computer.md); [Small devices](../rebuild/small-devices-integration.md); [Operating system](../software/operating-system.md); [Software stack](../software/software-stack.md)

### olikraus-u8g2-source

- **What:** [olikraus/u8g2: library for monochrome displays, version 2](https://github.com/olikraus/u8g2), published by GitHub user olikraus
- **Edition read:** branch master; the edition inside the firmware is not known, read on 2026-12-29
- **Covers:** The display library and the font that the control board's firmware file uses.
- **Terms found:** BSD 2-clause for the library; each font has its own terms
- **How this spec uses it:** restated
- **Describes:** Firmware of the control board ([The control board's firmware](../software/control-board-firmware.md))

<details>
<summary>Cited by 6 pages</summary>

- [Components](../hardware/components.md)
- [Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md)
- [Control board firmware design](../rebuild/control-board-firmware-design.md)
- [Control board firmware: sensor, display and controls](../rebuild/control-board-firmware-devices.md)
- [The control board's firmware](../software/control-board-firmware.md)
- [Software stack](../software/software-stack.md)

</details>

### onnxruntime-documentation

- **What:** [ONNX Runtime](https://onnxruntime.ai/docs/), published by Microsoft
- **Edition read:** undated, read on 2026-12-29
- **Covers:** The library that runs the hand detection models.
- **Terms found:** MIT (source repository)
- **Describes:** onnxruntime ([Software stack](../software/software-stack.md#packages-in-the-container-worth-knowing))
- **Cited by:** [Software stack](../software/software-stack.md)

### onsemi-bat54s-data-sheet

- **What:** [BAT54SL - Dual Series Schottky Barrier Diodes](https://www.onsemi.com/download/data-sheet/pdf/bat54slt1-d.pdf), published by onsemi
- **Edition read:** BAT54SLT1/D, Rev 18, read on 2026-12-29
- **Covers:** Ratings and pins of the diode pair on the servo bus line. A generic part; this is one manufacturer's version.
- **Terms found:** none found on the pages read
- **Describes:** BAT54S ([Control board](../hardware/control-board.md#chips))
- **Cited by:** [Control board](../hardware/control-board.md)

### opencv-contrib-python-package-record

- **What:** [opencv-contrib-python, version 4.12.0.88 (Python Package Index)](https://pypi.org/project/opencv-contrib-python/), published by Python Package Index
- **Edition read:** version 4.12.0.88, read on 2026-12-29
- **Covers:** Which NumPy versions the copy of OpenCV in the container asks for.
- **Terms found:** Apache 2.0, by the record
- **How this spec uses it:** restated
- **Describes:** opencv-contrib-python ([Software stack](../software/software-stack.md#packages-in-the-container-worth-knowing))
- **Cited by:** [The container](../software/container.md); [Software stack](../software/software-stack.md)

### opencv-source

- **What:** [opencv/opencv, tag 4.9.0](https://github.com/opencv/opencv/tree/4.9.0), published by OpenCV
- **Edition read:** tag 4.9.0, read on 2026-12-29
- **Covers:** The computer vision library of the camera programs.
- **Terms found:** Apache-2.0
- **Describes:** libopencv ([Operating system](../software/operating-system.md#reference)); libopencv-dev, libpcl-dev and libvtk9-dev ([Software stack](../software/software-stack.md#every-listed-package-of-the-container)); opencv-contrib-python ([Software stack](../software/software-stack.md#packages-in-the-container-worth-knowing))
- **Cited by:** [Known problems](known-problems.md); [Camera calibrations](../rebuild/camera-calibrations.md); [Example programs: camera pictures](../rebuild/example-programs-camera-pictures.md); [Operating system](../software/operating-system.md); [Software stack](../software/software-stack.md)

### openrouter-api-documentation

- **What:** [OpenRouter API Quickstart: API Key, Base URL & First Request](https://openrouter.ai/docs/quickstart), published by OpenRouter
- **Edition read:** undated, read on 2026-12-29
- **Covers:** The outside service whose address the maker's large-model settings hold for picture understanding.
- **Terms found:** none found

### orbbec-sdk-ros2-source

- **What:** [orbbec/OrbbecSDK_ROS2 (main branch)](https://github.com/orbbec/OrbbecSDK_ROS2/tree/main), published by Orbbec
- **Edition read:** branch main, read on 2026-12-29
- **Covers:** Where a USB rules file in the maker's workspace comes from. It is not the driver of the robot's camera. The robot also holds the whole driver, unused, equal to commit 4fdd46c of 2024-06-13 but for one settings file.
- **Terms found:** Apache-2.0
- **Describes:** libOrbbecSDK.so.1.10.8 ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); orbbec_camera ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package)); orbbec_camera_msgs ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package)); orbbec_description ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package))
- **Cited by:** [Software without source](../rebuild/software-without-source.md); [Third-party software](../rebuild/third-party-software.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### origincar-x5-source

- **What:** [HUAT-IAE-OriginCar/OriginCar_X5](https://github.com/HUAT-IAE-OriginCar/OriginCar_X5), published by HUAT-IAE-OriginCar, a university racing team
- **Edition read:** branch master, commit 8c2f0d9, 2025-08-02, read on 2026-12-29
- **Covers:** The only public copy found of the depth camera's driver 0.2.11 as source, without the camera library. Folder src/deptrum-ros-driver-aurora930-0.2.11.
- **Terms found:** none found; the camera driver in it says all rights reserved
- **Cited by:** [Third-party software](../rebuild/third-party-software.md)

### osrf-ros-humble-dockerfile

- **What:** [Dockerfile for ros:humble-ros-base (Ubuntu Jammy)](https://github.com/osrf/docker_images/blob/20e3ba685bb353a3c00be9ba01c1b7a6823c9472/ros/humble/ubuntu/jammy/ros-base/Dockerfile), published by Open Source Robotics Foundation
- **Edition read:** commit 20e3ba6, read on 2026-12-29
- **Covers:** What the official ros:humble image is built from, for comparison with the maker's.
- **Terms found:** Repository license: Apache-2.0

### osrf-ros-humble-dockerfile-2024

- **What:** [Recipes of the official ros:humble images at commit 27cc0b6 (folder ros/humble/ubuntu/jammy)](https://github.com/osrf/docker_images/tree/27cc0b68263bbbb10bb58dd814efc0a6b0a01ec7/ros/humble/ubuntu/jammy), published by Open Source Robotics Foundation
- **Edition read:** commit 27cc0b6, 2023-12-19, read on 2026-12-29
- **Covers:** The recipe in force in February 2024, when the image under the robot's container was built.
- **Terms found:** Repository license: Apache-2.0
- **How this spec uses it:** restated
- **Describes:** Docker container `rospider` ([The container](../software/container.md))
- **Cited by:** [The container](../software/container.md); [Software stack](../software/software-stack.md)

### pci-id-database

- **What:** [The PCI ID Repository (pci.ids)](https://pci-ids.ucw.cz/v2.2/pci.ids), published by PCI ID Project
- **Edition read:** 2026-12-27, read on 2026-12-29
- **Covers:** Names for PCI vendor and device numbers; used to name the Wi-Fi and network chips from the numbers they report.
- **Terms found:** "version 2 or higher" of the GPL "or the 3-clause BSD License"
- **Describes:** computer-module-ethernet ([Computer](../hardware/computer.md#chips-of-the-module)); RTL8822CE ([Computer](../hardware/computer.md#chips-of-the-carrier-board-and-the-radio))
- **Cited by:** [Computer](../hardware/computer.md)

### pinto0309-hand-gesture-source

- **What:** [PINTO0309/hand-gesture-recognition-using-onnx](https://github.com/PINTO0309/hand-gesture-recognition-using-onnx), published by GitHub user PINTO0309
- **Edition read:** branch main, read on 2026-12-29
- **Covers:** Where the phone app's hand detection code and models come from; compared file by file.
- **Terms found:** Apache-2.0
- **Describes:** palm_detection_full_inf_post_192x192.onnx and hand_landmark_sparse_Nx3x224x224.onnx ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source))
- **Cited by:** [Python libraries](../api/python-libraries.md); [Known problems](known-problems.md); [Picture helpers of the examples](../rebuild/maker-libraries-picture-helpers.md); [Software without source](../rebuild/software-without-source.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### pyserial-documentation

- **What:** [pySerial 3.5 documentation](https://pyserial.readthedocs.io/en/latest/), published by pySerial
- **Edition read:** 3.5, read on 2026-12-29
- **Covers:** The Python serial port library under the control board's driver.
- **Terms found:** none read
- **Describes:** pyserial ([Operating system](../software/operating-system.md#packages-worth-knowing)); pyserial ([Software stack](../software/software-stack.md#packages-in-the-container-worth-knowing))
- **Cited by:** [Python libraries](../api/python-libraries.md); [Board driver library](../rebuild/board-driver-library.md); [Operating system](../software/operating-system.md); [Software stack](../software/software-stack.md)

### pyserial-source

- **What:** [pyserial/pyserial, tag v3.5](https://github.com/pyserial/pyserial/tree/v3.5), published by pySerial
- **Edition read:** tag v3.5, the version in the container, read on 2026-12-29
- **Covers:** What the port object does with RTS and DTR when it opens a port, and what a read does when the device is gone.
- **Terms found:** BSD-3-Clause
- **How this spec uses it:** restated
- **Cited by:** [Board driver library](../rebuild/board-driver-library.md); [Board driver program](../rebuild/board-driver-program.md)

### pytorch-documentation

- **What:** [PyTorch 2.2 documentation](https://docs.pytorch.org/docs/2.2/), published by PyTorch Foundation
- **Edition read:** 2.2, read on 2026-12-29
- **Covers:** The neural-network library under the detection and tracking programs.
- **Terms found:** none read
- **Describes:** torch and torchvision ([Software stack](../software/software-stack.md#packages-in-the-container-worth-knowing))
- **Cited by:** [Software stack](../software/software-stack.md)

### qst-qmi8658a-data-sheet

- **What:** [QMI8658A Datasheet: Low Noise, Wide Bandwidth 6D Inertial Measurement Unit with Motion Co-Processor](https://www.qstcorp.com/upload/pdf/202512/13-52-25%20QMI8658A%20Datasheet%20Rev%20D.pdf), published by QST Corporation
- **Edition read:** 13-52-25, Rev D, read on 2026-12-29
- **Covers:** Ranges, noise, registers, output rates and addressing of the IMU. The schematic says only QMI8658, so the A version is not confirmed.
- **Terms found:** Each page forbids distribution or reproduction "without prior written permission of QST"; link to it, do not copy it
- **Describes:** QMI8658 ([Control board](../hardware/control-board.md#chips)); IMU (inertial sensor) ([IMU](../hardware/imu.md#at-a-glance))

<details>
<summary>Cited by 10 pages</summary>

- [Buses and registers](../hardware/buses-and-registers.md)
- [Control board](../hardware/control-board.md)
- [IMU](../hardware/imu.md)
- [Mechanical](../hardware/mechanical.md)
- [Sensors](../hardware/sensors.md)
- [The maker's material](maker-material.md)
- [Control board circuit](../rebuild/control-board-circuit.md)
- [Control board firmware design](../rebuild/control-board-firmware-design.md)
- [Control board firmware: sensor, display and controls](../rebuild/control-board-firmware-devices.md)
- [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

</details>

### qt-qtbase-source

- **What:** [qt/qtbase, tag v5.15.3-lts-lgpl](https://github.com/qt/qtbase/tree/v5.15.3-lts-lgpl), published by The Qt Company
- **Edition read:** tag v5.15.3-lts-lgpl, read on 2026-12-29
- **Covers:** The library under the windows of the maker's desktop tools: how it writes settings files, what a number field lets a person type, and which table row is current after one was removed.
- **Terms found:** LGPL-3.0, GPL-2.0, GPL-3.0 or a commercial license, by the heads of the files
- **How this spec uses it:** restated
- **Cited by:** [Desktop tools: servo tool](../rebuild/desktop-tools-servo-tool.md); [Desktop tools](../rebuild/desktop-tools.md); [File formats](../rebuild/file-formats.md)

### rbonghi-jetson-stats-source

- **What:** [rbonghi/jetson_stats, tag 4.2.7](https://github.com/rbonghi/jetson_stats/tree/4.2.7), published by Raffaello Bonghi
- **Edition read:** tag 4.2.7, the version on the robot's computer, read on 2026-12-29
- **Covers:** The monitor program jtop and its service, and when that service sets the fan.
- **Terms found:** AGPL-3.0
- **How this spec uses it:** restated
- **Describes:** jtop (jetson-stats) ([Operating system](../software/operating-system.md#at-a-glance))
- **Cited by:** [Operating system](../software/operating-system.md); [Software stack](../software/software-stack.md)

### richtek-rt8289-data-sheet

- **What:** [RT8289 - 5A, 32V, 500kHz Step-Down Converter](https://datasheet.lcsc.com/datasheet/pdf/c3455a27dfb24f219663e32814420378.pdf), published by Richtek
- **Edition read:** DS8289-02, revision 02, read on 2026-12-29
- **Covers:** Pins, limits and component choice of the regulator for the board's own 5 V supply. A distributor's copy (LCSC), because the manufacturer's file did not open.
- **Terms found:** none found
- **Describes:** RT8289GSP ([Control board](../hardware/control-board.md#chips))
- **Cited by:** [Control board](../hardware/control-board.md); [Power](../hardware/power.md); [From parts to a walking robot](../rebuild/commissioning.md); [Control board circuit](../rebuild/control-board-circuit.md); [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

### richtek-rt9013-data-sheet

- **What:** [RT9013 - 500mA, Low Dropout, Low Noise Ultra-Fast Without Bypass Capacitor CMOS LDO Regulator](https://datasheet.lcsc.com/datasheet/pdf/3e4c0e97f96a4457b99f132edf047652.pdf), published by Richtek
- **Edition read:** DS9013-10, revision 10, April 2011, read on 2026-12-29
- **Covers:** Pins, limits and ordering codes of the 3.3 V regulator. A distributor's copy (LCSC), because the manufacturer's file did not open.
- **Terms found:** none found
- **Describes:** RT9013-33GB ([Control board](../hardware/control-board.md#chips))
- **Cited by:** [Control board](../hardware/control-board.md); [Power](../hardware/power.md); [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

### robotwebtools-rosbridge-protocol

- **What:** [ROSBRIDGE_PROTOCOL.md](https://github.com/RobotWebTools/rosbridge_suite/blob/humble/ROSBRIDGE_PROTOCOL.md), published by Robot Web Tools
- **Edition read:** branch humble, read on 2026-12-29
- **Covers:** The JSON messages that a program sends to the rosbridge server.
- **Terms found:** BSD-3-Clause (repository license)
- **Describes:** rosbridge ([Software stack](../software/software-stack.md#every-software-part)); ros-humble-rosbridge-suite ([Software stack](../software/software-stack.md#every-listed-package-of-the-container))
- **Cited by:** [Network services](../api/network-services.md); [ROS 2 message types](../api/ros2-message-types.md); [Software stack](../software/software-stack.md)

### robotwebtools-rosbridge-source

- **What:** [RobotWebTools/rosbridge_suite, tag 2.0.1](https://github.com/RobotWebTools/rosbridge_suite), published by Robot Web Tools
- **Edition read:** tag 2.0.1, commit 8949787, 2025-05-19, read on 2026-12-29
- **Covers:** The server that offers topics and services to other programs as JSON over a WebSocket. The robot has this version.
- **Terms found:** BSD-3-Clause
- **Describes:** rosbridge ([Software stack](../software/software-stack.md#every-software-part)); ros-humble-rosbridge-suite ([Software stack](../software/software-stack.md#every-listed-package-of-the-container))

<details>
<summary>Cited by 8 pages</summary>

- [Network services](../api/network-services.md)
- [ROS 2 launch files](../api/ros2-launch-files.md)
- [ROS 2 nodes](../api/ros2-nodes.md)
- [ROS 2 parameters](../api/ros2-parameters.md)
- [ROS 2 services and actions](../api/ros2-services.md)
- [ROS 2 topics](../api/ros2-topics.md)
- [ROS 2 set-up: delivery settings](../rebuild/ros-setup-delivery.md)
- [Software stack](../software/software-stack.md)

</details>

### robotwebtools-web-video-server-source

- **What:** [RobotWebTools/web_video_server](https://github.com/RobotWebTools/web_video_server/tree/c23b9078b614abdde9270ddd5d9f13c1fc4ad172), published by Robot Web Tools
- **Edition read:** commit c23b907, 2022-09-22 (1.0.0), read on 2026-12-29
- **Covers:** The server that shows image topics in a browser, and the parameters of its addresses. The robot's copy is this commit, unchanged; newer versions differ.
- **Terms found:** BSD-3-Clause
- **Describes:** Workspaces with other people's ROS packages ([The maker's ROS 2 workspace](../software/ros2-workspace.md)); web_video_server ([The maker's ROS 2 workspace](../software/ros2-workspace.md#third-party-packages-built-from-source))

<details>
<summary>Cited by 6 pages</summary>

- [Network services](../api/network-services.md)
- [ROS 2 launch files](../api/ros2-launch-files.md)
- [ROS 2 nodes](../api/ros2-nodes.md)
- [Third-party software](../rebuild/third-party-software.md)
- [The maker's ROS 2 workspace](../software/ros2-workspace.md)
- [Software stack](../software/software-stack.md)

</details>

### romkatv-powerlevel10k-source

- **What:** [romkatv/powerlevel10k](https://github.com/romkatv/powerlevel10k/tree/0cc19ac2ede35fd8accff590fa71df580dc7e109), published by GitHub user romkatv
- **Edition read:** commit 0cc19ac, 2024-02-23, read on 2026-12-29
- **Covers:** The look of the prompt in the container's shell.
- **Terms found:** MIT
- **Cited by:** [Third-party software: editor, picture marking, ROS 1](../rebuild/third-party-software-tools.md)

### ros-diagnostic-updater-source

- **What:** [ros/diagnostics, tag 4.0.6, folder diagnostic_updater](https://github.com/ros/diagnostics/tree/4.0.6/diagnostic_updater), published by ROS project
- **Edition read:** tag 4.0.6, commit 08dc9bc, 2025-05-26, read on 2026-12-29
- **Covers:** The library with which a node reports on /diagnostics, and its parameter for the time between two reports.
- **Terms found:** BSD-3-Clause, by package.xml
- **How this spec uses it:** restated
- **Cited by:** [ROS 2 parameters](../api/ros2-parameters.md); [Sensor interfaces](../api/sensor-interfaces.md)

### ros-filters-source

- **What:** [ros/filters, tag 2.1.0](https://github.com/ros/filters/tree/2.1.0), published by ROS project
- **Edition read:** tag 2.1.0, commit bbb45fd, 2021-07-14, read on 2026-12-29
- **Covers:** The library that loads a chain of filters from parameters; the lidar's scan filter is set up through it.
- **Terms found:** BSD, by package.xml
- **How this spec uses it:** restated
- **Cited by:** [ROS 2 parameters](../api/ros2-parameters.md); [Lidar](../hardware/lidar.md); [Settings and calibration](../rebuild/settings-and-calibration.md)

### ros-image-pipeline-source

- **What:** [ros-perception/image_pipeline, folder camera_calibration (humble branch)](https://github.com/ros-perception/image_pipeline/tree/humble/camera_calibration), published by ROS Perception
- **Edition read:** branch humble, version 3.0.9, read on 2026-12-29
- **Covers:** The program that measures a camera's lens with a printed chessboard.
- **Terms found:** BSD (package.xml)
- **How this spec uses it:** restated
- **Cited by:** [Camera calibrations](../rebuild/camera-calibrations.md)

### ros-joint-state-publisher-source

- **What:** [ros/joint_state_publisher, tag 2.4.0](https://github.com/ros/joint_state_publisher/tree/2.4.0), published by ROS project
- **Edition read:** tag 2.4.0, commit bbcac1e, 2023-08-04, read on 2026-12-29
- **Covers:** The program that joins joint positions into the topic /joint_states: its parameters and their defaults.
- **Terms found:** BSD, by package.xml
- **How this spec uses it:** restated

<details>
<summary>Cited by 6 pages</summary>

- [ROS 2 parameters](../api/ros2-parameters.md)
- [Sensor interfaces](../api/sensor-interfaces.md)
- [Launch tree: views on a screen](../rebuild/launch-tree-views.md)
- [Launch tree](../rebuild/launch-tree.md)
- [Robot description](../rebuild/robot-description.md)
- [ROS 2 set-up: delivery settings](../rebuild/ros-setup-delivery.md)

</details>

### ros-laser-filters-source

- **What:** [ros-perception/laser_filters (ros2 branch)](https://github.com/ros-perception/laser_filters/tree/ros2), published by ROS Perception
- **Edition read:** branch ros2, read on 2026-12-29
- **Covers:** The filters that the maker applies to lidar scans.
- **Terms found:** BSD-3-Clause
- **Describes:** ros-humble-robot-localization, ros-humble-laser-filters and ros-humble-imu-tools ([Software stack](../software/software-stack.md#every-listed-package-of-the-container))

<details>
<summary>Cited by 7 pages</summary>

- [ROS 2 nodes](../api/ros2-nodes.md)
- [ROS 2 parameters](../api/ros2-parameters.md)
- [Sensor interfaces](../api/sensor-interfaces.md)
- [Lidar](../hardware/lidar.md)
- [Lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md)
- [ROS 2 set-up: delivery settings](../rebuild/ros-setup-delivery.md)
- [Software stack](../software/software-stack.md)

</details>

### ros-rep-2000-standard

- **What:** [REP 2000: ROS 2 Releases and Target Platforms](https://github.com/ros-infrastructure/rep/blob/master/rep-2000.rst), published by ROS project
- **Edition read:** REP 2000, commit bd7ddd3, 2025-07-03, read on 2026-12-29
- **Covers:** Support dates and supported systems of each ROS 2 release.
- **Terms found:** "This document has been placed in the public domain."
- **Describes:** ROS 2 Humble ([The maker's ROS 2 workspace](../software/ros2-workspace.md)); ros-humble-ros-base ([Software stack](../software/software-stack.md#packages-in-the-container-worth-knowing))
- **Cited by:** [System overview](system-overview.md); [Accounts and security](../software/accounts-and-security.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md); [Software stack](../software/software-stack.md)

### ros-robot-state-publisher-source

- **What:** [ros/robot_state_publisher, tag 3.0.3](https://github.com/ros/robot_state_publisher/tree/3.0.3), published by ROS project
- **Edition read:** tag 3.0.3, commit 8b5af4f, 2024-01-24, read on 2026-12-29
- **Covers:** The program that turns the robot model and the joint positions into coordinate frames: its parameters and their defaults.
- **Terms found:** BSD, by package.xml
- **How this spec uses it:** restated
- **Cited by:** [ROS 2 parameters](../api/ros2-parameters.md); [Sensor interfaces](../api/sensor-interfaces.md); [Robot description](../rebuild/robot-description.md); [ROS 2 set-up: delivery settings](../rebuild/ros-setup-delivery.md)

### ros-snapshot-repository-documentation

- **What:** [SnapshotRepository](http://wiki.ros.org/SnapshotRepository), published by ROS project
- **Edition read:** last edited 2021-04-07, read on 2026-12-29
- **Covers:** How to install ROS packages from a dated copy of the ROS archive, and how long the copies are promised to stay.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [ROS 2 set-up](../rebuild/ros-setup.md)

### ros-snapshots-humble-archive

- **What:** [Dated copies of the ROS 2 Humble package archive](http://snapshots.ros.org/humble/), published by Open Source Robotics Foundation
- **Edition read:** list as of 2026-12-29, 2022-05-23 to 2026-11-23, read on 2026-12-29
- **Covers:** The dated copies from which the container's ROS packages can still be installed; compared with the robot's list.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Cited by:** [Fill the container](../rebuild/commissioning-container.md); [ROS 2 set-up](../rebuild/ros-setup.md); [Third-party software](../rebuild/third-party-software.md); [Software stack](../software/software-stack.md)

### ros-usb-cam-source

- **What:** [ros-drivers/usb_cam, tag 0.8.1](https://github.com/ros-drivers/usb_cam/tree/0.8.1), published by ROS Drivers
- **Edition read:** tag 0.8.1, read on 2026-12-29
- **Covers:** The driver for an ordinary USB camera, an alternative to the depth camera.
- **Terms found:** BSD (package.xml)
- **Describes:** Color camera without depth (USB) ([Components](../hardware/components.md#parts-whose-origin-is-not-known)); Color camera without depth (USB) ([Sensors](../hardware/sensors.md#where-each-one-sits)); ros-humble-usb-cam and ros-humble-camera-calibration ([Software stack](../software/software-stack.md#every-listed-package-of-the-container))
- **Cited by:** [Components](../hardware/components.md); [Sensors](../hardware/sensors.md); [Settings and calibration](../rebuild/settings-and-calibration.md); [Software stack](../software/software-stack.md)

### ros-vision-opencv-source

- **What:** [ros-perception/vision_opencv (humble branch)](https://github.com/ros-perception/vision_opencv/tree/humble), published by ROS Perception
- **Edition read:** branch humble, read on 2026-12-29
- **Covers:** Holds cv_bridge, which converts between ROS pictures and OpenCV.
- **Terms found:** Apache License 2.0 and BSD (package.xml)

### ros2-control-humble-documentation

- **What:** [Welcome to the ros2_control documentation - Humble](https://control.ros.org/humble/index.html), published by ros2_control maintainers
- **Edition read:** Humble, December 2026, read on 2026-12-29
- **Covers:** The controller manager and standard controllers that the maker's MoveIt settings refer to.
- **Terms found:** Apache-2.0 (ros2_control repository)
- **Describes:** ros-humble-ros2-control and ros-humble-ros2-controllers ([Software stack](../software/software-stack.md#every-listed-package-of-the-container))
- **Cited by:** [Software stack](../software/software-stack.md)

### ros2-fast-dds-tutorial

- **What:** [FastDDS-Configuration.rst (Tutorials, Advanced)](https://github.com/ros2/ros2_documentation/blob/humble/source/Tutorials/Advanced/FastDDS-Configuration.rst), published by Open Robotics / ROS 2 project
- **Edition read:** branch humble, read on 2026-12-29
- **Covers:** How to change the message transport under ROS 2 Humble with settings files and variables.
- **Terms found:** CC-BY-4.0 (repository license)
- **Describes:** ros-humble-rmw-fastrtps-cpp ([Software stack](../software/software-stack.md#packages-in-the-container-worth-knowing))
- **Cited by:** [Known problems](known-problems.md); [Software stack](../software/software-stack.md)

### ros2-geometry2-source

- **What:** [ros2/geometry2, tag 0.25.6 (tf2)](https://github.com/ros2/geometry2/tree/0.25.6), published by ROS 2 project
- **Edition read:** tag 0.25.6, the version in the container, read on 2026-12-29
- **Covers:** The library for coordinate frames; which parent counts when a fixed frame is published twice.
- **Terms found:** BSD-3-Clause
- **How this spec uses it:** restated

<details>
<summary>Cited by 8 pages</summary>

- [ROS 2 nodes](../api/ros2-nodes.md)
- [ROS 2 parameters](../api/ros2-parameters.md)
- [ROS 2 topics](../api/ros2-topics.md)
- [Sensor interfaces](../api/sensor-interfaces.md)
- [Depth camera](../hardware/depth-camera.md)
- [Known problems](known-problems.md)
- [ROS 2 set-up: delivery settings](../rebuild/ros-setup-delivery.md)
- [ROS 2 set-up: processes and start order](../rebuild/ros-setup-processes.md)

</details>

### ros2-humble-documentation

- **What:** [ros2_documentation (humble branch)](https://github.com/ros2/ros2_documentation/tree/humble), published by Open Robotics / ROS 2 project
- **Edition read:** branch humble, read on 2026-12-29
- **Covers:** Concepts, tutorials and installation of ROS 2 Humble. This is the source text on GitHub; the finished pages are at docs.ros.org.
- **Terms found:** CC-BY-4.0 (GitHub license field)
- **Describes:** Docker container `rospider` ([The container](../software/container.md)); ROS 2 Humble ([The maker's ROS 2 workspace](../software/ros2-workspace.md)); ros-humble-ros-base ([Software stack](../software/software-stack.md#packages-in-the-container-worth-knowing))

<details>
<summary>Cited by 12 pages</summary>

- [ROS 2 basics on this robot](../api/ros2-basics.md)
- [ROS 2 launch files](../api/ros2-launch-files.md)
- [ROS 2 message types](../api/ros2-message-types.md)
- [ROS 2 parameters](../api/ros2-parameters.md)
- [ROS 2 services and actions](../api/ros2-services.md)
- [ROS 2 topics](../api/ros2-topics.md)
- [System overview](system-overview.md)
- [ROS 2 set-up: delivery settings](../rebuild/ros-setup-delivery.md)
- [Configuration](../software/configuration.md)
- [The container](../software/container.md)
- [The maker's ROS 2 workspace](../software/ros2-workspace.md)
- [Software stack](../software/software-stack.md)

</details>

### ros2-launch-ros-source

- **What:** [ros2/launch_ros (humble branch)](https://github.com/ros2/launch_ros/tree/humble), published by ROS 2 project
- **Edition read:** branch humble, read on 2026-12-29
- **Covers:** How launch files join name spaces, and how they load programs into a shared process.
- **Terms found:** Apache-2.0
- **How this spec uses it:** restated

<details>
<summary>Cited by 6 pages</summary>

- [Known problems](known-problems.md)
- [Launch tree](../rebuild/launch-tree.md)
- [Mapping and navigation set-up](../rebuild/mapping-and-navigation-setup.md)
- [Mapping and navigation: repairs and tests](../rebuild/mapping-and-navigation-tests.md)
- [Settings of programs started by hand](../rebuild/settings-and-calibration-programs-by-hand.md)
- [Settings and calibration](../rebuild/settings-and-calibration.md)

</details>

### ros2-launch-source

- **What:** [ros2/launch, tag 1.0.6](https://github.com/ros2/launch/tree/1.0.6), published by ROS 2 project
- **Edition read:** tag 1.0.6, the version in the container, read on 2026-12-29
- **Covers:** Where the start program puts its log files, what the output setting of a node means, and which texts a condition takes as true or false.
- **Terms found:** Apache-2.0
- **How this spec uses it:** restated

<details>
<summary>Cited by 6 pages</summary>

- [Known problems](known-problems.md)
- [App programs: package and launch files](../rebuild/app-programs-launch-files.md)
- [Launch tree](../rebuild/launch-tree.md)
- [Mapping and navigation set-up](../rebuild/mapping-and-navigation-setup.md)
- [Mapping and navigation: repairs and tests](../rebuild/mapping-and-navigation-tests.md)
- [ROS 2 set-up: processes and start order](../rebuild/ros-setup-processes.md)

</details>

### ros2-message-filters-source

- **What:** [ros2/message_filters, branch humble](https://github.com/ros2/message_filters/tree/humble), published by ROS 2 project
- **Edition read:** branch humble, read on 2026-12-29
- **Covers:** The library that joins pictures by time stamp; the default queue of its subscriptions (src/message_filters/__init__.py).
- **Terms found:** BSD (package file)
- **How this spec uses it:** restated
- **Cited by:** [Example programs: depth camera](../rebuild/example-programs-depth-and-detection.md)

### ros2-rcl-source

- **What:** [ros2/rcl (humble branch)](https://github.com/ros2/rcl/tree/humble), published by ROS 2 project
- **Edition read:** branch humble, read on 2026-12-29
- **Covers:** How ROS 2 reads a settings file, and that it refuses a list of mixed types; the delivery settings of /rosout.
- **Terms found:** Apache-2.0
- **How this spec uses it:** restated
- **Cited by:** [File formats](../rebuild/file-formats.md); [ROS 2 set-up: delivery settings](../rebuild/ros-setup-delivery.md)

### ros2-rclpy-source

- **What:** [ros2/rclpy, tag 3.3.13](https://github.com/ros2/rclpy/tree/3.3.13), published by ROS 2 project
- **Edition read:** tag 3.3.13, the version in the container, read on 2026-12-29
- **Covers:** The Python library under the maker's nodes; what an error in a service's program does to the node.
- **Terms found:** Apache-2.0
- **How this spec uses it:** restated

<details>
<summary>Cited by 35 pages</summary>

- [Control board serial protocol](../api/control-board-serial-protocol.md)
- [Control layers](../api/control-layers.md)
- [Manipulator](../api/manipulator.md)
- [ROS 2 message types](../api/ros2-message-types.md)
- [ROS 2 nodes](../api/ros2-nodes.md)
- [ROS 2 services and actions](../api/ros2-services.md)
- [ROS 2 topics](../api/ros2-topics.md)
- [Sensor interfaces](../api/sensor-interfaces.md)
- [Servo control](../api/servo-control.md)
- [Display, buzzer, lights, buttons and gamepad from a program](../api/using-display-and-controls.md)
- [Walking](../api/walking.md)
- [Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md)
- [Sensors](../hardware/sensors.md)
- [Servos](../hardware/servos.md)
- [Hazards](hazards.md)
- [Known problems](known-problems.md)
- [The maker's material](maker-material.md)
- [Open questions for the robot switched on](open-questions-robot-on.md)
- [Quick start](quick-start.md)
- [Check a rebuilt robot against the original](../rebuild/acceptance-tests.md)
- [App programs: package and launch files](../rebuild/app-programs-launch-files.md)
- [Board driver program](../rebuild/board-driver-program.md)
- [Example programs: the package, walking and posture](../rebuild/example-programs-body-and-vision.md)
- [Example programs: camera pictures](../rebuild/example-programs-camera-pictures.md)
- [Example programs: depth camera](../rebuild/example-programs-depth-and-detection.md)
- [Gamepad and keyboard programs](../rebuild/gamepad-and-keyboard-programs.md)
- [Interface definitions](../rebuild/interface-definitions.md)
- [Manipulator kinematics program](../rebuild/manipulator-kinematics-program.md)
- [ROS 2 set-up: delivery settings](../rebuild/ros-setup-delivery.md)
- [ROS 2 set-up: processes and start order](../rebuild/ros-setup-processes.md)
- [Servo program: trajectory actions](../rebuild/servo-program-trajectory-actions.md)
- [Servo program](../rebuild/servo-program.md)
- [Walking program](../rebuild/walking-program.md)
- [Operations](../software/operations.md)
- [Teardown plan](../teardown/teardown-plan.md)

</details>

### ros2-rmw-fastrtps-source

- **What:** [ros2/rmw_fastrtps (humble branch)](https://github.com/ros2/rmw_fastrtps/tree/humble), published by ROS 2 project
- **Edition read:** branch humble, read on 2026-12-29
- **Covers:** The layer between ROS 2 and Fast DDS; its README says which settings a file may override.
- **Terms found:** Apache-2.0
- **Describes:** ros-humble-rmw-fastrtps-cpp ([Software stack](../software/software-stack.md#packages-in-the-container-worth-knowing))
- **Cited by:** [Depth camera](../hardware/depth-camera.md); [Known problems](known-problems.md); [Interface definitions](../rebuild/interface-definitions.md); [Camera driver: start, pictures and faults](../rebuild/lidar-and-camera-camera-driver.md); [Software stack](../software/software-stack.md)

### ros2-rmw-source

- **What:** [ros2/rmw, tag 6.1.2](https://github.com/ros2/rmw/tree/6.1.2), published by ROS 2 project
- **Edition read:** tag 6.1.2, the version in the container, read on 2026-12-29
- **Covers:** The delivery settings that ROS 2 uses by itself for services, parameters and parameter events.
- **Terms found:** Apache-2.0
- **How this spec uses it:** restated
- **Cited by:** [ROS 2 set-up: delivery settings](../rebuild/ros-setup-delivery.md)

### ros2-rosidl-python-source

- **What:** [ros2/rosidl_python, tag 0.14.4](https://github.com/ros2/rosidl_python/tree/0.14.4), published by ROS 2 project
- **Edition read:** tag 0.14.4, the version in the container, read on 2026-12-29
- **Covers:** The generator of the Python message classes; which values a message field accepts and what a wrong one does.
- **Terms found:** Apache-2.0
- **How this spec uses it:** restated

<details>
<summary>Cited by 9 pages</summary>

- [Python call reference](../api/python-call-reference.md)
- [Python libraries](../api/python-libraries.md)
- [ROS 2 message types](../api/ros2-message-types.md)
- [Sensor interfaces](../api/sensor-interfaces.md)
- [Walking](../api/walking.md)
- [Known problems](known-problems.md)
- [Board driver program](../rebuild/board-driver-program.md)
- [Interface definitions](../rebuild/interface-definitions.md)
- [Walking program: commands](../rebuild/walking-program-commands.md)

</details>

### ros2-rosidl-source

- **What:** [ros2/rosidl, tag 3.1.5](https://github.com/ros2/rosidl/tree/3.1.5), published by ROS 2 project
- **Edition read:** tag 3.1.5, the version in the container, read on 2026-12-29
- **Covers:** The tools that read message and service definitions; what they put into a definition without fields.
- **Terms found:** Apache-2.0
- **How this spec uses it:** restated
- **Cited by:** [Interface definitions](../rebuild/interface-definitions.md)

### rosdep-python-list

- **What:** [ros/rosdistro, the rosdep list of Python packages](https://github.com/ros/rosdistro/blob/master/rosdep/python.yaml), published by ROS project
- **Edition read:** branch master as of 2026-12-29, read on 2026-12-29
- **Covers:** The names under which a package.xml asks for Python packages.
- **Terms found:** none read
- **How this spec uses it:** restated
- **Cited by:** [Board driver program](../rebuild/board-driver-program.md)

### rospider-2nd-model-audit

- **What:** [URDF check, 2026-11-08 (title translated from Korean)](https://github.com/rospider/rospider-2nd/blob/main/docs/issues/urdf-audit.md), published by Korean ROSpider student team
- **Edition read:** 2026-11-08, read on 2026-12-29
- **Covers:** Faults found in the maker's robot model, in Korean. By the same student team; the foot fault agrees with a report on the maker's own repository.
- **Terms found:** none found
- **Cited by:** [Mechanical](../hardware/mechanical.md)

### rospider-2nd-model-mass-errors

- **What:** [Three mass errors in the official URDF (title translated from Korean)](https://github.com/rospider/rospider-2nd/blob/main/docs/issues/official-urdf-mass-errors.md), published by Korean ROSpider student team
- **Edition read:** 2026-11-06, read on 2026-12-29
- **Covers:** Weights of the parts of a dismantled robot beside those in the maker's model, in Korean. By the same student team.
- **Terms found:** none found
- **Cited by:** [Mechanical](../hardware/mechanical.md); [Check a rebuilt robot against the original](../rebuild/acceptance-tests.md); [Frame and legs](../rebuild/frame-and-legs.md)

### rospider-2nd-official-stack-review

- **What:** [Hiwonder ROSpider official stack and documentation (Jetson Orin Nano version, ROS 2 Humble) - what exists, what to reuse, what to build](https://github.com/rospider/rospider-2nd/blob/main/docs/research/final-goal/hiwonder_official_stack.md), published by Korean ROSpider student team
- **Edition read:** 2026-11-14, read on 2026-12-29
- **Covers:** A review of the maker's manual and code by subject, in English. By the same student team; it looks at an older commit for the Orin Nano, and its remark on a missing license is out of date.
- **Terms found:** none found

### rospider-2nd-robot-measurements

- **What:** [Read-only measurement of the real robot, 2026-11-17 (title translated from Korean)](https://github.com/rospider/rospider-2nd/blob/main/docs/experiments/2026-11-17-robot-readonly-measurement.md), published by Korean ROSpider student team
- **Edition read:** 2026-11-17, read on 2026-12-29
- **Covers:** Topic rates, IMU noise, lidar and camera behavior, servo delay and bus timing, with methods, in Korean. By the same student team; the rates belong to an Orin Nano, not to a Jetson Nano.
- **Terms found:** none found

<details>
<summary>Cited by 8 pages</summary>

- [Servo bus protocol](../api/servo-bus-protocol.md)
- [Depth camera](../hardware/depth-camera.md)
- [Lidar](../hardware/lidar.md)
- [Servos](../hardware/servos.md)
- [Known problems](known-problems.md)
- [Camera driver: start, pictures and faults](../rebuild/lidar-and-camera-camera-driver.md)
- [Servo behavior and bus adapter](../rebuild/servo-behavior-and-adapter.md)
- [Servo set-up](../rebuild/servo-setup.md)

</details>

### rospider-2nd-servo-map

- **What:** [ROSpider servo IDs and positions (SERVO_MAP.md, title translated from Korean)](https://github.com/rospider/rospider-2nd/blob/main/docs/jetson/SERVO_MAP.md), published by Korean ROSpider student team
- **Edition read:** commit 12c129d, read on 2026-12-29
- **Covers:** Joint and ID of all 24 servos, standing positions and the servo model of each arm joint, in Korean. By the same student team, for its own robot, whose gripper is altered.
- **Terms found:** none found
- **Cited by:** [Servo bus protocol](../api/servo-bus-protocol.md); [Servos](../hardware/servos.md); [From parts to a walking robot](../rebuild/commissioning.md); [Servo behavior and bus adapter](../rebuild/servo-behavior-and-adapter.md); [Servo set-up](../rebuild/servo-setup.md)

### rospider-2nd-servo-read-tool

- **What:** [read_servos.py (servo reading tool)](https://github.com/rospider/rospider-2nd/blob/main/tools/jetson/read_servos.py), published by Korean ROSpider student team
- **Edition read:** commit 12c129d, read on 2026-12-29
- **Covers:** A program that reads every servo without ROS and allows only read commands. By the same student team; it was not run for this spec.
- **Terms found:** none found

### saioogcn-aurora-930-driver-copy

- **What:** [dev_ws_DanZhao, folder src/deptrum-ros-driver](https://github.com/SaiOogcn/dev_ws_DanZhao), published by GitHub user SaiOogcn; code by Deptrum
- **Edition read:** commit 2c77107, 2026-10-21, read on 2026-12-29
- **Covers:** A second public copy of the depth camera's driver, revision 0.2.1001 with the compiled library 1.1.19 for 64-bit ARM. By checksum it differs from Hiwonder's archive only in package.xml, the launch file and two files that the build does not need. Published by someone other than the camera's maker.
- **Terms found:** no license found on the repository; the driver's files say all rights reserved
- **How this spec uses it:** restated
- **Describes:** Depth camera driver ([Depth camera](../hardware/depth-camera.md#at-a-glance))
- **Cited by:** [Depth camera](../hardware/depth-camera.md); [Lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md); [Third-party software](../rebuild/third-party-software.md); [Software stack](../software/software-stack.md)

### same-sky-pj-002bh-data-sheet

- **What:** [PJ-002BH DC power jack](https://www.sameskydevices.com/product/resource/pj-002bh.pdf), published by Same Sky (formerly CUI Devices)
- **Edition read:** dated 2024-09-12, 3 pages, read on 2026-12-29
- **Covers:** An example of a charger jack for DC-IN in a copy of the control board, with its hole pattern and contact numbers. Not the maker's part.
- **Terms found:** none found on the pages read
- **Cited by:** [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

### same-sky-tb004-508-data-sheet

- **What:** [TB004-508 terminal block](https://www.sameskydevices.com/product/resource/tb004-508.pdf), published by Same Sky (formerly CUI Devices)
- **Edition read:** dated 2024-09-12, 3 pages, read on 2026-12-29
- **Covers:** An example of a two-way screw terminal for J8 in a copy of the control board, with its hole pattern. Not the maker's part.
- **Terms found:** none found on the pages read
- **Cited by:** [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

### same-sky-uj2-a-hr-g-v-th-data-sheet

- **What:** [UJ2-A-HR-G-V-TH USB receptacle](https://www.sameskydevices.com/product/resource/uj2-a-hr-g-v-th.pdf), published by Same Sky (formerly CUI Devices)
- **Edition read:** dated 2024-10-21, 3 pages, read on 2026-12-29
- **Covers:** An example of a USB-A socket that stands on its narrow side, for USB-1 in a copy of the control board, with its hole pattern. Not the maker's part.
- **Terms found:** none found on the pages read
- **Cited by:** [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

### siamtrackers-nanotrack-source

- **What:** [SiamTrackers/NanoTrack](https://github.com/HonglinChu/SiamTrackers/tree/master/NanoTrack), published by GitHub user HonglinChu
- **Edition read:** branch master, read on 2026-12-29
- **Covers:** The object follower that the maker's tracker.py is adapted from. The robot's two nanotrack .onnx files are equal to those in its folder models/nanotrackv2.
- **Terms found:** Apache-2.0 (repository license)
- **Describes:** nanotrack_backbone_sim.onnx and nanotrack_head_sim.onnx ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); nanotrack_backbone_exam.engine, nanotrack_backbone_temp.engine and nanotrack_head.engine ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source))
- **Cited by:** [Python libraries](../api/python-libraries.md); [Picture helpers of the examples](../rebuild/maker-libraries-picture-helpers.md); [Software without source](../rebuild/software-without-source.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### silergy-sy8370-data-sheet

- **What:** [Application Note: SY8370 - High Efficiency Fast Response, 11A, 28V Input Synchronous Step Down Regulator](https://atta.szlcsc.com/upload/public/pdf/source/20220608/B389CA32428F9CEBE4B8F771CB04F503.pdf), published by Silergy
- **Edition read:** AN_SY8370, Rev 0.9C, 2020, read on 2026-12-29
- **Covers:** The regulator for the computer's 5 V supply. For its values use the manufacturer's public page (silergy-sy8370-product-page). A distributor's copy (LCSC).
- **Terms found:** Each page is marked confidential and prepared for customer use only: link only, copy nothing
- **Describes:** SY8370-CU ([Control board](../hardware/control-board.md#chips))
- **Cited by:** [Control board](../hardware/control-board.md); [Control board circuit](../rebuild/control-board-circuit.md); [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

### silergy-sy8370-product-page

- **What:** [SY21249TMC (SY8370TMC)](https://www.silergy.com/productsview/SY21249TMC), published by Silergy
- **Edition read:** as shown on 2026-12-29, read on 2026-12-29
- **Covers:** The manufacturer's public page for the regulator of the computer's 5 V supply, listed under a newer number with the old one in brackets: 11 A output, 4 to 24 V input, 0.6 to 5.5 V output, duty cycle up to 80 percent, package QFN3x4-13, and which protections switch it off for good. The schematic writes SY8370-CU; the page does not name that ending.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** SY8370-CU ([Control board](../hardware/control-board.md#chips))
- **Cited by:** [Control board](../hardware/control-board.md); [Power](../hardware/power.md); [Control board circuit](../rebuild/control-board-circuit.md); [Wiring harness: current limits](../rebuild/wiring-harness-current-limits.md)

### silero-vad-source

- **What:** [snakers4/silero-vad, tag v5.1.2](https://github.com/snakers4/silero-vad/tree/v5.1.2), published by Silero
- **Edition read:** tag v5.1.2, read on 2026-12-29
- **Covers:** Voice activity detector. Its file src/silero_vad/data/silero_vad.jit is byte for byte the vad.jit in the maker's public copies of the package speech.
- **Terms found:** MIT License
- **How this spec uses it:** restated
- **Describes:** vad.jit ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source))
- **Cited by:** [Software without source](../rebuild/software-without-source.md); [Speech package](../rebuild/speech-package.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### slam-toolbox-source

- **What:** [SteveMacenski/slam_toolbox, tag 2.6.8](https://github.com/SteveMacenski/slam_toolbox/tree/2.6.8), published by the slam_toolbox project
- **Edition read:** tag 2.6.8, the version in the container, read on 2026-12-29
- **Covers:** Mapping with the lidar; the maker's settings file follows its example. Also which settings its solver reads.
- **Terms found:** LGPL-2.1
- **Describes:** ros-humble-slam-toolbox ([Software stack](../software/software-stack.md#every-listed-package-of-the-container))

<details>
<summary>Cited by 11 pages</summary>

- [Control layers](../api/control-layers.md)
- [Maker applications](../api/maker-applications.md)
- [ROS 2 launch files](../api/ros2-launch-files.md)
- [ROS 2 message types](../api/ros2-message-types.md)
- [ROS 2 nodes](../api/ros2-nodes.md)
- [ROS 2 parameters](../api/ros2-parameters.md)
- [ROS 2 topics](../api/ros2-topics.md)
- [Known problems](known-problems.md)
- [Mapping and navigation: maps and views](../rebuild/mapping-and-navigation-maps-and-views.md)
- [Mapping and navigation set-up](../rebuild/mapping-and-navigation-setup.md)
- [Software stack](../software/software-stack.md)

</details>

### slamtec-sllidar-ros2-source

- **What:** [Slamtec/sllidar_ros2](https://github.com/Slamtec/sllidar_ros2/tree/32cf77558433f746f77b34d30fecdb0dc4d0ccfd), published by Slamtec
- **Edition read:** 1.0.1, commit 32cf775, 2023-10-31, read on 2026-12-29
- **Covers:** A driver for another company's lidars that lies unused in the container, unchanged. Not the driver of the robot's lidar.
- **Terms found:** BSD-2-Clause
- **How this spec uses it:** restated
- **Describes:** sllidar_ros2 ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package))
- **Cited by:** [Third-party software](../rebuild/third-party-software.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### st-cortex-m4-programming-manual

- **What:** [PM0214 Programming manual - STM32 Cortex-M4 MCUs and MPUs programming manual](https://www.st.com/resource/en/programming_manual/pm0214-stm32-cortexm4-mcus-and-mpus-programming-manual-stmicroelectronics.pdf), published by STMicroelectronics
- **Edition read:** PM0214, Rev 10, March 2020, read on 2026-12-29
- **Covers:** The microcontroller's processor core: instructions, exceptions and floating point.
- **Terms found:** none found on the pages read
- **Describes:** STM32F407VET6 ([Control board](../hardware/control-board.md#chips))
- **Cited by:** [Control board](../hardware/control-board.md)

### st-stm32-boot-mode-application-note

- **What:** [AN2606 - Introduction to system memory boot mode on STM32 MCUs](https://www.st.com/resource/en/application_note/cd00167594-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf), published by STMicroelectronics
- **Edition read:** AN2606, Rev 71, November 2026, read on 2026-12-29
- **Covers:** How the microcontroller's built-in loader is started and on which pins it listens.
- **Terms found:** none found on the pages read

<details>
<summary>Cited by 11 pages</summary>

- [Control board serial protocol](../api/control-board-serial-protocol.md)
- [Control board microcontroller](../hardware/control-board-microcontroller.md)
- [Control board](../hardware/control-board.md)
- [Display, buzzer, lights, buttons and gamepad](../hardware/display-and-controls.md)
- [Hazards](hazards.md)
- [The maker's material](maker-material.md)
- [Open questions to look up or ask](open-questions-other.md)
- [From parts to a walking robot](../rebuild/commissioning.md)
- [Control board firmware design](../rebuild/control-board-firmware-design.md)
- [What a rebuild takes](../rebuild/rebuild-overview.md)
- [The control board's firmware](../software/control-board-firmware.md)

</details>

### st-stm32-usart-bootloader-application-note

- **What:** [AN3155 - How to use the USART protocol in the bootloader on STM32 MCUs](https://www.st.com/resource/en/application_note/cd00264342-usart-protocol-used-in-the-stm32-bootloader-stmicroelectronics.pdf), published by STMicroelectronics
- **Edition read:** AN3155, Rev 22, September 2026, read on 2026-12-29
- **Covers:** The serial commands of the built-in loader for reading, erasing and writing the firmware memory.
- **Terms found:** none found on the pages read
- **Cited by:** [Control board](../hardware/control-board.md); [From parts to a walking robot](../rebuild/commissioning.md); [Control board circuit](../rebuild/control-board-circuit.md); [The control board's firmware](../software/control-board-firmware.md)

### st-stm32f407-data-sheet

- **What:** [STM32F405xx STM32F407xx - Arm Cortex-M4 32b MCU+FPU data sheet](https://www.st.com/resource/en/datasheet/stm32f407vg.pdf), published by STMicroelectronics
- **Edition read:** Rev 12, March 2026, read on 2026-12-29
- **Covers:** Pins, packages, memory sizes and electrical limits of the microcontroller.
- **Terms found:** none found on the pages read
- **Describes:** Control board ([Control board](../hardware/control-board.md#identity-and-photographs)); STM32F407VET6 ([Control board](../hardware/control-board.md#chips))

<details>
<summary>Cited by 11 pages</summary>

- [Components](../hardware/components.md)
- [Control board microcontroller](../hardware/control-board-microcontroller.md)
- [Control board](../hardware/control-board.md)
- [Sensors](../hardware/sensors.md)
- [The maker's material](maker-material.md)
- [System overview](system-overview.md)
- [Control board circuit](../rebuild/control-board-circuit.md)
- [Control board firmware design](../rebuild/control-board-firmware-design.md)
- [Control board firmware: sensor, display and controls](../rebuild/control-board-firmware-devices.md)
- [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)
- [The control board's firmware](../software/control-board-firmware.md)

</details>

### st-stm32f407-errata

- **What:** [ES0182 - STM32F405/407xx and STM32F415/417xx device errata](https://www.st.com/resource/en/errata_sheet/es0182-stm32f405407xx-and-stm32f415417xx-device-errata-stmicroelectronics.pdf), published by STMicroelectronics
- **Edition read:** ES0182, Rev 19, July 2026, read on 2026-12-29
- **Covers:** Known faults of the microcontroller by chip revision, with ways around them.
- **Terms found:** none found on the pages read
- **Describes:** STM32F407VET6 ([Control board](../hardware/control-board.md#chips))
- **Cited by:** [Control board](../hardware/control-board.md)

### st-stm32f407-reference-manual

- **What:** [RM0090 Reference manual - STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm-based 32-bit MCUs](https://www.st.com/resource/en/reference_manual/dm00031020-stm32f405-415-stm32f407-417-stm32f427-437-and-stm32f429-439-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf), published by STMicroelectronics
- **Edition read:** RM0090, Rev 23, November 2026, read on 2026-12-29
- **Covers:** Registers and behavior of every unit in the microcontroller, memory map and boot settings.
- **Terms found:** none found on the pages read
- **Describes:** STM32F407VET6 ([Control board](../hardware/control-board.md#chips))
- **Cited by:** [Control board microcontroller](../hardware/control-board-microcontroller.md); [Control board](../hardware/control-board.md); [The maker's material](maker-material.md); [Control board firmware design](../rebuild/control-board-firmware-design.md)

### tech-public-tpprtr5v0u2x-data-sheet

- **What:** [TPPRTR5V0U2X - Low Capacitance TVS Diode Array](https://datasheet.lcsc.com/datasheet/pdf/27ac79c1e80769f3413a08a3d61a3be6.pdf), published by TECH PUBLIC
- **Edition read:** undated, read on 2026-12-29
- **Covers:** Limits of the part that protects the USB data lines. A distributor's copy (LCSC); the manufacturer's site was not tried.
- **Terms found:** none found
- **Describes:** TPPRTR5V0U2X ([Control board](../hardware/control-board.md#chips))
- **Cited by:** [Control board](../hardware/control-board.md)

### ti-cd74hc126-data-sheet

- **What:** [CDx4HC126 Quadruple Buffers with 3-State Outputs](https://www.ti.com/lit/ds/symlink/cd74hc126.pdf), published by Texas Instruments
- **Edition read:** SCHS144D, revision D, June 2021, read on 2026-12-29
- **Covers:** Function, timing and supply range of the servo bus buffer. The schematic names a 74HC126D without its manufacturer; this is Texas Instruments' version.
- **Terms found:** none found on the pages read
- **Describes:** 74HC126D ([Control board](../hardware/control-board.md#chips))
- **Cited by:** [Control board](../hardware/control-board.md)

### ti-ina3221-data-sheet

- **What:** [INA3221 26V, Triple Channel, 13-Bit, I2C Output Current and Voltage Monitor With Alerts](https://www.ti.com/lit/ds/symlink/ina3221.pdf), published by Texas Instruments
- **Edition read:** SBOS576C, revision C, September 2026, read on 2026-12-29
- **Covers:** Registers, accuracy and wiring of the power monitor on the computer module.
- **Terms found:** none found
- **Describes:** INA3221 ([Computer](../hardware/computer.md#chips-of-the-module)); Computer power monitor ([Sensors](../hardware/sensors.md#where-each-one-sits))
- **Cited by:** [Computer](../hardware/computer.md); [Sensors](../hardware/sensors.md)

### ti-tps2051c-data-sheet

- **What:** [TPS20xxC and TPS20xxC-2 Current Limited, Power-Distribution Switches](https://www.ti.com/lit/ds/symlink/tps2051c.pdf), published by Texas Instruments
- **Edition read:** SLVSAU6I, revision I, May 2026, read on 2026-12-29
- **Covers:** An example of a power switch for 0.5 A that this spec adds ahead of the gamepad's socket in a copy of the control board. It is not in the original.
- **Terms found:** none found on the pages read
- **Cited by:** [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

### tobithiel-queue-source

- **What:** [tobithiel/Queue](https://github.com/tobithiel/Queue), published by GitHub user tobithiel
- **Edition read:** branch master, read on 2026-12-29
- **Covers:** Two header files inside the maker's speech package come from here.
- **Terms found:** MIT

### traclabs-trac-ik-source

- **What:** [traclabs/trac_ik](https://github.com/traclabs/trac_ik), published by TRACLabs
- **Edition read:** branch rolling, 2.2.0, read on 2026-12-29
- **Covers:** The inverse kinematics solver that the maker's MoveIt settings name. That it is installed on the robot is not confirmed.
- **Terms found:** BSD-3-Clause

### tu-dortmund-costmap-converter-source

- **What:** [rst-tu-dortmund/costmap_converter (humble branch)](https://github.com/rst-tu-dortmund/costmap_converter/tree/humble), published by TU Dortmund
- **Edition read:** branch humble, 0.1.2, read on 2026-12-29
- **Covers:** Turns the obstacle map into shapes for teb_local_planner. The robot's copy equals commit 9565858 of 2020-06-22.
- **Terms found:** BSD (package.xml; GitHub shows no license file)
- **Describes:** costmap_converter ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package)); costmap_converter_msgs ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package))
- **Cited by:** [Third-party software](../rebuild/third-party-software.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### tu-dortmund-teb-local-planner-source

- **What:** [rst-tu-dortmund/teb_local_planner (humble-devel branch)](https://github.com/rst-tu-dortmund/teb_local_planner/tree/humble-devel), published by TU Dortmund
- **Edition read:** branch humble-devel, 0.9.1, read on 2026-12-29
- **Covers:** The path follower that one of the maker's navigation settings files selects. The robot's copy equals commit 630a22e of 2022-09-12.
- **Terms found:** BSD-3-Clause
- **Describes:** teb_local_planner ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package)); teb_msgs ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package))
- **Cited by:** [Mapping and navigation set-up](../rebuild/mapping-and-navigation-setup.md); [Third-party software](../rebuild/third-party-software.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### ultralytics-documentation

- **What:** [YOLO Object Detection and Segmentation, Ultralytics](https://docs.ultralytics.com/), published by Ultralytics
- **Edition read:** undated, read on 2026-12-29
- **Covers:** Object detection as used by the maker's examples, and the making of TensorRT files.
- **Terms found:** AGPL-3.0 (software repository)
- **Describes:** yolo26n_openvino_model ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); yolov11n_openvino_model ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); best_garbage_26_openvino_model ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); best_garbage_11_openvino_model ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); best_traffic_26_openvino_model ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); best_traffic_11_openvino_model ([The maker's ROS 2 workspace](../software/ros2-workspace.md#compiled-libraries-without-source)); ultralytics ([Software stack](../software/software-stack.md#packages-in-the-container-worth-knowing))
- **Cited by:** [File formats](../rebuild/file-formats.md); [Software without source](../rebuild/software-without-source.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md); [Software stack](../software/software-stack.md)

### ultralytics-source

- **What:** [ultralytics/ultralytics, tag v8.4.10](https://github.com/ultralytics/ultralytics/tree/v8.4.10), published by Ultralytics
- **Edition read:** tag v8.4.10, the version in the container, read on 2026-12-29
- **Covers:** How the angle and the sides of a turned box are given (ultralytics/nn/modules/head.py, ultralytics/models/yolo/obb/predict.py, ultralytics/utils/ops.py).
- **Terms found:** AGPL-3.0
- **How this spec uses it:** restated
- **Cited by:** [Example programs: object detection](../rebuild/example-programs-object-detection.md); [File formats](../rebuild/file-formats.md); [Software without source](../rebuild/software-without-source.md)

### vishay-1n4148-data-sheet

- **What:** [1N4148 - Small Signal Fast Switching Diodes](https://www.vishay.com/docs/81857/1n4148.pdf), published by Vishay
- **Edition read:** 81857, Rev 1.6, 2024-11-07, read on 2026-12-29
- **Covers:** Ratings of the 1N4148 diode type. A generic part; this is one manufacturer's version, with wire leads.
- **Terms found:** none found on the pages read
- **Describes:** 1N4148 (printed IN4148) ([Control board](../hardware/control-board.md#chips))
- **Cited by:** [Control board](../hardware/control-board.md)

### vishay-1n5819-data-sheet

- **What:** [1N5817, 1N5818, 1N5819 - Schottky Barrier Plastic Rectifier](https://www.vishay.com/docs/88525/1n5817.pdf), published by Vishay
- **Edition read:** 88525, 2020-07-01, read on 2026-12-29
- **Covers:** Ratings of the 1N5819 diode type. A generic part; this is one manufacturer's version, with wire leads.
- **Terms found:** none found on the pages read
- **Describes:** 1N5819 (printed IN5819) ([Control board](../hardware/control-board.md#chips)); 5819 ([Control board](../hardware/control-board.md#chips))
- **Cited by:** [Control board](../hardware/control-board.md)

### vishay-smbj3v3-data-sheet

- **What:** [SMBJ3V3 Surface-Mount TRANSZORB Transient Voltage Suppressors](https://www.vishay.com/docs/88940/smbj3v3.pdf), published by Vishay General Semiconductor
- **Edition read:** 88940, 2023-04-14, 5 pages, read on 2026-12-29
- **Covers:** The nearest type found to the surge protector D8 (SMBJ3.3A) on the control board's 3.3 V supply.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** SMBJ3.3A ([Control board](../hardware/control-board.md#chips))
- **Cited by:** [Control board](../hardware/control-board.md); [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

### waveshare-jetson-nano-dev-kit-documentation

- **What:** [JETSON-NANO-DEV-KIT (Waveshare Wiki)](https://www.waveshare.com/wiki/JETSON-NANO-DEV-KIT), published by Waveshare
- **Edition read:** undated, read on 2026-12-29
- **Covers:** An example of another company's carrier board that takes the Jetson Nano module with built-in storage. Not shown to be the robot's board.
- **Terms found:** none found
- **How this spec uses it:** restated
- **Describes:** Carrier board under the computer module ([Computer](../hardware/computer.md#at-a-glance))
- **Cited by:** [Components](../hardware/components.md); [Computer](../hardware/computer.md); [Bill of materials](../rebuild/bill-of-materials.md)

### wch-ch341ser-linux-source

- **What:** [CH341SER_LINUX.ZIP, Linux driver for the CH341 serial chip](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#CH341SER_LINUX.ZIP), published by WCH; offered by Hiwonder
- **Edition read:** V1.7 of 2023-07, 12754 bytes, sha256 6c4323322cecf862bed187e99c6c89124cfb4544eba1c89d1ffd9e7370f7889c, read on 2026-12-29
- **Covers:** Which USB serial chips this driver serves. The chip on the control board is not among them, and the robot does not need it.
- **Terms found:** GPL, by its own text
- **Cited by:** [Sound](../hardware/sound.md); [Configuration](../software/configuration.md)

### wch-ch343ser-linux-source

- **What:** [WCHSoftGroup/ch343ser_linux](https://github.com/WCHSoftGroup/ch343ser_linux), published by WCH
- **Edition read:** V2.2 of 2026-04, commit b5515b9, read on 2026-12-29
- **Covers:** The chip maker's own Linux driver for the control board's USB serial chip. The robot does not need it, and it would change the port's name.
- **Terms found:** none found on the repository
- **How this spec uses it:** restated
- **Describes:** CH9102F ([Control board](../hardware/control-board.md#chips))
- **Cited by:** [Control board](../hardware/control-board.md); [Control board circuit](../rebuild/control-board-circuit.md)

### wch-ch9102-data-sheet

- **What:** [USB to High Speed Serial Port Chip CH9102 Datasheet](https://akizukidenshi.com/goodsaffix/ch9102.pdf), published by Nanjing Qinheng Microelectronics (WCH)
- **Edition read:** 1C, in English, read on 2026-12-29
- **Covers:** Pins, supply options and limits of the USB serial chip, the F version included. A reseller's copy (Akizuki Denshi), because the manufacturer's download did not open.
- **Terms found:** none found
- **Describes:** CH9102F ([Control board](../hardware/control-board.md#chips))
- **Cited by:** [Control board serial protocol](../api/control-board-serial-protocol.md); [Buses and registers](../hardware/buses-and-registers.md); [Control board](../hardware/control-board.md); [Control board circuit](../rebuild/control-board-circuit.md); [Control board: nets and parts](../rebuild/control-board-nets-and-parts.md)

### webrtcvad-package-record

- **What:** [webrtcvad 2.0.10 on the Python Package Index](https://pypi.org/project/webrtcvad/2.0.10/), published by Python Package Index
- **Edition read:** 2.0.10, 2017-01-07, read on 2026-12-29
- **Covers:** It is offered as source only, so installing it needs a compiler.
- **Terms found:** none found
- **How this spec uses it:** restated

### whsmcu-rrc-lite-firmware-source

- **What:** [RosRobotControllerLite](https://github.com/whsMCU/RosRobotControllerLite), published by GitHub user whsMCU; code by Hiwonder
- **Edition read:** commit b1b010e, 2026-09-17, read on 2026-12-29
- **Covers:** The same Lite firmware with additions for wheel encoders. For comparison only.
- **Terms found:** no license found; it carries the maker's copyright lines. Link only, copy nothing
- **How this spec uses it:** restated

### yanjingang-xf-mic-asr-offline-source

- **What:** [yanjingang/xf_mic_asr_offline](https://github.com/yanjingang/xf_mic_asr_offline), published by GitHub user yanjingang
- **Edition read:** commit 25057af, read on 2026-12-29
- **Covers:** The closest public copy of the maker's speech package for the six-microphone array. It is not shown to be the original.
- **Terms found:** none found; package.xml license is TODO

### ydlidar-ros2-driver-source

- **What:** [YDLIDAR/ydlidar_ros2_driver](https://github.com/YDLIDAR/ydlidar_ros2_driver/tree/91e86db0d0197ffa6bd28f817b2b09756beff0a6), published by YDLIDAR
- **Edition read:** 1.0.1, commit 91e86db, 2024-01-15, read on 2026-12-29
- **Covers:** A driver for another company's lidars that lies unused in the container, unchanged.
- **Terms found:** MIT, by package.xml
- **How this spec uses it:** restated
- **Describes:** ydlidar_ros2_driver ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package))
- **Cited by:** [Third-party software](../rebuild/third-party-software.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### ydlidar-sdk-source

- **What:** [YDLIDAR/YDLidar-SDK](https://github.com/YDLIDAR/YDLidar-SDK/tree/b73fe49eafde0b5e8e09c2c747db2d9e5f79c4f8), published by YDLIDAR
- **Edition read:** commit b73fe49, 2024-02-27, read on 2026-12-29
- **Covers:** The library of that unused driver.
- **Terms found:** MIT, by LICENSE.txt
- **How this spec uses it:** restated
- **Describes:** ydlidar_ros2_driver ([The maker's ROS 2 workspace](../software/ros2-workspace.md#every-third-party-package))
- **Cited by:** [Third-party software: editor, picture marking, ROS 1](../rebuild/third-party-software-tools.md); [Third-party software](../rebuild/third-party-software.md); [The maker's ROS 2 workspace](../software/ros2-workspace.md)

### yeon-03-rospider-real-robot

- **What:** [real_robot - work on the real RoSpider (title translated from Korean)](https://github.com/yeon-03/rospider-isaacsim/tree/main/real_robot), published by GitHub user yeon-03, a student team
- **Edition read:** commit 5b108e3, 2026-12-22, read on 2026-12-29
- **Covers:** Programs and a log for a real ROSpider: arm and gripper control, servo temperatures and observed faults, in Korean. By a student team; only its opening was read.
- **Terms found:** none found (no license file)

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->

**Next:** [the maker's material](maker-material.md), for what lies where in the maker's manual, downloads and code, or
[conventions](conventions.md), for how far to trust a fact from each kind of source.

## Open questions

Some documents were not found or not read yet, and for a few parts the exact type is open. The markings on the examined robot's
[motion sensor](../hardware/imu.md) and [lidar](../hardware/lidar.md) have not been read, for example. A value from their data
sheets holds only if your part is the one that the sheet describes, so read the marking on the part first.

<details>
<summary>Still to be entered on this page</summary>

- TODO(part-document): **Computer:** find copies that open without a login: NVIDIA's product design guide (DG_09502), thermal design guide, reference carrier board schematics, pin table and Tegra X1 reference manual (DP-07225), and version 1.2 of the module's data sheet.
- TODO(part-document): **Computer:** find the Cortex-A57 reference manual (DDI 0488) and the data sheets of the MAX77620, RTL8822CE, RTL8119I and RTS5411. Of the RTS5411, only a distributor's copy for the T variant turned up.
- TODO(part-document): **Control board:** open the QMI8658C data sheet at QST once more, read the marking on the chip, and keep the sheet that fits (A or C).
- TODO(part-document): **Control board:** find data sheets for the 74HC126D (Nexperia), the SMBJ3.3A, the power switch SK22F12/G5, and the generic SS54, S8050 and S8550.
- TODO(part-document): **Lidar and camera:** find the manufacturers' own copies of the LD19 and STL-19P documents, and a public source of the Aurora 930 driver.
- TODO(part-document): **Sound and gamepad:** open Hiwonder's shop pages for the six-microphone array and the wireless handle, and look for a hardware manual of the array.
- TODO(part-document): **Code:** settle where these come from and enter them: apriltag, Cyclone DDS and the OpenAI client for Python. The origins of async_web_server_cpp and apriltag_ros are settled; the ROS 2 version of imu_calib has no public home.
- TODO(part-document): **Code:** find out which edition of NoMachine is installed, then enter its license.
- TODO(part-document): **Forum and servo bus:** read forum topics 263 (wake word), 344 (battery) and 879 (use of the manual's graphics), the older LewanSoul edition of the servo protocol, and the library PyLX-16A.

</details>
