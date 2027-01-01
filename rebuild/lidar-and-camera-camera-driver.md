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

This page rests on the driver's public source, whose files are the robot's, and on its output at three starts on the examined robot. After one of them the camera dropped off USB twice. What a program without the driver meets comes from other programs, which used version 1.1.19 of the camera's library. None of the faults was provoked. What happens between the library and the camera is on [depth camera library](depth-camera-library.md).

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

**Look for the line `recv first frame time is` in the output.** The library writes it when the first set of pictures arrives. It is marked `ERR`, but it is good news. The number behind it is the computer's clock in milliseconds since 1970, not a duration. If the line is missing some seconds after the start, the camera is probably not delivering (inferred).

**Give the camera about 2 seconds.** In two starts of the maker's driver the first picture came 1.9 and 2.2 seconds after the library had opened the USB device. Most of that goes into steps 3 to 7. Once the stream was started, the picture took only 0.3 to 0.8 seconds. The program itself needs time before it opens the camera, above all when all of the robot's programs start together: on the library's own clock the first picture came after 3.6 to 7.6 seconds. Another program on library 1.1.19, which sets less, had its first picture after 1.2 to 1.3 seconds. So do not report a missing camera before about 10 seconds have passed (proposal).

How this is known: the same source, files `aurora900_ros2_device.cc`, `ros2_device.cc` and `camera_parameters.cc`. Steps 1 to 7 were also seen in the log of 2026-12-28. The line of the first picture was seen with library 1.1.22 [under the maker's system](../evidence/2026-12-28-camera-lost-on-usb/README.md) and with 1.1.19 under another. [One of five starts](../evidence/2026-12-30-camera-library/README.md) with 1.1.19 gave a picture without the line, but that program was ended 2 seconds later. The times are from [three starts of the maker's driver](../evidence/2026-12-28-camera-start/README.md) and, under [another system than the maker's](../overview/as-examined.md#readings-under-another-system), from the other four of those five.

## For each set of pictures

After the start a loop runs, at most `ir_fps` times a second:

1. Wait up to 2 seconds for a set of pictures. On an error or a gap print a message and try again, after 2 more seconds if the camera is gone. A camera that comes back is opened again by the library, and the driver hands it the settings of step 5 above anew, but not the picture rate of step 6.
2. Take the time that the library gives with each picture, in whole milliseconds, as `header.stamp`. It is the computer's clock at the moment when the set had arrived, not a time from the camera ([how the library sets it](depth-camera-library.md#the-picture-message-rr)). A color and a depth picture of one set carry the same time.
3. Turn the color picture from NV12, the form in which the camera sends it, to `bgr8` and publish it with frame `rgb_camera_link`.
4. Publish depth as 16-bit whole numbers in millimeters, low byte first, 0 for no reading, labeled `mono16`, with frame `depth_camera_link`.
5. Publish the points with frame `depth_camera_link`, laid out as told below.
6. Publish both `camera_info` messages, first the infrared lens's, with the time of the last picture. The distortion model is `plumb_bob` with k1, k2, p1, p2, k3; `k` and `p` from the lens's focal length and center; `r` the unit matrix. That of the infrared lens goes out even with `ir_enable` false.

The pictures are not corrected for lens distortion.

**All of this happens in one thread, and every message goes out reliably with a queue of 1.** The driver does not ask whether anybody listens, so it builds even the 8192000 bytes of the points for nobody. And because ROS 2's Fast DDS layer by default sends inside the thread that publishes, one slow reader can hold up all streams (inferred). On another ROSpider they [fell to 1.2 messages a second](../overview/known-problems.md#one-slow-reader-can-slow-every-camera-stream) while a second computer read the pictures. In a driver of your own, build a message only if its topic has a subscriber, and give the points a thread of their own (proposal).

How this is known: the same source, function `FramePublisherThread`; the sending from the [rmw_fastrtps source](../overview/references.md#ros2-rmw-fastrtps-source) section "Change publication mode"; the 1.2 from [another team's measurements](../overview/references.md#rospider-2nd-robot-measurements) section 13. None of it was tried on the examined robot.

### When the camera drops off USB

The camera can vanish from USB for a moment and come back, and on the examined robot it did so twice within 7 seconds. The driver recovered both times by itself, in the same process. New pictures came 2.0 and 2.3 seconds after the loss. In the driver's output a loss looks like this, from top to bottom:

| Text in the output | What it means |
|---|---|
| `DeviceConnectedCallback type:2` | the camera is gone |
| `StopDevice start`, `StopDevice end` | the library closes it |
| `DeviceConnectedCallback type:1` | the camera is back |
| `RestartDevice start`, `RestartDevice end` | the library opens it again |
| `[hot plug]reset device parms` | the driver hands over the settings again |
| `Get frames error,139280` | the wait for a set ended without one, shortly before or after the line above |
| `recv first frame time is` | the first new picture; marked `ERR`, but no fault |

**Search for 139280 if you want to count such losses.** `Device disconnect!` did not appear in either of them, because the library returned hexadecimal 22010 and not the code that stands for a camera that is not open ([codes](depth-camera-library.md#take-the-pictures)). What comes when the camera stays away for longer was not seen.

**The first pictures come before all settings are in place again.** After both losses the first new picture was there 0.8 and 0.7 seconds before the driver had handed over its last setting, the sign of life. Only exposure, gain and sign of life write a line of their own (`set exposure value 10succeed`, `current gain value is 10`, `SetHeartbeat`); the others follow from the source. Whether these early pictures look different was not examined. So let a program that measures skip the first second of pictures after a gap.

**In a program of your own, call `RegisterDeviceConnectedCallback`,** because this call switches on the library's recovery. Without it you must do the work yourself: note the time of the last set, and after some silence stop the stream, close the camera and open it again. A program without the call was watched in five such losses. No picture came in the 5 to 6 seconds before it closed the camera, even when the camera was back on USB within the same second. In four of the five the first picture came 2.4 to 2.6 seconds after the close, one second of which was a wait of the program's own. In the fifth the camera kept falling off, and it took 6.6 seconds.

**Closing and opening again is all it takes.** Neither the program nor the computer had to be started anew. It also works in ordinary use: in half an hour the same program opened the camera 14 times, eight of them after an ordinary stop, and got a picture each time. So a program may close the camera while nobody needs pictures.

The library gave that program no code for a lost camera, only time without pictures. Its own log says more, if you let it write errors:

| Text in the library's log | When it came |
|---|---|
| `Load to end is err!!!!` | at the loss itself, in four of the five, and in both under the maker's driver |
| `GetDeviceList 1 size: 0`, up to `5 size: 0` and `return` | each time the kernel has announced the camera again. The library looks for it up to five times, 0.1 seconds apart, and then gives up |
| `bulk_transfer failed. -4` | when the program stops or closes the lost camera. -4 is most likely the USB library's "no such device" (inferred) |
| `0x20010, StopStream failed! try again 1`, up to 3, then `StopStream error` | the same. 20010 is "transfer failed" in the header files |

**One line `GetDeviceList 1 size: 0` is no fault.** The first look was empty in all 18 cases, as if the list were filled a moment later. In twelve of them no second line came, so the second look most likely found the camera (inferred). In the other six all five looks were empty, and each time the camera had dropped off USB again. So if your program asks for the list right after the camera was plugged in, ask again after 0.1 seconds before you believe an empty one (inferred).

**Do not be afraid to stop a lost camera.** All three tries together took at most 4 ms, so the program does not hang there. Under the maker's driver the library itself closes the camera. Then only two lines `bulk_transfer failed. -4` came, after about half a second. For a quicker notice than the silence, watch whether the computer still lists the USB device 3251:1930 (proposal).

How this is known: [the driver's output of 2026-12-28](../evidence/2026-12-28-camera-lost-on-usb/README.md), with library 1.1.22 and the maker's system; [the other program's of 2026-12-31](../evidence/2026-12-31-camera-lost-on-usb/README.md), with library 1.1.19 and another system. The 14 openings and the 18 looks are in [the same program's output of half an hour](../evidence/2026-12-31-camera-reopened/README.md), on battery. That the call makes the difference was read in the library's machine code, version 1.1.19. That version was not tried with the call.

### The counters of the camera

Each time the library opens the camera, it writes a line with counters that the camera reports. Most likely they are its answer to the question [`DB`](depth-camera-library.md#messages-to-leave-out-at-first) (inferred). On the examined robot the line read:

```text
doe_broken:0 ito_support:1 crash_count:0 wdt_count:1 hard_reset_count:1 heart_boot_count:0 boot_total:42
```

**Keep this line when you look for the cause of gaps in the pictures.** It read the same at two starts of the driver and after the two losses that followed. By its name `boot_total` counts the starts of the camera. If so, the camera kept running through both losses, and only its USB connection broke (inferred). On your robot a higher number after a loss would point to the camera itself or its supply. But no other value than 42 has been seen, so it is not shown that the number rises at all.

What the names mean is not documented. `wdt` usually stands for a watchdog, a timer that restarts a program that hangs.

How this is known: the [driver's output of 2026-12-28](../evidence/2026-12-28-camera-start/README.md), with library 1.1.22 and the maker's system. A day later, under another system, version 1.1.19 showed the [same first four values](../evidence/2026-12-29-camera-public-library/README.md); the rest of that line was cut off.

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

How this is known: the same source as above.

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

- TODO(robot-on): **When a step fails:** start the driver with `ir_fps` 11 and note its output and exit code.
- TODO(robot-on): **When the camera drops off USB:** pull the camera's plug for 5 seconds while the driver runs, and note its output: the code of `GetFrames`, and whether it hands over its settings again as after the losses of about a second that were seen.
- TODO(robot-on): **The counters of the camera:** note the line with `boot_total`, switch the robot off and on, and compare. This shows whether the number counts the camera's starts.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-ros2-driver-source))
- [rmw_fastrtps](https://github.com/ros2/rmw_fastrtps/tree/humble) ([details](../overview/references.md#ros2-rmw-fastrtps-source)): section "Change publication mode"
- [Student project: measurements](https://github.com/rospider/rospider-2nd/blob/main/docs/experiments/2026-11-17-robot-readonly-measurement.md) ([details](../overview/references.md#rospider-2nd-robot-measurements)): section 13

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
