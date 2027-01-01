<!--
title: Third-party software
description: "Software of others that the maker built from source or changed -- each project with its exact commit, every edit with a command that repeats it, how each workspace was built, and how to prove a copy by checksums."
part: rebuild
status: draft
order: 35
group: The computer and its software base
-->
# Third-party software

Third-party software reads the robot's lidar and depth camera, shows its pictures in a browser and corrects its motion sensor. The maker did not write these programs. They were built from
source in the container, and the maker's launch files start them by name. So a rebuild needs the same packages under the same names. Most of them you fetch from public projects and build
unchanged. Remember three exceptions. The lidar odometry, which works out movement from the scans, needs an edit, or it takes a step ahead for a step back. The program that corrects the motion
sensor must be ported from ROS 1. The camera's driver comes as an archive, not from a public project.

This page rests on the checksums of the files on the examined robot, compared with the public projects on 2026-12-29. Every edit below was
repeated on a PC and gave the robot's checksum exactly. The builds were not repeated: no build was run for this page. Read first:
[the container](../software/container.md), in which all of this happens, and [ROS 2 set-up](ros-setup.md), whose shell files make these packages known.

The drawing shows where each piece of source goes, and which folders the maker's launch files (lists of programs to start together) find in the end. Only `third_party_ws` and `aurora_ws` count for the robot.

```mermaid
flowchart TB
  P["Public projects<br/>at fixed commits"]
  A["Archive of the<br/>camera's driver"]
  O["orbbec_ws<br/>driver of another camera,<br/>not on the search path"]
  U["YDLidar-SDK, neovim"]
  L["/usr/local"]
  T["third_party_ws<br/>lidar driver, video server,<br/>motion sensor correction,<br/>mapping and navigation"]
  W["aurora_ws<br/>camera driver"]
  R["Launch files in the<br/>maker's workspace"]
  P -->|"fetch, edit"| O
  P -->|fetch| U
  P -->|"fetch, edit or port"| T
  A -->|edit| W
  U -->|make install| L
  L -->|"library for another lidar"| T
  T -->|searched second| R
  W -->|searched first| R
```

## How a public project becomes a program on the robot

Follow the lidar's driver. Its source is a *package*, the unit in which ROS 2, the software that connects the robot's programs, builds and finds things. You fetch the public project at one *commit*, a fixed state of its files, into the folder
`third_party_ws/src`. The folder `third_party_ws` is a *workspace*: packages that are built together. The build tool `colcon` compiles them and puts links to the results into `third_party_ws/install`.

When a shell opens in the container, its set-up files add that `install` folder to the search path of ROS 2. The camera's driver has a workspace of its own, `aurora_ws`, which is searched before it. A third workspace, `orbbec_ws`, is never searched. When the maker's launch file asks for the package `ldlidar_stl_ros2`, ROS 2 finds it on this path. It starts the program with the maker's own settings, not with those that came with the driver.

This has two consequences. First, the settings that count lie in the maker's workspace, so changing one needs no edit in a foreign package. Second, an edit that does exist is easy to miss, because nothing outside the
edited file points to it. Four packages have an edited file, and only the edit in `rf2o_laser_odometry` changes how the robot behaves.

How this is known: the search path and the running programs, measured on 2026-12-29; the rest from the maker's launch files.

## What you need

You need far fewer packages than the robot has. Of its 25 third-party packages, five work from power-on and five more serve mapping and navigation. Nothing on the robot needs the other 15, so build them only for an exact copy.

| For | Build these packages |
|---|---|
| the robot as it runs after power-on | `ldlidar_stl_ros2` (lidar), `deptrum-ros-driver-aurora930` ([camera](#the-camera-driver)), `imu_calib` (motion sensor), `web_video_server` (pictures in a browser) and its library `async_web_server_cpp` |
| mapping and navigation, in addition | `rf2o_laser_odometry` |
| navigation with the maker's path follower, in addition | `teb_local_planner`, `teb_msgs`, `costmap_converter`, `costmap_converter_msgs` |

To build them you need these tools:

- The container with ROS 2 Humble and the Debian packages of the robot.
- `git`, `colcon`, `cmake` and the C++ compiler of Ubuntu 22.04, `g++` 11.4. With `g++` 13 the lidar's driver does not compile, because its file `ldlidar_driver/include/logger/log_module.h` has the line that includes `pthread.h` commented out. If you must use a newer compiler, put that line back.
- The packages of the next table. A container made by the [commissioning steps](commissioning-container.md#2-ros-and-ubuntu-packages) already has those of the first four rows.

The table names, beyond `ament_cmake`, `rclcpp` and the packages of plain messages, what each build asks for. A name in code type without a prefix is a ROS package, and its Debian package is `ros-humble-` and the name with `-` for `_`:

| To build | Install |
|---|---|
| `imu_calib` | `eigen3_cmake_module`, `yaml_cpp_vendor`; Ubuntu's `libeigen3-dev` |
| `async_web_server_cpp` | `ament_cmake_ros`; Ubuntu's `libssl-dev`, `libboost-filesystem-dev`, `libboost-regex-dev`, `libboost-thread-dev` |
| `web_video_server` | `ament_cmake_ros`, `cv_bridge`, `image_transport`; Ubuntu's `libopencv-dev`, `libavcodec-dev`, `libavformat-dev`, `libavutil-dev`, `libswscale-dev`, `pkg-config` |
| the camera driver | `cv_bridge`, `tf2_ros`, `tf2_geometry_msgs`, `angles`; Ubuntu's `libopencv-dev` |
| `rf2o_laser_odometry` | `tf2_ros`, `tf2_geometry_msgs`, `nav_msgs`, `eigen3_cmake_module`; Ubuntu's `libeigen3-dev`, `libboost-dev` |
| `costmap_converter` | `nav2_costmap_2d`, `pluginlib`, `class_loader`, `cv_bridge`, `tf2_geometry_msgs`; Ubuntu's `libopencv-dev` |
| `teb_local_planner` | `nav2_core`, `nav2_costmap_2d`, `nav2_util`, `nav2_msgs`, `nav_2d_utils`, `dwb_critics`, `interactive_markers`, `tf2_eigen`, `libg2o`; Ubuntu's `libsuitesparse-dev`, `libeigen3-dev`, `libboost-dev` |

For an exact copy, the packages that the robot does not use have needs of their own. All of these are installed in the robot's container.

<details>
<summary>What the unused packages need to build (7 rows)</summary>

| To build | Install |
|---|---|
| `apriltag_ros` | `apriltag` (3.2 or later), `cv_bridge`, `image_transport`, `rclcpp_components`, `tf2_ros`; Ubuntu's `libeigen3-dev` |
| MoveIt Task Constructor, six packages | `moveit_common`, `moveit_core`, `moveit_msgs`, `moveit_ros_move_group`, `moveit_ros_planning`, `moveit_ros_planning_interface`, `moveit_ros_visualization`, `generate_parameter_library`, `pluginlib`, `rclcpp_action`, `rviz2`, `tf2_eigen`, `urdfdom_headers`, `eigen3_cmake_module`; Ubuntu's `qtbase5-dev`, `libboost-dev`, `libeigen3-dev` |
| `moveit2_tutorials` | the Task Constructor from source, `moveit_ros_perception`, `moveit_servo`, `moveit_visual_tools`, `rviz_visual_tools`, `control_msgs`, `geometric_shapes`, `interactive_markers`, `tf2_geometry_msgs`; Ubuntu's `libboost-all-dev` |
| `orbbec_camera` | `ament_index_cpp`, `camera_info_manager`, `cv_bridge`, `diagnostic_updater`, `image_publisher`, `image_transport`, `rclcpp_components`, `tf2_eigen`, `tf2_ros`, `tf2_sensor_msgs`; Ubuntu's `libgflags-dev`, `libgoogle-glog-dev`, `nlohmann-json3-dev`, `pkg-config` |
| `sllidar_ros2`, `apriltag_msgs`, `orbbec_camera_msgs`, `orbbec_description` | nothing more |
| `ydlidar_ros2_driver` | [YDLidar-SDK](#building), installed first |
| YDLidar-SDK | nothing more; with SWIG and Python's header files it also makes a Python module |

</details>

`rosdep`, the tool that reads such needs from the `package.xml` files, most likely stops at names that Humble does not have (inferred): `cmake_modules` in `rf2o_laser_odometry`, and `rosbag`, `moveit_commander` and `franka_description` in `moveit2_tutorials`. The robot has none of the four and the build files ask for none, so skip them (`rosdep install -r`).

**Mind the versions of two ready-made packages.** `teb_local_planner` and `costmap_converter` are compiled against Nav2 1.1.14, the navigation software, and the MoveIt Task Constructor against MoveIt 2.5.5, the arm planner. The live archive no longer has these.
The [archive of old ROS packages](../overview/references.md#ros-snapshots-humble-archive) holds exactly the robot's builds of both (`1.1.14-1jammy.20240517.205918` and `2.5.5-1jammy.20240517.214600`) in the state named `2024-05-23`. The state of 2024-06-07 already has Nav2 1.1.15.

How this is known: versions from `evidence/2026-12-29-computer-and-container/container-packages.txt`; the archive's lists of packages were read on 2026-12-29; the needs of the builds from the `package.xml` and `CMakeLists.txt` files at the commits below; which packages the robot uses from its running programs and the maker's launch files.

## The projects and their commits

Once you know which packages you want, this table says where each comes from and at which commit its files equal the robot's. Fetch by the full commit, because the short forms found elsewhere cannot be fetched. Three rows have no commit: [the camera driver](#the-camera-driver), [`imu_calib`](#correction-of-the-motion-sensor-imu_calib) and `ascamera_listener`, which is explained below.

<!-- BEGIN GENERATED table file=data/software/ros-packages.yaml columns=package,commit,source_url,references where=group:third-party sort=package notes=no -->
| Package | Commit in full | Public source | Documents |
|---|---|---|---|
| apriltag_msgs | 84bd66c0120f340365437929d564ef390513387d | https://github.com/christianrauch/apriltag_msgs | [apriltag_msgs](https://github.com/christianrauch/apriltag_msgs/tree/84bd66c0120f340365437929d564ef390513387d) ([entry](../overview/references.md#christianrauch-apriltag-msgs-source)) |
| apriltag_ros | e109dea361900bdb2fd36d7ce49088eecce04196 | https://github.com/christianrauch/apriltag_ros | [apriltag_ros](https://github.com/christianrauch/apriltag_ros/tree/e109dea361900bdb2fd36d7ce49088eecce04196) ([entry](../overview/references.md#christianrauch-apriltag-ros-source)) |
| ascamera_listener | none public | a near copy is in the maker's repository ROSOrin, see Documents | [ROSOrin code](https://github.com/Hiwonder/ROSOrin/tree/ROS1) ([entry](../overview/references.md#maker-rosorin-source)) |
| async_web_server_cpp | a12cd9cec5e1906a6ba8142de73694c860c94ee7 | https://github.com/fkie/async_web_server_cpp | [async_web_server_cpp](https://github.com/fkie/async_web_server_cpp/tree/a12cd9cec5e1906a6ba8142de73694c860c94ee7) ([entry](../overview/references.md#fkie-async-web-server-cpp-source)) |
| costmap_converter | 9565858432664e9cfe0b3556e1809336c4ab06d4 | https://github.com/rst-tu-dortmund/costmap_converter | [costmap_converter](https://github.com/rst-tu-dortmund/costmap_converter/tree/humble) ([entry](../overview/references.md#tu-dortmund-costmap-converter-source)) |
| costmap_converter_msgs | 9565858432664e9cfe0b3556e1809336c4ab06d4 | https://github.com/rst-tu-dortmund/costmap_converter | [costmap_converter](https://github.com/rst-tu-dortmund/costmap_converter/tree/humble) ([entry](../overview/references.md#tu-dortmund-costmap-converter-source)) |
| deptrum-ros-driver-aurora930 | none; an archive, see Documents | an archive of version 0.2.1001 is in a public folder of Hiwonder, see Documents | [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([entry](../overview/references.md#deptrum-aurora-930-ros2-driver-source)); [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([entry](../overview/references.md#deptrum-aurora-900-sdk-guide)) |
| imu_calib | none public | https://github.com/dpkoch/imu_calib is the ROS 1 original | [imu_calib (ROS 1 original)](https://github.com/dpkoch/imu_calib/tree/master) ([entry](../overview/references.md#dpkoch-imu-calib-source)) |
| ldlidar_stl_ros2 | bf668a89baf722a787dadc442860dcbf33a82f5a | https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2 | [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([entry](../overview/references.md#ldrobot-ldlidar-ros2-source)) |
| moveit2_tutorials | 20be39797b17e460fda48975a0a8ee25f8ad87ac | https://github.com/moveit/moveit2_tutorials | [MoveIt 2 tutorials](https://github.com/moveit/moveit2_tutorials/tree/20be39797b17e460fda48975a0a8ee25f8ad87ac) ([entry](../overview/references.md#moveit2-tutorials-source)) |
| moveit_task_constructor_capabilities | 085735196ca733f086826c3df7f11b98db4d0587 | https://github.com/moveit/moveit_task_constructor | [MoveIt Task Constructor](https://github.com/moveit/moveit_task_constructor/tree/humble) ([entry](../overview/references.md#moveit-task-constructor-source)) |
| moveit_task_constructor_core | 085735196ca733f086826c3df7f11b98db4d0587 | https://github.com/moveit/moveit_task_constructor | [MoveIt Task Constructor](https://github.com/moveit/moveit_task_constructor/tree/humble) ([entry](../overview/references.md#moveit-task-constructor-source)) |
| moveit_task_constructor_demo | 085735196ca733f086826c3df7f11b98db4d0587 | https://github.com/moveit/moveit_task_constructor | [MoveIt Task Constructor](https://github.com/moveit/moveit_task_constructor/tree/humble) ([entry](../overview/references.md#moveit-task-constructor-source)) |
| moveit_task_constructor_msgs | 085735196ca733f086826c3df7f11b98db4d0587 | https://github.com/moveit/moveit_task_constructor | [MoveIt Task Constructor](https://github.com/moveit/moveit_task_constructor/tree/humble) ([entry](../overview/references.md#moveit-task-constructor-source)) |
| moveit_task_constructor_visualization | 085735196ca733f086826c3df7f11b98db4d0587 | https://github.com/moveit/moveit_task_constructor | [MoveIt Task Constructor](https://github.com/moveit/moveit_task_constructor/tree/humble) ([entry](../overview/references.md#moveit-task-constructor-source)) |
| orbbec_camera | 4fdd46cf346a98173eddd94e2a46844faeaa109a | https://github.com/orbbec/OrbbecSDK_ROS2 | [Orbbec camera driver](https://github.com/orbbec/OrbbecSDK_ROS2/tree/main) ([entry](../overview/references.md#orbbec-sdk-ros2-source)) |
| orbbec_camera_msgs | 4fdd46cf346a98173eddd94e2a46844faeaa109a | https://github.com/orbbec/OrbbecSDK_ROS2 | [Orbbec camera driver](https://github.com/orbbec/OrbbecSDK_ROS2/tree/main) ([entry](../overview/references.md#orbbec-sdk-ros2-source)) |
| orbbec_description | 4fdd46cf346a98173eddd94e2a46844faeaa109a | https://github.com/orbbec/OrbbecSDK_ROS2 | [Orbbec camera driver](https://github.com/orbbec/OrbbecSDK_ROS2/tree/main) ([entry](../overview/references.md#orbbec-sdk-ros2-source)) |
| rf2o_laser_odometry | b38c68e46387b98845ecbfeb6660292f967a00d3 | https://github.com/MAPIRlab/rf2o_laser_odometry | [rf2o_laser_odometry](https://github.com/MAPIRlab/rf2o_laser_odometry/tree/ros2) ([entry](../overview/references.md#mapir-rf2o-laser-odometry-source)) |
| rviz_marker_tools | 085735196ca733f086826c3df7f11b98db4d0587 | https://github.com/moveit/moveit_task_constructor | [MoveIt Task Constructor](https://github.com/moveit/moveit_task_constructor/tree/humble) ([entry](../overview/references.md#moveit-task-constructor-source)) |
| sllidar_ros2 | 32cf77558433f746f77b34d30fecdb0dc4d0ccfd | https://github.com/Slamtec/sllidar_ros2 | [Slamtec lidar driver](https://github.com/Slamtec/sllidar_ros2/tree/32cf77558433f746f77b34d30fecdb0dc4d0ccfd) ([entry](../overview/references.md#slamtec-sllidar-ros2-source)) |
| teb_local_planner | 630a22e88dc9fd45be726a762edbb5b776bef231 | https://github.com/rst-tu-dortmund/teb_local_planner | [teb_local_planner](https://github.com/rst-tu-dortmund/teb_local_planner/tree/humble-devel) ([entry](../overview/references.md#tu-dortmund-teb-local-planner-source)) |
| teb_msgs | 630a22e88dc9fd45be726a762edbb5b776bef231 | https://github.com/rst-tu-dortmund/teb_local_planner | [teb_local_planner](https://github.com/rst-tu-dortmund/teb_local_planner/tree/humble-devel) ([entry](../overview/references.md#tu-dortmund-teb-local-planner-source)) |
| web_video_server | c23b9078b614abdde9270ddd5d9f13c1fc4ad172 | https://github.com/RobotWebTools/web_video_server | [web_video_server](https://github.com/RobotWebTools/web_video_server/tree/c23b9078b614abdde9270ddd5d9f13c1fc4ad172) ([entry](../overview/references.md#robotwebtools-web-video-server-source)) |
| ydlidar_ros2_driver | 91e86db0d0197ffa6bd28f817b2b09756beff0a6 | https://github.com/YDLIDAR/ydlidar_ros2_driver | [YDLIDAR driver](https://github.com/YDLIDAR/ydlidar_ros2_driver/tree/91e86db0d0197ffa6bd28f817b2b09756beff0a6) ([entry](../overview/references.md#ydlidar-ros2-driver-source)); [YDLIDAR library](https://github.com/YDLIDAR/YDLidar-SDK/tree/b73fe49eafde0b5e8e09c2c747db2d9e5f79c4f8) ([entry](../overview/references.md#ydlidar-sdk-source)) |
<!-- END GENERATED -->

Rows with the same commit are one project, so you fetch it once. Most projects lie in a folder of the package's name under `third_party_ws/src`. These hold several packages:

| Folder | Packages in it |
|---|---|
| `third_party_ws/src/costmap_converter` | `costmap_converter`, `costmap_converter_msgs` |
| `third_party_ws/src/teb_local_planner` | `teb_local_planner`, `teb_msgs` |
| `third_party_ws/src/moveit_task_constructor` | `moveit_task_constructor_capabilities`, `_core`, `_demo`, `_msgs`, `_visualization`, and `rviz_marker_tools` |
| `orbbec_ws/src/OrbbecSDK_ROS2` | `orbbec_camera`, `orbbec_camera_msgs`, `orbbec_description` |

All workspaces lie under `/home/ubuntu/third_party_ros2` in the container. To fetch one project at its commit, run this there as the user `ubuntu`. For another project change the name, the address and the commit. The same steps were run on a PC for ten of the projects, not on the robot:

```sh
mkdir -p ~/third_party_ros2/third_party_ws/src && cd ~/third_party_ros2/third_party_ws/src
git init -q ldlidar_stl_ros2 && cd ldlidar_stl_ros2
git fetch -q --depth 1 https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2 bf668a89baf722a787dadc442860dcbf33a82f5a
git checkout -q FETCH_HEAD
```

You should then have the 30 files of the driver; [check your copy](#check-your-copy) gives the number for every project.

**The MoveIt Task Constructor needs this way.** Its commit lies on no branch, only on a pull request, so an ordinary clone does not contain it.
Two of its files are those of other commits of the same project: take `core/src/stages/connect.cpp` from
`739375298ac8f62ec42d877e64d0f88879cfab77` and `demo/config/mtc.rviz` from `ab4bb40dfd0c0b562bdadef766719a04d74bb1a0`. Leave its submodule
`core/python/pybind11` empty, as on the robot. That does no harm, because the project's own build file `core/CMakeLists.txt` leaves the Python interface out at this commit.

**Leave out `ascamera_listener`.** It is the driver of another make of camera, nothing on the robot uses it, and it has no public source as a whole.

How this is known: checksums of all files under 8 MB, `evidence/2026-12-29-computer-and-container/third-party-file-hashes.txt`, compared with every commit of the projects; that the submodule is empty is inferred from that list, which has none of its files.

## The edits

With the public files in place, a few of them must change. One edit matters to the robot, the lidar odometry. One package, `imu_calib`, has to be ported. Three further edits only make the checksums equal, so you may skip them. The camera driver has [a section of its own](#the-camera-driver).

Each command below turns the public file into the robot's file. Run it once, in the folder of the project, because a second run can change the file again. To undo it, fetch the public file again.

### Lidar odometry: `rf2o_laser_odometry`

This program works out the robot's movement by comparing each lidar scan with the one before. The public version publishes the movement as it comes out. The robot's version negates five numbers, in the message and in the transform (the message that places one frame of coordinates in another):

| Where | Negated | Not changed |
|---|---|---|
| message on the topic `odom_topic` | `pose.pose.position.x`, `pose.pose.position.y`, `twist.twist.linear.x` | orientation, `twist.twist.angular.z`; `linear.y` is always 0 |
| transform on `/tf`, sent if `publish_tf` is true | `transform.translation.x`, `transform.translation.y` | rotation |

So the place is turned by half a turn about the starting point while the heading is not. The maker does not say why. The likely reason is that the program takes a scan to begin straight behind the robot, while this robot's lidar driver begins it straight ahead.
Without the edit, a step ahead then looks like a step back (worked out from both sources, not tried). If your lidar driver begins its scans behind the robot, leave the edit out. [Mapping and navigation set-up](mapping-and-navigation-setup.md#why-the-signs-of-the-lidar-odometry-are-turned) works this out.

Edit the message and the transform together, because an edit of the message alone would make the two disagree. This command does both:

```sh
sed -i -E -e 's/= (rf2o_ref\.robot_pose_\.translation\(\)\([01]\))/= -\1/' \
  -e 's/(linear\.x = )(rf2o_ref\.lin_speed)/\1-\2/' -e '$a\' src/CLaserOdometry2DNode.cpp
```

The rest of the file is the project's. Its parameters and their defaults are:

| Parameter | Default |
|---|---|
| `laser_scan_topic` | `/scan` |
| `odom_topic` | `/odom_rf2o` |
| `base_frame_id` | `base_link` |
| `odom_frame_id` | `odom` |
| `publish_tf` | true |
| `init_pose_from_topic` | `/base_pose_ground_truth` |
| `freq` | 10.0 |

**Set `init_pose_from_topic` to an empty text when you start the program.** With any text in it, and so also with the default, the program waits for a first pose on that topic and does nothing before it comes. The values that the maker's launch files give are on [mapping and navigation set-up](mapping-and-navigation-setup.md#movement-from-the-lidar-and-the-position-filter).

### Correction of the motion sensor: `imu_calib`

This package cannot be fetched and edited, because the robot's version has no public copy. It is a rewrite for ROS 2 of [a ROS 1 package](../overview/references.md#dpkoch-imu-calib-source), commit `59f5d1720514d40703b92c0b242c40750fbe94c6`. Who rewrote it is not known.
The arithmetic is that of the original, line for line, so porting the original is the short way. You need two places for it: this table says how the package is put together, and [small devices](small-devices-integration.md#the-correction-program-and-its-file) says what its two programs do, step by step, with the file, the formula, a neutral file to start with and the oddities.

A port keeps the names of topics and parameters and changes the frame around them:

| Item | In the original | On the robot |
|---|---|---|
| Build | catkin; Eigen and yaml-cpp through `cmake_modules` | `ament_cmake`, C++14; packages `rclcpp`, `sensor_msgs`, `Eigen3`, `yaml_cpp_vendor`; the shared code is a static library `accel_calib` that both programs link and that is not installed |
| Source files | the shared code in a folder of its own | five files directly in `src`: `accel_calib`, `apply_calib`, `apply_calib_node`, `do_calib`, `do_calib_node`; three headers in `include/imu_calib`, which are installed, although nothing uses them |
| Nodes (a program's named members in ROS) | plain classes with a node handle | the classes are nodes, named `apply_calib` and `do_calib`; version 0.0.0 |
| Topics (the channels it reads and writes) | `raw`, `corrected`; `imu` | the same names |
| Parameters | in the private name space | declared on the node, with the same names and defaults |

### Three edits that only make the checksums equal

The robot uses none of the three files below. Repeat these edits if you want a copy that equals the robot's to the last file, and otherwise leave them out.

**`ldlidar_stl_ros2`, a launch file.** Only `launch/ld19.launch.py` differs from the public project: its port is `/dev/ttyTHS0` instead of `/dev/ttyUSB0`. The robot starts the driver with a launch file of the maker's, and its lidar is on another port.

```sh
sed -i -e 's#/dev/ttyUSB0#/dev/ttyTHS0#' -e '$a\' launch/ld19.launch.py
```

**`apriltag_ros`, a settings file.** This package finds AprilTags, printed square marks, in pictures. In the robot's `cfg/tags_36h11.yaml` the tag size is 0.025 m instead of 0.173 m, and the lists `ids`, `frames` and `sizes` stand directly below `ros__parameters`.
The program looks for them as `tag.ids`, `tag.frames` and `tag.sizes`, so with the robot's file it finds no list. It then reports every tag of the family 36h11 with the size 0.025 m, and not only the tags 9 and 14 (from the program's source, not tried).
If you want to use the package, change only the size, and leave the lists where the program looks for them. For an equal checksum:

```sh
sed -i -E -e '/^ +tag:$/d' -e 's/^ +(ids|frames|sizes):/        \1:/' -e 's/0\.173/0.025/' \
  -e 's/(tag-specific edge siz)e$/\1efic edge size/' cfg/tags_36h11.yaml
perl -pi -e 's/^( +)/" " x (length($1)\/2)/e' cfg/tags_36h11.yaml
```

**`orbbec_camera`, a log setting.** In `orbbec_camera/config/OrbbecSDKConfig_v1.0.xml` the three settings `LogLevel`, `FileLogLevel` and `ConsoleLogLevel` are 5, which means off. In the public file they are 0, 0 and 1.

```sh
sed -i -E 's#(LogLevel>)[01]<#\15<#' orbbec_camera/config/OrbbecSDKConfig_v1.0.xml
```

How this is known: the robot's files, read, and their checksums; the behavior of the AprilTag and lidar odometry programs from their public source.

## The camera driver

The camera's driver is the one necessary project that you cannot fetch by a commit. The robot has version 0.2.11, built around a compiled library, 1.1.22, that talks to the camera. No public copy has both unchanged. Six come near:

| Copy | What it has | What it lacks |
|---|---|---|
| [archive of version 0.2.1001](../overview/references.md#deptrum-aurora-930-ros2-driver-source) in a public folder of Hiwonder | everything needed to build, with library 1.1.19 for 64-bit ARM | version 0.2.11's numbers, library 1.1.22 |
| [archive for PCs](../overview/references.md#deptrum-aurora-930-driver-x86-64) in the same folder, version 0.2.10 | library 1.1.19 for [64-bit PCs](#build-it-on-a-64-bit-pc) | the same; one source file is older |
| [course archive](../overview/references.md#deptrum-aurora-930-driver-humble-archive) in another folder of Hiwonder | the same as the first, and the right package name already | the same; its launch file is changed |
| [community copy](../overview/references.md#saioogcn-aurora-930-driver-copy), folder `src/deptrum-ros-driver` | the same as the archive, library 1.1.19 included; the package already has the right name | the same; its launch file is changed |
| [OriginCar X5 code](../overview/references.md#origincar-x5-source), folder `src/deptrum-ros-driver-aurora930-0.2.11` | the source of 0.2.11 itself | the folder `ext` with the library, glog and gflags |
| [code of another robot](../overview/references.md#gitwangkai-aurora-930-library-copy), folder `src/aid-ros-driver/src/deptrum-ros-driver-aurora930` | library 1.1.22 itself, equal to the robot's by checksum, in `samples/bin` of its folder in `ext` | the driver unchanged: 13 files differ, and five headers of glog are missing; a license |

**Take the first archive.** If it is gone, take the course archive. The first one's C++ sources, headers, launch files and settings files are equal to the robot's by checksum, and so are the library's own header files. So the archive builds the robot's driver around an older library with the same interface. The license note in the files says "all rights reserved", so build from the archive and do not pass it on. The archive also holds the header files with the declarations of every call, which a [library of your own](depth-camera-library.md#the-calls-of-the-original-driver) must be compiled against.

**Library 1.1.19 works with the examined camera,** whose firmware is 2.0.8. A small program on it, without the driver and without ROS, got color, infrared and depth, 10 of each a second with no rate asked for. Asked for 15, it gave up to 14.7. So the older library does not stop you. If you want the robot's exact library, take the file from your own robot. The last copy of the table is named only because its checksum shows that it is the same file; nobody has given a license for it, so do not take it from there. Two things are open: whether the driver of the archive runs as the robot's does, and whether the older library gives the same distances.

How this is known: the files compared by checksum, those of the last copy on 2027-01-01; the library measured on [2026-12-29](../evidence/2026-12-29-camera-public-library/README.md) and [2026-12-30](../evidence/2026-12-30-camera-rates/README.md), while the computer ran [another system than the maker's](../overview/as-examined.md#readings-under-another-system). The firmware version was read the day before.

### Build it with the public library

Check the archive before you unpack it. It has 18631604 bytes and the SHA-256 `0baa8ca2a595347aaa8041f871c8e85b6a74f2e78065b74e65e081825e2faaba`.

It holds one folder, `deptrum-ros-driver-aurora930-0.2.1001`, with `package.xml` directly in it. Unpack it into `aurora_ws/src`. The name of the folder does not matter to the build. On the robot it ends in `0.2.11`, and the list of checksums uses that name.

**Change the name in `package.xml` and nothing else**, because the maker's launch file asks for the package `deptrum-ros-driver-aurora930`. Run this in the folder of the driver:

```sh
sed -i 's/>deptrum-ros-driver</>deptrum-ros-driver-aurora930</' package.xml
```

When you build, set the CMake variable `STREAM_SDK_TYPE` to `AURORA930`, as [Building](#building) shows. The source tree serves four families of cameras, and without the variable you get another camera's driver. The variable also sets the name of the program:

| `STREAM_SDK_TYPE` | Program | Library |
|---|---|---|
| `AURORA930` | `aurora930_node` | `libdeptrum_stream_aurora900.so.1.1.22` on the robot |
| `STELLAR400` (default), `STELLAR420`, `NEBULA` | not for this camera | not in the archive |

Two helper programs, `sub_node` and `sub_node_ci`, are always built. They subscribe to the pictures for tests, and the robot does not start them. The build installs the three programs, the library into `lib`, the launch files, the document `usage_aurora930.md`, an RViz file and the device rule.

### Build it on a 64-bit PC

If your computer has an x86-64 processor, you need not write the library, because the archive for PCs holds it. Do not build that archive as it is. Its source is one step older and gives the point cloud a time in milliseconds where microseconds are expected, so the points would carry a time stamp in January 1970 (read in the source). Put the two together:

1. Unpack the first archive and change the name in `package.xml`, as above.
2. Check the archive for PCs: 23927873 bytes, SHA-256 `5fabf3d169065abace2198e5b4ff7e8bf016277f57802f0350e3254ed7b74a35`. Unpack it elsewhere.
3. In `ext` of the first, put the folders `deptrum-stream-aurora900-linux-x86_64-v1.1.19-18.04` and `glog-0.4.0` of the second in the place of the two of the same purpose. The folder `gflags-2.2.2` is used on ARM only.
4. Build as below. The build file finds the folder by the type of the processor.

The library has the same header files for both processors. On a PC a small program was compiled against them and linked with it, and no call was missing. Neither the driver was built nor a camera connected.

### Build it with the robot's library

If you hold library 1.1.22, put its folder into `ext`, rename the package as above, and change the two numbers in `CMakeLists.txt` as well:

```sh
sed -i -e 's/AURORA930 1001)/AURORA930 11)/' -e 's/1\.1\.19/1.1.22/' CMakeLists.txt
```

The version number of the library must agree with the name of its folder. Otherwise the build tries to fetch the library from a server inside Deptrum's own network and stops.

<details>
<summary>What differs between the archive and the robot's driver, 6 entries</summary>

| File | 0.2.1001 | Robot |
|---|---|---|
| `package.xml`, name | `deptrum-ros-driver` | `deptrum-ros-driver-aurora930` |
| `CMakeLists.txt`, revision of the Aurora 930 driver | 1001 | 11 |
| `CMakeLists.txt`, `DEPTRUM_STREAM_SDK_VERSION` in the part for the Aurora 930 | 1.1.19 | 1.1.22 |
| `version_ros_aurora930.h`, written by the build | revision 1001 | 11 |
| `RELEASE_AURORA930.md` | -- | an entry for 0.2.11: a correction of the depth of small objects |
| folder `ext/deptrum-stream-aurora900-linux-aarch64-v<version>-18.04` | library, release notes and four sample programs of 1.1.19 | those of 1.1.22 |

</details>

What the driver asks of the library, and what the library asks of the camera, is on [software without source](software-without-source.md#the-depth-cameras-library). How to connect, start and check the camera is on [lidar and camera](lidar-and-camera-integration.md).

How this is known: 117 of 126 files are equal by checksum, and the other nine are those of the folded table. The robot's library is dated 2025-05-19. Both commands were run on the public files on a PC, and `CMakeLists.txt`, `package.xml` and the version header then had the robot's checksums. Hiwonder's three archives were compared with each other file by file.

## Building

With the sources fetched and edited, build the workspaces one after the other. No build on this page was tried. If you build on a working robot, first keep a copy of the workspace, because that copy is your way back.
A running program does not change until the robot's programs are started again, and [that start moves the joints](../software/ros2-workspace.md#the-build-command).

Load only ROS itself into the shell before each build, with the first line of the command in step 2. The set-up file that a build writes also names the workspaces that were active at the time, so a build in a shell with everything loaded chains them in another order.

1. **YDLidar-SDK**, only if you want `ydlidar_ros2_driver`, which looks for its library in `/usr/local`:

   ```sh
   cd ~/third_party_ros2/YDLidar-SDK && mkdir -p build && cd build && cmake .. && make && make install
   ```

   The last step needs administrator rights. It gives `/usr/local/lib/libydlidar_sdk.a`, headers and a CMake package.
2. **`third_party_ws`**, with the maker's usual command. Inside the workspace `colcon` finds the order: `async_web_server_cpp` before `web_video_server`, the message packages before their users.

   ```sh
   source /opt/ros/humble/setup.zsh
   cd ~/third_party_ros2/third_party_ws
   colcon build --event-handlers console_direct+ --cmake-args -DCMAKE_BUILD_TYPE=Release --symlink-install
   ```

3. **`aurora_ws`**, in its folder, with `colcon build --cmake-args -DSTREAM_SDK_TYPE=AURORA930` (inferred). This names no build type, and neither do the driver's build files, so the compiler does not optimize. Adding `-DCMAKE_BUILD_TYPE=Release` changes only the speed (proposal).
4. **`orbbec_ws`**, only for an exact copy, in its folder, with `colcon build --event-handlers console_direct+ --cmake-args -DCMAKE_BUILD_TYPE=Release` (inferred).
5. **The maker's own workspace**, as told on [the maker's ROS 2 workspace](../software/ros2-workspace.md#building-the-workspace). It needs none of these to compile, but looks for them when it runs.

Two things can mislead you afterwards:

- **Do not build inside `src`.** The robot has a second build of `rf2o_laser_odometry` in `third_party_ws/src/build`, `src/install` and `src/log`, made on 2025-11-14 by a build that was started in the wrong folder. Nothing on the search path points there. Leave it out.
- **`apriltag_msgs` exists twice**, from the Debian archive and from source. The one from source is found first.

The builds become visible to the robot's programs only through [the shell set-up](ros-setup.md), which sets the search path: `aurora_ws`, `third_party_ws`, the maker's workspace, ROS. Which workspaces were active when the robot's own were built is not known.

<details>
<summary>What on the robot shows how each of the 5 folders was built</summary>

| Folder in `/home/ubuntu/third_party_ros2` | How it was built | What shows it |
|---|---|---|
| `third_party_ws` | the maker's usual command, with `Release` and `--symlink-install` | the build folder of the lidar driver holds the lists of a symlink install and a list ending in `Release` |
| `orbbec_ws` | the command of step 4 (inferred) | the library in `install` is a real file, not a link; the command is that of the project's own page |
| `aurora_ws` | the command of step 3 (inferred) | the library is a real file here too; the option from the names of the programs, the command from the project's `docs/building.md` |
| `YDLidar-SDK` | CMake with its defaults, then install | a static library and the sample programs, as the defaults give |
| `neovim` | the project's `make`, then `make install` ([editor](third-party-software-tools.md#the-editor-and-its-add-ons)) | makefiles, not files of `ninja`, in `.deps/build`; `/usr/local/lib/nvim`; the build type is not known |

</details>

How this is known: files under `src` from `third-party-file-hashes.txt`; the reading of the library checksums of 2026-12-29 for the real files; the maker's command from the file `/home/ubuntu/ros2_ws/command` on the robot.

## Check your copy

Two checks tell whether your copy is right: compare the files before you build, and ask ROS 2 for the packages afterwards. Neither moves the robot.

### Compare the files

This check needs no robot. The [list of checksums](../evidence/2026-12-29-computer-and-container/third-party-file-hashes.txt) holds SHA-256 values, which are equal only for equal files, of these projects as they are on the examined robot. In the folder `~/third_party_ros2`, with `L` set to that file, this compares one project:

```sh
P='third_party_ws/src/rf2o_laser_odometry/'
grep -E "^[0-9a-f]{64}  \./$P" "$L" | sha256sum -c --quiet && echo equal
```

You should see `equal`. Otherwise the command names each file that differs or is missing.

The list has limits. It covers only files that have a folder named `src` somewhere in their path, are smaller than 8 MB and do not lie in `.git`. So it lacks most of `YDLidar-SDK` and `neovim`, and the two large camera libraries.
It also holds build products, which you cannot match: everything under `neovim/build`, `neovim/.deps`, `YDLidar-SDK/build`, any workspace's `build`, and `third_party_ws/src/build`, `install` and `log`.

Count the files as well, because the command does not notice a file too many. This table gives the number of files in the list for each project, and how many of them differ from the public commit before the edits:

| Folder | Files | Differ from the public commit before the edits |
|---|---|---|
| `third_party_ws/src/ldlidar_stl_ros2` | 30 | 1 |
| `third_party_ws/src/web_video_server` | 28 | 0 |
| `third_party_ws/src/async_web_server_cpp` | 34 | 0 |
| `third_party_ws/src/rf2o_laser_odometry` | 9 | 1 |
| `third_party_ws/src/apriltag_ros`, `apriltag_msgs` | 12, 6 | 1, 0 |
| `third_party_ws/src/costmap_converter` | 45 | 0 |
| `third_party_ws/src/teb_local_planner` | 71 | 0 |
| `third_party_ws/src/moveit_task_constructor` | 287 | 2, from other commits |
| `third_party_ws/src/moveit2_tutorials` | 378 | 0 |
| `third_party_ws/src/sllidar_ros2`, `ydlidar_ros2_driver` | 104, 29 | 0 |
| `orbbec_ws/src/OrbbecSDK_ROS2` | 158 | 1 |
| `aurora_ws/src/deptrum-ros-driver-aurora930-0.2.11` | 126 | 9 against version 0.2.1001 |
| `third_party_ws/src/imu_calib`, `ascamera_listener` | 10, 67 | not public |

Three fresh copies have more files than the list, and all of them are harmless. The robot lacks the folder `.github` of `moveit_task_constructor` (4 files) and of `moveit2_tutorials` (10), which hold only the project's own tests on GitHub. `OrbbecSDK_ROS2` has 4 files of more than 8 MB, which the list leaves out: three `libOrbbecSDK.so.1.10.8` and one 3-D shape, `AstraPlus.stl`.

If a file that you edited differs, compare it with its value here. The first row is the one that matters to the robot's behavior:

| File | SHA-256 |
|---|---|
| `rf2o_laser_odometry/src/CLaserOdometry2DNode.cpp` | `a433e78afa56181e3df4489d8d14d594f2704173e9ea7f077f28752e2613f29f` |
| `ldlidar_stl_ros2/launch/ld19.launch.py` | `86ae2849a10bb13e71f6f916707f36c6f113de62a2487e4495c919d7c97dcb49` |
| `apriltag_ros/cfg/tags_36h11.yaml` | `db8c6acaa41b4ebc859fcd1457c11bc94db9f57089e541124ec8e37127740616` |
| `moveit_task_constructor/core/src/stages/connect.cpp` | `e7edaae88194772dc29fe8ccb52fb58a0f788ec21d4e14a682e98aa4ba296926` |
| `moveit_task_constructor/demo/config/mtc.rviz` | `329e91b13f7d9baaf1f7064f7b9066c997b1045e3f16a3479ed9227838af1ca9` |
| `orbbec_camera/config/OrbbecSDKConfig_v1.0.xml` | `f05a91f41f12d862ba6f378764f88ec2ec2dfcf706b053bf3f88eb9aa4278262` |
| camera driver, `package.xml` | `11e546a62d3ed57248ed33df964030aa1bfe6133dbc14be3cb3f6fb6b483b29d` |
| camera driver, `CMakeLists.txt`, with library 1.1.22 | `9776fd7cbe2c47be199296882efcafd5a7e33e115f058ce40e7dcce218f375b0` |
| `roLabelImg/libs/canvas.py` (not in the list) | `a54d8b1a6c7a7f2c8faa25a4deb700bf737194b7025f0d4bde6e2108575d7385` |
| `roLabelImg/roLabelImg.py` (not in the list) | `5f55202eeb93da542abff87883b5bea3053368bc822582de484d4f53b73226a0` |

### Ask ROS 2 for the packages

After the builds, open a new shell in the container, so that it reads the new set-up. The first two rows are the ones on which the lidar and the camera depend (the commands were not run on a rebuilt robot):

| Do | Expect |
|---|---|
| `ros2 pkg prefix ldlidar_stl_ros2` | `/home/ubuntu/third_party_ros2/third_party_ws/install/ldlidar_stl_ros2` |
| `ros2 pkg prefix deptrum-ros-driver-aurora930` | `/home/ubuntu/third_party_ros2/aurora_ws/install/deptrum-ros-driver-aurora930` |
| `ros2 pkg executables imu_calib` | `apply_calib` and `do_calib` |
| `ros2 pkg executables deptrum-ros-driver-aurora930` | `aurora930_node`, `sub_node`, `sub_node_ci` |
| `ros2 pkg prefix orbbec_camera` | an error: that workspace is not on the search path |
| feed `rf2o_laser_odometry`, with `publish_tf` true and `init_pose_from_topic` empty, a stored scan of a robot that moves ahead | `pose.pose.position.x` and `transform.translation.x` have the same sign as each other, and the opposite of the public version's |
| `echo $ROS_PACKAGE_PATH` | `/home/ubuntu/third_party_ros2/third_party_ws/install/async_web_server_cpp/share`, and nothing else |
| `ros2 pkg list`, on the robot with all packages | 21 packages of [the table above](#the-projects-and-their-commits): all but the three of `orbbec_ws` and `async_web_server_cpp` |

Do the row with the stored scan where the robot's own programs do not run, because [their position filter sends the same transform](mapping-and-navigation-setup.md#movement-from-the-lidar-and-the-position-filter).

**One package is missing from the list, and that is right.** The `package.xml` of `async_web_server_cpp` names no build type, and `colcon` then treats a package as one of ROS 1. It compiles the package all the same.
But it puts the folder on `ROS_PACKAGE_PATH`, `CMAKE_PREFIX_PATH` and `PKG_CONFIG_PATH`, not on `AMENT_PREFIX_PATH`, where `ros2 pkg list` looks. The video server finds the library and runs, so do not add a build type.

How this is known: files counted in the list of checksums; the names of the programs from `ros-executables.txt` of the same day; the paths measured in a shell of the container on 2026-12-29, and their cause read in the source of `colcon-ros` (inferred).

## What a rebuild should not copy

Unless you want an exact copy, leave out what the robot does not use:

- The settings file of `apriltag_ros`, because the program does not read its list of tags.
- The second build inside `third_party_ws/src`, the folders `noetic_ws` and `~/kinematics` ([below](#other-software-that-was-added-as-source)), and the drivers of other lidars and cameras. They cost about 2 GB and suggest parts that the robot does not have.

## What it must copy to stay compatible

The maker's programs rely on four things, whatever else you change:

- The names of the packages and of their programs, because the maker's launch files ask for them; `deptrum-ros-driver-aurora930` above all.
- The negated numbers of `rf2o_laser_odometry`, in the message and in the transform.
- The folders under `/home/ubuntu/third_party_ros2`, because the maker's shell set-up names them.
- `imu_calib`'s file format and its silence during the first 100 readings, while it [measures the sensor's error at rest](small-devices-integration.md#the-correction-program-and-its-file).

## Other software that was added as source

The rest of the third-party source serves people at a screen, or nobody. It is the editor `neovim` with its add-ons, the picture marking program `roLabelImg`, the look of the shell, and an unused ROS 1. The robot runs without any of it. Each item with its commit, the two edits in `roLabelImg` and the build of the editor are on [editor, picture marking, ROS 1](third-party-software-tools.md).

**Next:** [software without source](software-without-source.md), for the parts that no commit can give you.

## Open questions

Nothing here stops the robot from walking. The first line of the folded list decides whether the public camera driver is a full replacement. The question to Hiwonder concerns only a driver that the robot does not use.

<!-- BEGIN GENERATED unknowns files=data/software/ros-packages.yaml -->
**Ask Hiwonder** (1)

- `data/software/ros-packages.yaml` ascamera-listener, changed from public: no publication by the camera's maker was found to compare it with
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The camera driver:** build the public version 0.2.1001 in a second workspace, start its `aurora930_node` in place of the robot's with the same arguments, and compare `ros2 topic hz` and one depth picture of the same scene. The library 1.1.19 alone works with this camera; this shows whether the driver around it does, and whether the distances are the same.
- TODO(robot-on): **Building:** read the first lines of `log/latest_build/logger_all.log` in `third_party_ws`, `aurora_ws` and `orbbec_ws`; they hold the exact build command. Read the end of each `install/setup.sh` for the chained workspaces.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>24 documents cited on this page</summary>

- [ROSOrin code](https://github.com/Hiwonder/ROSOrin/tree/ROS1) ([details](../overview/references.md#maker-rosorin-source))
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](../overview/references.md#ldrobot-ldlidar-ros2-source))
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-ros2-driver-source))
- [Aurora 930 driver for PCs](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-x86_64-0.2.10-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-driver-x86-64))
- [Aurora 930 driver, course archive](https://drive.google.com/drive/folders/1mhUWDUOq_S3zCmhW6nsEqc25IbUZ8_BV#deptrum-ros-driver-humble-aarch64.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-driver-humble-archive))
- [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([details](../overview/references.md#deptrum-aurora-900-sdk-guide))
- [ROS 2 Humble snapshots](http://snapshots.ros.org/humble/) ([details](../overview/references.md#ros-snapshots-humble-archive))
- [web_video_server](https://github.com/RobotWebTools/web_video_server/tree/c23b9078b614abdde9270ddd5d9f13c1fc4ad172) ([details](../overview/references.md#robotwebtools-web-video-server-source))
- [MoveIt Task Constructor](https://github.com/moveit/moveit_task_constructor/tree/humble) ([details](../overview/references.md#moveit-task-constructor-source))
- [teb_local_planner](https://github.com/rst-tu-dortmund/teb_local_planner/tree/humble-devel) ([details](../overview/references.md#tu-dortmund-teb-local-planner-source))
- [costmap_converter](https://github.com/rst-tu-dortmund/costmap_converter/tree/humble) ([details](../overview/references.md#tu-dortmund-costmap-converter-source))
- [rf2o_laser_odometry](https://github.com/MAPIRlab/rf2o_laser_odometry/tree/ros2) ([details](../overview/references.md#mapir-rf2o-laser-odometry-source))
- [async_web_server_cpp](https://github.com/fkie/async_web_server_cpp/tree/a12cd9cec5e1906a6ba8142de73694c860c94ee7) ([details](../overview/references.md#fkie-async-web-server-cpp-source))
- [imu_calib (ROS 1 original)](https://github.com/dpkoch/imu_calib/tree/master) ([details](../overview/references.md#dpkoch-imu-calib-source))
- [apriltag_ros](https://github.com/christianrauch/apriltag_ros/tree/e109dea361900bdb2fd36d7ce49088eecce04196) ([details](../overview/references.md#christianrauch-apriltag-ros-source))
- [apriltag_msgs](https://github.com/christianrauch/apriltag_msgs/tree/84bd66c0120f340365437929d564ef390513387d) ([details](../overview/references.md#christianrauch-apriltag-msgs-source))
- [MoveIt 2 tutorials](https://github.com/moveit/moveit2_tutorials/tree/20be39797b17e460fda48975a0a8ee25f8ad87ac) ([details](../overview/references.md#moveit2-tutorials-source))
- [Slamtec lidar driver](https://github.com/Slamtec/sllidar_ros2/tree/32cf77558433f746f77b34d30fecdb0dc4d0ccfd) ([details](../overview/references.md#slamtec-sllidar-ros2-source))
- [YDLIDAR driver](https://github.com/YDLIDAR/ydlidar_ros2_driver/tree/91e86db0d0197ffa6bd28f817b2b09756beff0a6) ([details](../overview/references.md#ydlidar-ros2-driver-source))
- [YDLIDAR library](https://github.com/YDLIDAR/YDLidar-SDK/tree/b73fe49eafde0b5e8e09c2c747db2d9e5f79c4f8) ([details](../overview/references.md#ydlidar-sdk-source))
- [Orbbec camera driver](https://github.com/orbbec/OrbbecSDK_ROS2/tree/main) ([details](../overview/references.md#orbbec-sdk-ros2-source))
- [Community copy of the camera driver](https://github.com/SaiOogcn/dev_ws_DanZhao) ([details](../overview/references.md#saioogcn-aurora-930-driver-copy))
- [Community copy with the camera library 1.1.22](https://github.com/gitwangkai/Haier_robot_ws) ([details](../overview/references.md#gitwangkai-aurora-930-library-copy))
- [OriginCar X5 code](https://github.com/HUAT-IAE-OriginCar/OriginCar_X5) ([details](../overview/references.md#origincar-x5-source))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
