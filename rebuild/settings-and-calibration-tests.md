<!--
title: "Settings and calibration: tests"
description: "How to prove that your settings files equal the robot's -- hashes for the files that programs write, value sums for the others, a test of the motion sensor's calculation, and checks on the robot."
part: rebuild
status: draft
order: 46
group: Settings, files and tools
-->
# Settings and calibration: tests

These tests tell whether your settings files hold what the robot's hold. A wrong key or number in them rarely shows an error: the program just runs with another value, and you see it only when the robot moves strangely. So test the files before the first start. All tests but the last group need only a computer with Python and `PyYAML`. Two kinds of file need two kinds of proof, because a program writes a file always in the same form and a person does not.

The expected results were worked out from the original files of the examined robot. The tests on the robot were not tried.

Read first: [settings and calibration](settings-and-calibration.md), which lists the files and says where the keys of each stand.

## How the tests are ordered

Begin with the files, then test the calculation if you wrote one, and look at the running robot last. If a file fails, correct it before you go on, because every later test rests on it. A calibration that you measured on your own robot must *not* pass a hash test: its numbers are yours. Test the form with the examined robot's numbers first, and put your own in afterwards.

## Files written by a program

A file that a program writes always looks the same for the same values. So its hash, a check sum over all its bytes, tells at once whether a single letter differs. Write the files with `yaml.dump` and compare:

| Test | Expected |
|---|---|
| Write the keys and values of the tables on [camera calibrations](camera-calibrations.md) with `yaml.dump`: the five distance files, the three grip files, the three `roi` files with `x_max`, `x_min`, `y_max`, `y_min` | the SHA-256 of each of these eleven files is that in [workspace-file-hashes.txt](../evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt); sizes 48 to 129 bytes |
| Write `lab_config.yaml` in [its form](file-formats.md#color-limits) with your own limits, and read it back with `yaml.safe_load` | under `lab` the lists `Mono` and `Stereo`, each color with `max` and `min` of three whole numbers; no hash to compare, because the published limits are rounded |
| [`compare_parameters.py`](settings-and-calibration.md#compare-yours-with-the-originals) with the published print twice | `26 nodes, 387 values expected`, nothing else |

How this is known: measured, from the files of the robot.

## Files written by a person

These files have remarks and an order of their own, so their hashes never match a copy. What counts is their values. This program sorts all values of a file and takes a sum of them. Give it the paths of your files:

```python
import hashlib, sys, yaml

def flat(tree, before=""):
    for key, value in tree.items():
        if isinstance(value, dict):
            yield from flat(value, before + str(key) + ".")
        else:
            yield before + str(key), value

def plain(value):
    if isinstance(value, list):
        return [plain(v) for v in value]
    if isinstance(value, str) and value[:1].isdigit() and "e" in value:
        return float(value)                         # PyYAML takes 1e-9 for text, ROS 2 for a number
    return value

def value_sum(path):
    tree = yaml.safe_load(open(path, encoding="utf-8"))
    if isinstance(tree, list):                      # mapping_rules.yaml
        tree = dict(enumerate(tree))
    lines = [f"{k}={plain(v)!r}" for k, v in flat(tree)
             if k.split(".")[-1] not in ("use_sim_time", "debug_out_file")]
    return len(lines), hashlib.sha256("\n".join(sorted(lines)).encode()).hexdigest()[:16]

for path in sys.argv[1:]:
    print(*value_sum(path), path.split("/")[-1])
```

It leaves out `use_sim_time`, which is false or missing everywhere, and `debug_out_file`, a placeholder path. For each file it prints the number of values, the sum and the name. The originals give:

| File | Values | Sum |
|---|---|---|
| `servo_controller.yaml` | 105 | `2af8cb1fc75159e2` |
| `ekf.yaml` | 37 | `af396f72104e5e0a` |
| `init_pose.yaml` | 9 | `1bb77c5041c8b25f` |
| `lidar_filters_config.yaml` | 7 | `13cea3b04e541cc2` |
| `usb_cam_param.yaml` | 21 | `231ad6442c7fe774` |
| `slam.yaml` | 52 | `04f57dbae2bef60d` |
| `nav2_params.yaml`, with the original's [misplaced block](mapping-and-navigation-setup.md#the-two-obstacle-maps) | 145 | `a1439792f4f85186` |
| `nav2_controller_teb.yaml` | 97 | `d8bff0321bbe2872` |
| `nav2_controller_dwb.yaml` | 53 | `25da61ecb6478a5c` |
| `roi.yaml` | 12 | `43a665c0ff32f5fc` |
| `calibrate_params.yaml`, which nothing reads | 2 | `e87edc59781402df` |
| `mapping_rules.yaml`, which nothing reads | 20 | `3f4191e82788c925` |

`camera_info.yaml` has 16 values and no sum here, because its numbers are published rounded and yours must be measured anyway. If the number of values fits but the sum does not, look for a wrong type first, because `1` for `1.0` changes the sum. If you repair the local map in `nav2_params.yaml` as the linked page advises, compare first and repair afterwards. The repaired file has 152 values and the sum `3c9490e8a79df672`.

You can also hold these files against the [print of the running robot](../evidence/2026-12-29-computer-and-container/ros-parameters.txt) before you have a robot of your own. Every value of `servo_controller.yaml`, `init_pose.yaml` and `lidar_filters_config.yaml` stands in it. Of `ekf.yaml` eight are missing there, besides the placeholder path, because the running filter did not list them: `control_config`, `acceleration_limits`, `deceleration_limits`, `acceleration_gains`, `deceleration_gains`, `imu0_nodelay`, `odom0_pose_use_child_frame` and `stamped_control`. In the print the motion's name in `init_pose.yaml` is `init`, and `namespace/` is gone from the frames, because the launch files put them in.

One text file is written by a person and still has a hash to compare with: `call.bnf`, if you [follow its original order](file-formats.md#the-phrases-of-the-original).

How this is known: worked out from the robot's files. Copies of all of them, written by somebody who had only this spec and Nav2's public files, gave the same sums; for the repaired file no original exists.

## The two modules config.py

Two settings files are Python programs and need another test. For the leg joints, save this as `leg_joints.py` and start it with the path of your file. It takes a sum over the seven entries of joints 1 to 18:

```python
import hashlib, runpy, sys

servos = runpy.run_path(sys.argv[1])["SERVOS"]
keys = ("name", "id", "center", "ticks", "direction")
text = "\n".join(" ".join([str(n)] + [str(servos[n][k]) for k in keys]
                          + ["%.12f" % servos[n][k] for k in ("max_radians", "offset")]) for n in range(1, 19))
print(hashlib.sha256(text.encode()).hexdigest()[:16])
```

The original gives `8d389064c37ae47d`. This test matters more than the others, because a wrong direction or servo number here sends a leg the wrong way. If everything else is right and the sum is not, look at `max_radians`: it must be 240 degrees with all digits, 4.1887902047863905, and not a rounded 4.1887902. The rounded number moves a count by one at about one angle in 9000. How to test the settings of the language models is on [voice helpers](maker-libraries-voice-helpers.md#check-your-copy).

How this is known: the program was run with the robot's file and with a copy written from this spec; both gave this sum.

## The calculation of the motion sensor

If you write `do_calib` again, test its arithmetic with made-up readings. Give your calculation each of these raw readings (m/s2) twice:

| Position | Reading x, y, z |
|---|---|
| `X+` | 10.0, 0.1, -0.2 |
| `X-` | -9.6, 0.1, -0.2 |
| `Y+` | 0.2, 9.9, -0.2 |
| `Y-` | 0.2, -9.7, -0.2 |
| `Z+` | 0.2, 0.1, 9.7 |
| `Z-` | 0.2, 0.1, -10.1 |

The result must be `SM` = 1.000679, 0, 0, 0, 1.000679, 0, 0, 0, 0.990571 and `bias` = 0.200136, 0.100068, -0.198114. The formula then turns the first reading into (9.80665, 0, 0). With fewer than 12 readings, or a position without one, the calculation must refuse. Then give it an output file in a folder that does not exist. Your copy must report the failure, which the original [does not](small-devices-integration.md#oddities-of-the-two-programs).

How this is known: worked out with the formula of the original's source.

## On the robot

These last tests need the robot standing on a level floor with its programs running (not tried on the robot):

| Test | Expected |
|---|---|
| `compare_parameters.py` with your print | only the [exceptions named there](settings-and-calibration.md#compare-yours-with-the-originals) |
| Start by hand a program that by its own page moves nothing, and look for its name with `ros2 node list`. Most programs move the robot, so try those only on a stand | the name in the [table of node names](settings-and-calibration-programs-by-hand.md#look-up-a-program-by-its-node-name) |
| Look at `/imu_corrected` | it passes the [limits for a good result](settings-and-calibration.md#when-the-result-is-good) |
| Change `lower_threshold` in `lidar_filters_config.yaml` to 0.3, start the programs again, and ask `ros2 param get /scan_to_scan_filter_chain filter1.params.lower_threshold` | 0.3 |

The last test shows that your programs read the file which you edit. Support the body and the arm before the new start, because [the legs and the arm move](../software/operations.md#start-the-robots-programs-again). Change the number back afterwards.

**Next:** [camera calibrations](camera-calibrations.md#check-your-copy), whose tests of colors and distances follow these, or [acceptance tests](acceptance-tests.md) for the whole robot.

## Open questions

No test here is missing a result. What is open is only the group on the robot, which nobody has done.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **On the robot:** do the second and the third test on the examined robot and enter what you saw.

</details>

## References

<!-- BEGIN GENERATED references -->
_Nothing cited yet._

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
