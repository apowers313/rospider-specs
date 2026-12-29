<!--
title: "Third-party software: editor, picture marking, ROS 1"
description: "The rest of the source of others on the robot -- the text editor and its add-ons, the program for marking training pictures with its two edits, the shell's look and the unused ROS 1 folder, each with its commit."
part: rebuild
status: draft
order: 35
group: The computer and its software base
-->
# Third-party software: editor, picture marking, ROS 1

These programs of others serve people at a screen, or nobody. They are a text editor with its add-ons, a program that marks things in training pictures, the look of the command line, and an unused copy of ROS 1. The robot walks, sees and maps without any of them, so you need this page only for an exact copy of the software, or if you train your own detection models. For that work remember `roLabelImg`, which is the one item worth keeping.

This page rests on the Git records and files of the examined robot, read on 2026-12-29. The projects were fetched at these commits on a PC, but none was built. The packages that the robot does use are on [third-party software](third-party-software.md).

## How to use the list

Each row of the first table names a folder, the public project it came from and the exact commit. Fetch a project as on [third-party software](third-party-software.md#the-projects-and-their-commits), with the name, the address and the commit of its row. None of them is a ROS 2 package in a workspace that the robot searches, so `colcon` does not build them. Unless a row says otherwise, the folders lie in the container.

| Where | What it is | Version | Use |
|---|---|---|---|
| `~/third_party_ros2/YDLidar-SDK` | [library of another make of lidar](../overview/references.md#ydlidar-sdk-source) | `b73fe49eafde0b5e8e09c2c747db2d9e5f79c4f8`, unchanged | only for `ydlidar_ros2_driver` |
| `~/third_party_ros2/neovim` | text editor, <https://github.com/neovim/neovim> | `17f3a3ae31d91944a5a4e56aa743745cff7fdf07` of 2023-12-02, unchanged | started by the words `vi` and `vim` |
| `~/.local/share/nvim/plugged` | nine add-ons of the editor | [listed below](#the-add-ons-of-the-editor), unchanged | comfort |
| `~/.nvm` | [version manager of Node.js](https://github.com/nvm-sh/nvm), 194 MB with the versions it fetched | 0.39.7, `bab86d5de571015b63fd8fc30b47bbe072a1290e` | for `coc.nvim` (inferred) |
| `~/.zsh/plugins/powerlevel10k` | [look of the shell's prompt](../overview/references.md#romkatv-powerlevel10k-source) | `0cc19ac2ede35fd8accff590fa71df580dc7e109` | comfort; without it the shell's start file prints an error |
| `~/noetic_ws` | the core of ROS 1 Noetic, 230 MB, built from 2024-02-29 to 2024-03-24 | [see below](#ros-1) | none |
| `~/kinematics` | an older arm library for another robot, compiled | -- | none |
| `~/third_party_ros2/yolo`, `~/third_party_ros2/data` | the maker's folders for training and converting detection models | -- | see [detection models](software-without-source.md#detection-models) |
| `/home/ubuntu/software/roLabelImg` on the computer, shared with the container | [program for marking turned boxes on pictures](../overview/references.md#cgvict-rolabelimg-source) | `316da904960259ce9e68030505797bbbe2fad531`, [edited in two files](#rolabelimg) | for making training pictures |
| `/usr/local` on the computer itself | sample programs of YDLidar-SDK (`et_test`, `gs_ota`, `gs_test`, `lidar_c_api_test`), of the AprilTag library (`apriltag_demo`, `opencv_demo`), and `nvim` | not recorded | none; left from the image of another robot (inferred) |

How this is known: the Git records of these folders, read on 2026-12-29; the owners of the sample programs from the names of the public samples (inferred).

## roLabelImg

The maker's two edits only make this program run with a newer Python. In `libs/canvas.py` the coordinates given to `drawRect` and `drawLine` are turned into whole numbers. In `roLabelImg.py` a missing list of recent files counts as an empty one.
The maker left the old lines as comments, so these commands do that too. Run them once, in the folder of the project:

```sh
sed -i -E -e 's/^( +)(p\.drawRect\()(leftTop\.x\(\)), (leftTop\.y\(\)), rectWidth, rectHeight\)$/\1\2int(\3), int(\4), int(rectWidth), int(rectHeight))\n\1# \2\3, \4, rectWidth, rectHeight)/' \
  -e 's/^( +)(p\.drawLine\()(leftTop\.x\(\)),(rightBottom\.y\(\)),(rightBottom\.x\(\)),(leftTop\.y\(\))\)$/\1\2int(\3), int(\4), int(\5), int(\6))\n\1# \2\3,\4,\5,\6)/' libs/canvas.py
sed -i -E "s/^( +)(self\.recentFiles = list\(settings\.get\('recentFiles')(, \[\])\)\)$/\1# \2\3))\n\1\2) or [])/" roLabelImg.py
```

The project itself is a program for Python with PyQt5 and lxml. Its other files are the public ones.

How this is known: the robot's files, compared with the public project.

## The editor and its add-ons

The editor `neovim` is built apart from ROS: in its folder run the project's `make`, then `make install`. It needs `make`, `gettext`, `curl` and `unzip`. The project's own page asks for `ninja` too, but the container has none and the robot's copy was built with `make`.

### The add-ons of the editor

The editor's plug-in manager fetched nine add-ons, each from a project on <https://github.com>. None matters to the robot.

<details>
<summary>The 9 add-ons of neovim with their commits</summary>

| Folder | Project on <https://github.com> | Commit |
|---|---|---|
| `coc.nvim` | `neoclide/coc.nvim` | `0ce9a96b95e5d88181b0bed26f40922d1bf65b90` |
| `indentLine` | `Yggdroot/indentLine` | `b96a75985736da969ac38b72a7716a8c57bdde98` |
| `nerdcommenter` | `scrooloose/nerdcommenter` | `e361a44230860d616f799a337bc58f5218ab6e9c` |
| `nerdtree` | `preservim/nerdtree` | `f3a4d8eaa8ac10305e3d53851c976756ea9dc8e8` |
| `nerdtree-git-plugin` | `Xuyuanp/nerdtree-git-plugin` | `e1fe727127a813095854a5b063c15e955a77eafb` |
| `tagbar` | `majutsushi/tagbar` | `12edcb59449b335555652898f82dd6d5c59d519a` |
| `vim-airline` | `vim-airline/vim-airline` | `d9f42cb46710e31962a9609939ddfeb0685dd779` |
| `vim-airline-themes` | `vim-airline/vim-airline-themes` | `a9aa25ce323b2dd04a52706f4d1b044f4feb7617` |
| `vim-monokai` | `crusoexia/vim-monokai` | `6b6c2b698e94d0af8d8f2307be01571ab8b7b74f` |

</details>

How this is known: the Git records of the folders, and makefiles, not files of `ninja`, in the editor's folder `.deps/build`.

## ROS 1

ROS 1 is the predecessor of ROS 2. The folder `noetic_ws` holds its core, but no shell and no program uses it, so leave it out.

It was made by the classic way of building ROS 1 from source: a list `noetic-core.rosinstall`, sources in `src`, and the folders `build_isolated`, `devel_isolated` and `install_isolated` of `catkin_make_isolated`.
One package, `rosconsole`, does not come from the list but from <https://github.com/lucasw/rosconsole>, commit `34be43568580680bae59f5f3e52ee7e980211d46`.

<details>
<summary>The 15 compiled libraries in noetic_ws</summary>

`class_loader`, `cpp_common`, `message_filters`, `rosbag`, `rosbag_storage`, `rosconsole`, `rosconsole_bridge`, `roscpp`, `roscpp_serialization`, `roslib`, `roslz4`, `rospack`, `rostime`, `topic_tools` and `xmlrpcpp`.

</details>

How this is known: the list of the libraries from `container-compiled-libraries.txt`, and the Git record of `rosconsole`.

## Check your copy

You can prove your copies without the robot. After you have fetched a project, `git status --short` in its folder prints nothing, and after the two edits it names `libs/canvas.py` and `roLabelImg.py` alone. The two edited files must have the SHA-256 values in the table on [third-party software](third-party-software.md#compare-the-files).

How this is known: the same edits, run on the public files on a PC, gave the robot's checksums.

**Next:** [software without source](software-without-source.md#detection-models), which says what the marked pictures are for.

## Open questions

Nothing on the robot waits for these answers. They would only make a copy more exact.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The editor and its add-ons:** `nvim --version` in the container gives neovim's version and build type; the file `cmake.config` or `build/CMakeCache.txt` its options.
- TODO(robot-on): **How to use the list:** `ls -la /usr/local/bin /usr/local/lib` on the computer itself; the reading of 2026-12-29 ends after 80 lines. Read also which Node.js versions `~/.nvm/versions` holds in the container.
- TODO(robot-on): **ROS 1:** the text of `~/noetic_ws/noetic-core.rosinstall`, if somebody wants to build that folder again.

</details>

## References

<!-- BEGIN GENERATED references -->
- [YDLIDAR library](https://github.com/YDLIDAR/YDLidar-SDK/tree/b73fe49eafde0b5e8e09c2c747db2d9e5f79c4f8) ([details](../overview/references.md#ydlidar-sdk-source))
- [powerlevel10k](https://github.com/romkatv/powerlevel10k/tree/0cc19ac2ede35fd8accff590fa71df580dc7e109) ([details](../overview/references.md#romkatv-powerlevel10k-source))
- [roLabelImg](https://github.com/cgvict/roLabelImg) ([details](../overview/references.md#cgvict-rolabelimg-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
