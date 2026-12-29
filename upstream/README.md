# Upstream

Unchanged copies of the message and service definitions that Hiwonder publishes for the ROSpider: 90 files in seven
folders, one for each ROS 2 package. They come from [Hiwonder's code](../overview/references.md#maker-code), branch
Jetson_Nano_ROS2, commit 0df6245, and are under the MIT license, copyright 2026 Hiwonder, which lies as `LICENSE` in
every folder. The package `large_models_msgs` names Apache-2.0 for itself; its own license file lies beside as
`LICENSE.Apache-2.0`. Nothing here is edited, and nothing is copied from the robot's own storage.

| Folder | Folder in Hiwonder's repository | Files | Same as on the examined robot |
|---|---|---|---|
| [kinematics_msgs](kinematics_msgs) | src/driver/kinematics_msgs | 18 | all |
| [servo_controller_msgs](servo_controller_msgs) | src/driver/servo_controller_msgs | 4 | all |
| [ros_robot_controller_msgs](ros_robot_controller_msgs) | src/driver/ros_robot_controller_msgs | 17 | all |
| [arm_kinematics_msgs](arm_kinematics_msgs) | src/driver/arm_kinematics_msgs | 10 | all |
| [interfaces](interfaces) | src/interfaces | 29 | all |
| [large_models_msgs](large_models_msgs) | src/large_models/large_models_msgs | 10 | 7. The robot has no `Tools.msg` and no `SetTools.srv`, and its `SetModel.srv` ends before the last two fields of the request, `enable_search` and `enable_think` |
| [xf_mic_asr_offline_msgs](xf_mic_asr_offline_msgs) | src/xf_mic_asr_offline_msgs | 2 | all |

The comparison was made with the SHA-256 value of every file
([list from the robot](../evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt)). The build files of
the packages are not here; [interface definitions](../rebuild/interface-definitions.md) says what they must hold, and
gives every field with its unit and meaning. See also the [notice](../NOTICE.md).
