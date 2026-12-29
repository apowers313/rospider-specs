<!--
title: "Camera driver: start, pictures and faults"
description: "How to write the depth camera's driver again -- its steps at the start, what it publishes for each set of pictures, the layout of the points, what each fault does, and tests with expected results."
part: rebuild
status: draft
order: 16
group: Hardware
-->
# Camera driver: start, pictures and faults

The camera driver asks the [depth camera](../hardware/depth-camera.md) for pictures and publishes them on topics (named streams of ROS 2 messages). Every vision program of the robot works with what it sends. It comes ready-made from the camera's manufacturer, Deptrum, so **build it as it is and you do not need this page** ([how](lidar-and-camera-integration.md#build-the-camera-driver)). Read on if you write another driver, or want to know why a picture looks as it does or why one is missing. Remember one thing: a camera that refuses one setting also misses all settings after it, and the driver goes on as if nothing had happened.

This page rests on the driver's public source, whose files are the robot's, and on the log of one start of the examined robot. None of the faults was provoked. What happens between the library and the camera is on [depth camera library](depth-camera-library.md).

The drawing shows what the driver does once and what it repeats.

```mermaid
flowchart TB
  start["Read the parameters"] --> open["Open the camera,<br/>choose the picture size"]
  open --> set["Hand over the settings"]
  set --> cal["Read the lens values,<br/>publish one frame"]
  cal --> wait["Wait for a set of pictures"]
  wait --> pub["Publish color, depth,<br/>points and lens values"]
  pub --> wait
  wait -->|"camera plugged in again"| set2["Hand over the<br/>settings again"]
  set2 --> wait
```

## How one set of pictures becomes messages

The camera takes a color picture and an infrared one at nearly the same moment and works out the distances itself. The library collects what belongs together, stamps the set with the computer's clock and hands it to the driver. The driver turns the color picture into the form that ROS programs expect and passes the distances on as they are. It gathers the points at the beginning of one long list, and last it publishes the values of both lenses. Then it waits for the next set.

This has two consequences. All messages of a set carry the same time, so a program can pair them by it. And the number of valid points in a point message changes from set to set, although the message is always equally long.

How this is known: the driver's public source ([Aurora 930 driver source](../overview/references.md#deptrum-aurora-930-ros2-driver-source) file `ros2_device.cc`).

## At the start

Before the first picture the driver goes through these steps once, in this order:

1. Read all parameters, and create the topics that the switches allow. A later `ros2 param set` changes nothing. The program names its node `aurora` and its topics without a leading slash (`rgb/image_raw`), so the namespace `aurora` of the launch file gives them their full names.
2. If no camera is there, wait in steps of a second until the library reports that one was plugged in, and end after 30 seconds.
3. Open the first camera, or the one with the wanted serial number or USB path. Ask for its picture sizes and choose number `resolution_mode_index`: 0 is 320 x 200, 1 is 480 x 300, 2 is 640 x 400, the same for color and depth. The driver does not check the number, so give no other.
4. If `update_file_path` is not empty, write that file into the camera as firmware and end. **Leave it empty;** see the [hazard](../hardware/depth-camera.md#settings).
5. Hand the camera its settings, in this order: mirroring, exposure (automatic exposure off first), gain, noise threshold, depth correction, alignment, nearest and farthest depth, projector, sign of life off.
6. Set the picture rate. A value other than 5, 10, 12 or 15 ends the program.
7. Read the calibration of both lenses, publish the frame `rgb_camera_link` once on `/tf_static`, and start the combined stream of color, depth and infrared, with colored points.

One setting is left to chance: the driver never gives the mirroring switch a value before it uses it. Set it to "off" in a program of your own.

### What the switches change

The parameters that the maker's launch file gives are on [lidar and depth camera integration](lidar-and-camera-integration.md#arguments-of-the-camera). Some of them decide which topics exist at all:

- **A picture topic** is there only if its own switch is on: `rgb_enable`, `depth_enable`, `ir_enable`, `point_cloud_enable`.
- **The infrared lens values** are there if any of depth, infrared or points is on.
- **`rgbd_enable` false** makes the pictures come as separate streams, and the points have no color. A point then takes 16 bytes instead of 32, and the message names only the fields `x`, `y` and `z`.
- **`exposure_enable` false** switches the automatic exposure on, while `gain_enable` false leaves the gain as it is.
- **`boot_order` above 1,** for a second camera, puts `_` and that number behind both frame names in the messages.

### When a step fails

Not every fault ends the program. The table says which do:

| What goes wrong | What the driver does |
|---|---|
| no camera within 30 seconds, none that opens, or none with the wanted serial number or USB path | ends with exit code 255 |
| a wrong picture rate, or a firmware file that the camera refuses | ends with exit code 255 |
| the calibration cannot be read | ends with the library's error number |
| the stream cannot be created or started | prints an error and stays: node and topics are there, but no message ever comes |
| exposure outside 1 to 31, gain outside 10 to 159, or noise threshold outside 30 to 400 | warns, leaves this setting as it was in the camera, and goes on with the next |
| the camera refuses mirroring, exposure, gain or noise threshold | warns, leaves out all settings after this one, and goes on |

The last row is the treacherous one. Alignment and the depth limits come later in the order, so after such a warning the depth picture may not lie over the color picture. Look for `set device params error` in the driver's output if points and colors do not fit (inferred).

A driver that stays without its stream is easy to mistake for a camera that is only slow. So let a driver of your own end with an error in that case, or start the stream again.

How this is known: the same source, files `aurora900_ros2_device.cc`, `ros2_device.cc` and `camera_parameters.cc`. Steps 1 to 7 were also seen in the log of 2026-12-28.

## For each set of pictures

After the start a loop runs, at most `ir_fps` times a second:

1. Wait up to 2 seconds for a set of pictures. On an error or a gap print a message and try again, after 2 more seconds if the camera is gone. A camera that comes back is opened again by the library, and the driver hands it the settings of step 5 above anew, but not the picture rate of step 6.
2. Take the time that the library gives with each picture, in whole milliseconds, as `header.stamp`. It is the computer's clock at the moment when the set had arrived, not a time from the camera ([how the library sets it](depth-camera-library.md#the-picture-message-rr)). A color and a depth picture of one set carry the same time.
3. Turn the color picture from NV12, the form in which the camera sends it, to `bgr8` and publish it with frame `rgb_camera_link`.
4. Publish depth as 16-bit whole numbers in millimeters, low byte first, 0 for no reading, labeled `mono16`, with frame `depth_camera_link`.
5. Publish the points with frame `depth_camera_link`, laid out as told below.
6. Publish both `camera_info` messages, first the infrared lens's, with the time of the last picture. The distortion model is `plumb_bob` with k1, k2, p1, p2, k3; `k` and `p` from the lens's focal length and center; `r` the unit matrix. That of the infrared lens goes out even with `ir_enable` false.

The pictures are not corrected for lens distortion.

### The point message

The point message is one long list with a place of 32 bytes for each pixel, so rows x columns places. Its height is 1 and `is_dense` is true. Write the points with z above 0 one after another, and leave the places after the last point 0. A place is laid out like this:

| Bytes | What |
|---|---|
| 0 to 3, 4 to 7, 8 to 11 | x, y, z in meters, 32-bit floating point |
| 12 to 15 | 0 |
| 16, 17, 18, 19 | blue, green, red, 0 |
| 20 to 31 | 0 |

The message names four fields, all 32-bit floating point with count 1: `x`, `y`, `z` at 0, 4, 8 and `rgb` at 16.

## At the end

On Ctrl+C the driver finishes the set in hand, stops the stream, and closes the camera. Two kinds of log stay behind in `log_dir`: the driver's own files, which begin with `deptrum_ros_driver_`, and the library's `deptrum-stream.log`. They grow without limit, so empty that folder from time to time.

How this is known: the same source as above. The opening after a break was also seen in the log of 2026-12-28.

## Check your copy

Tests 3 to 5 on [lidar and depth camera integration](lidar-and-camera-integration.md#check-your-copy) hold for a driver of your own too. Run three more (not tried on the robot):

1. Start it without a camera. It must wait, and end after 30 seconds with exit code 255.
2. Start it with `ir_fps` 11. It must end with exit code 255 and publish no picture.
3. Start it with `rgbd_enable` false. The point message must have `point_step` 16 and the three fields `x`, `y` and `z`.

The robot must be supported as told there if you have to stop and start its own programs for this.

**Next:** [depth camera library](depth-camera-library.md), for what goes over the USB cable, or back to [lidar and depth camera integration](lidar-and-camera-integration.md#where-the-lenses-are), to place a pixel in the room.

## Open questions

What the driver does is read, not tried, so the faults are the uncertain part.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **When a step fails:** start the driver with `ir_fps` 11 and note its output and exit code. Then pull the camera's plug for 5 seconds while it runs, and note which settings it hands over again.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-ros2-driver-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
