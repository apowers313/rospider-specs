<!--
title: Camera calibrations
description: "The numbers that let programs see and grip -- color limits, distances to the ground, grip places, picture regions, lenses and the corrections inside programs, with examples, how to measure yours, and tests."
part: rebuild
status: draft
order: 42
group: Settings, files and tools
-->
# Camera calibrations

A camera calibration tells a program what the camera shows when something is right: which numbers a red block has in your light, how far the floor is, and where a block lies when the arm can take it. The robot walks, maps and answers without any of them. But the examples that sort, grip, follow a color or avoid an edge fail or misjudge with another robot's numbers, because the arm, the legs and the light differ. The original programs also read the files by their exact names and keys. So copy the form of the files, and measure the numbers in them on your own robot.

What this page rests on: the files of the examined robot and the maker's programs that write and read them, read and not run. None of the procedures was tried on a robot. The numbers of the examined robot and of the maker's public code are two examples to compare yours with.

Read first: [settings and calibration](settings-and-calibration.md), which has the form of a settings file and the order of the work. Do the servo zeros before anything here, because the distances and the places for the grip hold only for them.

<!-- BEGIN GENERATED hazards id=edge-examples-old-floor-distance form=short -->
- HAZARD: The examples `prevent_falling` and `cross_bridge` walk as soon as they start, and may use an old floor distance. ([full text](../api/walking.md#examples-of-the-maker-that-walk-by-themselves))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

## How a camera calibration works

The drawing shows the three ways in which a number reaches a program: measured by a program and kept in a file, set by you, or brought along by the camera.

```mermaid
flowchart TB
  POSE["arm and legs in a fixed pose"] -->|"about 50 pictures<br/>or fewer"| MEASURE["program in its<br/>measuring mode"]
  MEASURE -->|"distance or place"| FILE[("settings file")]
  YOU["you, with the color tool"] -->|"color limits"| LAB[("lab_config.yaml")]
  CAMERA[("memory of the<br/>depth camera")] -->|"lens values"| DRIVER["camera driver"]
  FILE -->|"at the next start"| WORK["program at work:<br/>compares each picture<br/>with the numbers"]
  LAB -->|"at the next start"| WORK
  DRIVER -->|"pictures and lens values"| WORK
```

Follow one number, the distance to the ground for the example that sorts blocks by their shape. You start its [launch file](../api/ros2-launch-files.md), which is a file that starts programs and hands them their settings, with the word `debug:=true`. That is the measuring mode. The robot plays the stored motion `init`, and then the arm takes its *looking pose*, the fixed pose from which its camera sees the ground in front of the robot.

The program looks at depth pictures, in which each point holds a distance instead of a color. In the 51st it takes the smallest distance near the middle, on the examined robot 227 mm. It writes this number into a settings file, beeps, and goes on with its work. At the next normal start the launch file hands the file to the program, which from then on ignores everything that is not at least 10 mm nearer than the stored number. What is left is a block.

The other distances, the places for the grip and the square for the waste cards are found in the same way. The rest is not. You set the color limits by eye, the regions for lines were chosen and not measured, the depth camera brings its lens values along, and a few corrections stand in the programs themselves.

This has three consequences:

- **A number holds only for one pose, one set of servo zeros and one camera.** Measure again after a new servo, a new horn (the lever on a servo's shaft) or a new camera.
- **Another pose needs another number, even over the same ground.** The examined robot has 227 mm for sorting and 245 mm for measuring volumes, because the arm stands differently.
- **A measuring start does not end with the measurement.** The program goes on to sort, grip or walk, so give the robot the same free space as for a normal start.

How this is known: the maker's code.

## What you need

Choose the ground and the light with care, because shiny ground can leave the depth camera without a reading, and color limits hold only for the light in which you set them.

- the camera running, with its [driver](lidar-and-camera-integration.md), and trimmed [servo zeros](servo-setup.md#trim-the-zero);
- flat, dull ground without an edge near;
- a red and a blue thing that fit between the jaws, a waste card if you want that example, and the light in which the robot will work;
- in the [container](../software/container.md) `numpy`, and for `lab_tool` and the examples a screen;
- the [stop command](../api/walking.md#stop-the-robot) ready in a second [shell in the container](../api/ros2-basics.md#get-a-shell).

## Color limits

Begin with the colors, because the grip places further down are found by color. Programs that look for a red block or a black line do not learn colors. They ask the file `/home/ubuntu/software/lab_tool/lab_config.yaml` for six numbers by the color's name: the lowest and the highest L (lightness), A (green to red) and B (blue to yellow). The colors are measured in this way and not as red, green and blue, because light and shade then change mostly L.

The file holds two lists of colors, `Mono` and `Stereo`. How they are written, key by key, is on [file formats](file-formats.md#color-limits); this section says which numbers to put in.

### The limits in the file

The list `Stereo` is the one that counts on a robot with the depth camera. Look up a color to see which pixels pass as that color. The numbers of both lists are rounded to steps of 5, because you must fit them to your light anyway:

<!-- BEGIN GENERATED table file=data/software/color-limits.yaml columns=color,l_range,a_range,b_range where=list:Stereo -->
| Color | L (lightness) | A (green to red) | B (blue to yellow) |
|---|---|---|---|
| red | 35 to 255 | 160 to 255 | 110 to 255 |
| green | 0 to 255 | 0 to 110 | 0 to 255 |
| blue | 0 to 255 | 0 to 255 | 0 to 110 |
| yellow | 155 to 255 | 115 to 255 | 135 to 255 |
| black | 0 to 50 | 0 to 255 | 0 to 255 |
| white | 195 to 255 | 0 to 255 | 0 to 255 |

- **blue:** Only B decides, so a dark blue, a violet and a magenta count as blue too.
- **yellow:** A pure yellow (255, 255, 0) has A 106 and does not pass; a warm yellow such as 255, 200, 0 does.
- **white:** Every bright color passes: pure green and pure yellow are white as well.
<!-- END GENERATED -->

Each name is tested by itself, so one pixel can have two names. The other list, `Mono`, is chosen by a single program, `color_detect`, and only if the [switch](../software/configuration.md#the-makers-switches) `DEPTH_CAMERA_TYPE` is not `aurora`. On this robot the limits in it have no effect, but keep the list, because the color tool opens with it.

<details>
<summary>The list Mono: five colors for a robot with a single camera</summary>

<!-- BEGIN GENERATED table file=data/software/color-limits.yaml columns=color,l_range,a_range,b_range where=list:Mono -->
| Color | L (lightness) | A (green to red) | B (blue to yellow) |
|---|---|---|---|
| red | 0 to 255 | 150 to 255 | 130 to 255 |
| green | 45 to 255 | 0 to 110 | 135 to 255 |
| blue | 130 to 255 | 105 to 120 | 0 to 135 |
| black | 0 to 90 | 0 to 255 | 0 to 255 |
| white | 195 to 255 | 0 to 255 | 0 to 255 |

- **blue:** A is held to a narrow band and L begins at about 130, so an ordinary blue does not pass.
<!-- END GENERATED -->

</details>

### What a program does with the limits

A program finds a color in four steps. The size of the small picture, the blur and the order of the first two steps differ from program to program; they are [gathered in one table](file-formats.md#the-steps-around-a-limit).

1. Make the picture smaller, and take out noise with a Gaussian blur.
2. Turn the picture to L, A, B.
3. Keep the pixels that lie in all three ranges, ends included.
4. Shrink and grow the result by 3 x 3 pixels, and look for the largest patch.

Step 2 must give the same numbers as the original's, or the limits do not fit. The original uses OpenCV's conversion for 8-bit pictures. If your copy uses another library, work it out like this, with R, G and B from 0 to 255:

1. Divide R, G, B by 255 and undo their gamma: `c / 12.92` up to 0.04045, above that `((c + 0.055) / 1.055)^2.4`.
2. `X = (0.412453 R + 0.357580 G + 0.180423 B) / 0.950456`, `Y = 0.212671 R + 0.715160 G + 0.072169 B`, `Z = (0.019334 R + 0.119193 G + 0.950227 B) / 1.088754`.
3. `f(t)` is the cube root of t above 0.008856, else `7.787 t + 16/116`.
4. `L = (116 Y^(1/3) - 16) x 255 / 100` (for Y up to 0.008856: `903.3 Y x 255 / 100`), `A = 500 (f(X) - f(Y)) + 128`, `B = 200 (f(Y) - f(Z)) + 128`, rounded.

OpenCV itself does this with whole numbers from tables, so about a quarter of all colors come out 1 beside the rounded formula, and a few 2 beside it in A. For example RGB 255, 255, 0 has B = 222.5, which the formula rounds to 222 and OpenCV gives as 223. This matters only for a color exactly on a limit. If yours must equal the original there too, use OpenCV.

**A picked color** needs no file. When you touch the picture in the phone app, the program takes L, A, B of that point and allows plus and minus `100 x t` for L and `50 x t` for A and B. The threshold `t` lies between 0 and 1 and is 0.5 at the start ([line following](app-programs-line-and-object.md#a-color-picked-in-the-picture)).

### Adjust the limits to your light

Do this when a program misses a thing of the right color or takes a wrong one for it. The maker's window program `lab_tool` ([color tool](desktop-tools-camera-programs.md#color-tool)) shows what passes while you move the limits. You can also change the file by hand. Nobody has tried these steps on the robot.

1. Copy `lab_config.yaml`, so that you can go back. Put the thing in front of the camera, in the light in which it will be used.
2. In `lab_tool` press the camera button until it says `Stereo`. It opens with `Mono`, because it looks for the camera type `depth_cam`, which no robot of this kind has. Changes to `Mono` have no effect on this robot.
3. Choose the color and move the six sliders until the thing alone is white. Save.
4. Start the program that uses the color again, because a program reads the file only at its start.

The tool has two traps, because it writes the file in two cases without Save. Choosing a color that the shown list lacks (yellow, in `Mono`) stores it at once with limits that let everything pass. And "Delete" writes at once.

### When the file or a color is missing

If the file is missing, `lab_tool` makes one with both lists alike and without yellow:

| Color | L | A | B |
|---|---|---|---|
| red | 0 to 255 | 150 to 255 | 130 to 255 |
| green | 47 to 255 | 0 to 110 | 135 to 255 |
| blue | 0 to 255 | 0 to 136 | 0 to 120 |
| black | 0 to 89 | 0 to 255 | 0 to 255 |
| white | 193 to 255 | 0 to 255 | 0 to 255 |

One example asks for two names that the file lacks. `automatic_transport` looks for `basket` and `desk` and falls back to its own limits: L 87 to 255, A 108 to 142, B 142 to 199 for the first, and L 166 to 255, A 127 to 255, B 139 to 255 for the second.

How this is known: the file measured on 2026-12-29; the programs read, not run; the conversion from [OpenCV](../overview/references.md#opencv-source) file `modules/imgproc/doc/colors.markdown`.

## Distances to the ground

After the color comes depth. Four examples must know how far the ground is from the camera when the arm stands in its looking pose. What is nearer is an object; what is farther is a drop. The number is measured along the camera's line of sight and not straight down, so it depends on the arm's pose, the stance of the legs and your servo zeros.

### The files and who reads them

Each number has a file of its own with the one key `plane_distance`. Compare the last two columns: a number is of use only if the program that needs it reads the file into which it was written.

<!-- BEGIN GENERATED table file=data/software/stored-values.yaml columns=file,value,public_value,unit,read_by,written_by where=group:distance -->
| File | Value on the examined robot | Value in Hiwonder's public code | Unit | Read by | Written by |
|---|---|---|---|---|---|
| example/config/plane_distance.yaml | 0.32 | 0.35433333333333333 | m | prevent_falling | nothing; see the next row |
| example/example/config/plane_distance.yaml | 0.30266666666666664 | no such file | m | nothing | prevent_falling with debug:=true |
| example/config/bridge_plane_distance.yaml | 0.412 | 0.423 | m | cross_bridge | nothing: cross_bridge with debug:=true writes to example/example/config, where no file of this name was found |
| example/config/object_classification_plane_distance.yaml | 227 | 234 | mm | object_classification and object_volume_measurement | object_classification with debug:=true |
| example/config/object_volume_measurement_plane_distance.yaml | 245 | 257 | mm | nothing | object_volume_measurement with debug:=true |

- **example/example/config/plane_distance.yaml:** The program stores its result here and not where it is read. The value is a mean of three numbers with three decimals each, for example 0.302, 0.303 and 0.303.
- **example/config/bridge_plane_distance.yaml:** The public file has a second key, plane_distance_1 with 0.368, that the robot's file lacks.
- **example/config/object_volume_measurement_plane_distance.yaml:** The launch file of the volume example hands it the file of the sorting example, although its arm stands in another pose. Enter this file in the launch file of a rebuild.
<!-- END GENERATED -->

In the original this fails for `prevent_falling`, `cross_bridge` and the volume example, which write their number where they do not read it. In a rebuild let each program write the file that its launch file reads. The two columns of values show how far two robots of this kind differ: 7 to 34 mm. That is much, because `prevent_falling` allows only 40 mm.

### How the original measures each number

A copy that measures from another pose, or in another part of the picture, gets other numbers. The poses are therefore part of the calibration. The picture is `/depth_cam/depth/image_raw`: 640 columns and 400 rows of 16-bit numbers in millimeters, 0 where nothing was measured. Rows and columns count from 0, and the end is not included. The arm's positions are in counts, the servos' own unit ([1000 counts are 240 degrees](../hardware/servos.md#position-units)), and each of these arm moves takes 1 s.

| For | Arm, servos 19 to 24 | Legs | Part of the picture | Calculation |
|---|---|---|---|---|
| floor (`prevent_falling`) | 500, 700, 85, 150, 500, 700 | stance `DEFAULT_POSE` in 1 s | three squares: rows 245 to 255, columns 95 to 105, 315 to 325, 535 to 545 | in each square the mean of the depths above 0 and below 30000, divided by 1000 and rounded to 3 places; then the mean of the three |
| bridge (`cross_bridge`) | the same | the same | the middle square only: rows 290 to 300, columns 315 to 325 | the same for one square |
| objects (`object_classification`) | 500, 470, 220, 90, 500, 700 | the motion `init` | rows 100 to 300, columns 170 to 470 | the smallest depth above 0; 1000 if nothing in the region is nearer than that, also if nothing was measured there; a whole number |
| volume (`object_volume_measurement`) | 500, 500, 130, 130, 500, 700 | stance `SLAM_POSE` (`gait` -1) in 1 s | rows 50 to 350, columns 150 to 500 | the median of the depths above 0 and below 1000; the number from the settings file if there is none; cut to a whole number |

A stance is a [stored standing pose of the legs](walking-program-leg-geometry.md#the-built-in-stances). Floor and bridge come out in meters, objects and volume in millimeters. The original takes the 51st picture after its start. The first two examples wait on until every square they use has a valid depth. The sorting and volume examples do not wait: they store 1000, or the old number, when they saw nothing. Then they beep once (1900 Hz, 0.2 s).

The new number counts from the next picture on, with one exception: `object_classification` sorts on with the old number until its next start. So end it after the beep and start it again before you judge how it sorts.

### What the programs do with the number

The number decides at what point a program sees an edge or an object.

- `prevent_falling` turns away while one of its three squares differs from the number by more than 0.04 m.
- `cross_bridge` tells the bridge from the drop by the same 0.04 m. While it walks, its outer squares lie farther apart, at columns 85 to 95 and 545 to 555.
- The sorting and volume examples leave out everything beyond the number less 10 mm.

So a number that is more than 4 cm wrong makes `prevent_falling` take flat floor for an edge. How they walk is on [depth camera examples](example-programs-depth-and-detection.md#watching-the-floor).

### Measure them without walking

The maker's own way to measure is a start with `debug:=true`. For floor and bridge it makes the robot walk:

HAZARD: started with `debug:=true`, `prevent_falling` and `cross_bridge` begin to walk as soon as they have measured, and ending the program does not stop the walk, because the [last velocity goes on](../api/walking.md#controllercmd_vel-topic). Have the [stop command](../api/walking.md#stop-the-robot) ready, or measure with the program below, which moves nothing.

The way below moves the robot only by your own commands, and then reads the pictures (not tried on the robot).

1. Put the robot on the flat ground in question, on its feet, with no edge near and nothing in view, and let its normal programs run. Keep your hands clear, because the next commands move the legs and the arm.
2. Bring it into the pose of the table. For `floor` and `bridge`, whose pose is the same (not tried on the robot):

   ```sh
   ros2 topic pub --once /controller/traveling kinematics_msgs/msg/Traveling "{gait: -2, time: 2.0}"
   ros2 topic pub --once /servo_controller servo_controller_msgs/msg/ServosPosition "{duration: 2.0, position_unit: 'pulse', position: [{id: 19, position: 500.0}, {id: 20, position: 700.0}, {id: 21, position: 85.0}, {id: 22, position: 150.0}, {id: 23, position: 500.0}, {id: 24, position: 700.0}]}"
   ```

   For `objects` play the stored motion `init` first and send the arm afterwards, because the motion moves the arm too. For `volume` take the stance -1 (`SLAM_POSE`) and send the arm; the order does not matter (not tried on the robot):

   ```sh
   # objects
   ros2 topic pub --once /controller/run_actionset interfaces/msg/RunActionSet "{action_path: 'init'}"
   ros2 topic pub --once /servo_controller servo_controller_msgs/msg/ServosPosition "{duration: 2.0, position_unit: 'pulse', position: [{id: 19, position: 500.0}, {id: 20, position: 470.0}, {id: 21, position: 220.0}, {id: 22, position: 90.0}, {id: 23, position: 500.0}, {id: 24, position: 700.0}]}"
   # volume
   ros2 topic pub --once /controller/traveling kinematics_msgs/msg/Traveling "{gait: -1, time: 2.0}"
   ros2 topic pub --once /servo_controller servo_controller_msgs/msg/ServosPosition "{duration: 2.0, position_unit: 'pulse', position: [{id: 19, position: 500.0}, {id: 20, position: 500.0}, {id: 21, position: 130.0}, {id: 22, position: 130.0}, {id: 23, position: 500.0}, {id: 24, position: 700.0}]}"
   ```

3. Wait three seconds after each command, because each movement takes two and the pictures must show a robot at rest. After the stored motion `init` wait until nothing moves.
4. Save the program below as `measure_distance.py` and run it with `python3`, followed by `floor`, `bridge`, `objects` or `volume`. It prints the spread of its 51 results and the text of the settings file.
5. Look at the spread, which is in meters for `floor` and `bridge`. If it passes 10 mm, or the print says `nan`, or `objects` gives 1000, or the program ends with an error at `int(value)`, the ground shines or is too dark for the depth camera. Do not store such a number, although the original would for `objects`. Choose another place. The program takes the middle of the 51 results, which is steadier than the original's last one.
6. Put the printed text into the file that the program's launch file reads. For `volume` also enter that file in the launch file of your copy, because the original's launch file names the one for sorting.
7. To bring the legs back to the standard stance, send the first command of step 2 again.

```python
import sys
import numpy as np

def middle(part, low=0, high=30000):
    part = part[(part > low) & (part < high)]
    return part if part.size else np.array([np.nan])

def distance(depth, kind):
    """depth: picture of 400 rows and 640 columns, whole numbers in mm, 0 where nothing was measured."""
    def square(row, column):
        return round(float(middle(depth[row:row + 10, column:column + 10]).mean()) / 1000, 3)
    if kind == "floor":                                         # m, for plane_distance.yaml
        return (square(245, 95) + square(245, 315) + square(245, 535)) / 3
    if kind == "bridge":                                        # m, for bridge_plane_distance.yaml
        return square(290, 315)
    if kind == "objects":                                       # mm, for object_classification_plane_distance.yaml
        part = depth[100:300, 170:470]
        return float(part[part > 0].min(initial=1000))          # 1000: nothing nearer, or nothing measured
    if kind == "volume":                                        # mm, for object_volume_measurement_plane_distance.yaml
        return float(np.median(middle(depth[50:350, 150:500], high=1000)))
    raise SystemExit("floor, bridge, objects or volume")

def main(kind):
    import rclpy
    from sensor_msgs.msg import Image
    results = []
    def picture(message):
        depth = np.frombuffer(bytes(message.data), "<u2").reshape(message.height, message.width)
        results.append(distance(depth, kind))
    rclpy.init()
    node = rclpy.create_node("measure_distance")
    node.create_subscription(Image, "/depth_cam/depth/image_raw", picture, 1)
    while len(results) < 51:
        rclpy.spin_once(node)
    value = float(np.median(results))
    if kind in ("objects", "volume"):
        value = int(value)
    print("spread", min(results), "to", max(results))
    print("/**:\n  ros__parameters:\n    plane_distance: %r" % value)

if __name__ == "__main__":
    main(sys.argv[1])
```

How this is known: the maker's code (`prevent_falling_node.py`, `cross_bridge_node.py`, `object_classification.py`, `object_volume_measurement.py`), read and not run. The calculation of the program was run on made-up pictures; the program as a whole was not run on a robot.

## Places for the grip

With color and depth right, the robot can find a block, but it must also stand in the right spot. The arm reaches only a small patch of ground in front of the robot. So the robot first walks until the block is seen at the one place in the picture that lies in this patch. That place is two numbers, x from the left and y from the top, in a picture of 640 x 400.

### The files with the places

Two packages, `example` and `large_models_examples`, each hold a file `automatic_pick_roi.yaml` of their own. In each file one pair says where the block must be seen before the arm takes it, and one where the mark must be seen before the arm puts it down. The third file, `automatic_transport_roi.yaml`, belongs to a program written for another robot.

<!-- BEGIN GENERATED table file=data/software/stored-values.yaml columns=file,key,value,public_value,read_by,written_by where=group:grip -->
| File | Key | Value on the examined robot | Value in Hiwonder's public code | Read by | Written by |
|---|---|---|---|---|---|
| example/config/automatic_pick_roi.yaml | pick_stop_pixel_coordinate | 332, 318 | 354, 363 | automatic_pick and intelligent_pick of the package example | either of them with debug:=pick |
| example/config/automatic_pick_roi.yaml | place_stop_pixel_coordinate | 352, 227 | 352, 227 | the same two | intelligent_pick with debug:=place |
| large_models_examples/config/automatic_pick_roi.yaml | pick_stop_pixel_coordinate | 329, 313 | 352, 363 | automatic_pick of the package large_models_examples; llm_control reads it too, without effect | that automatic_pick with debug:=pick |
| large_models_examples/config/automatic_pick_roi.yaml | place_stop_pixel_coordinate | 356, 204 | 356, 204 | the same two | that automatic_pick with debug:=place |
| large_models_examples/config/automatic_transport_roi.yaml | pick_stop_pixel_coordinate | 320, 129 | 320, 129 | automatic_transport | automatic_transport with debug:=pick |
| large_models_examples/config/automatic_transport_roi.yaml | place_stop_pixel_coordinate | 300, 300 | 300, 300 | automatic_transport | automatic_transport with debug:=place |

- **large_models_examples/config/automatic_transport_roi.yaml:** This program addresses the servos of another robot. Do not start it on a ROSpider.
<!-- END GENERATED -->

In the file each pair is a list of two whole numbers. The programs accept a difference of 20 pixels at the pick and 30 at the place; in the package `large_models_examples` it is 10 and 20.

The second pair needs more care than the first. At the pick the program works out the block's position from its depth, on a robot with the depth camera. But it puts the block down with a fixed movement. So an error in the second pair goes straight into where the block lands.

### Start the program that measures them

The maker's picking programs measure these places themselves, when you start them with `debug:=pick` or `debug:=place`.

HAZARD: legs and arm move at the start, and the program goes on with a real pick or place when it has measured. Set the robot on a clear floor away from edges, have the [stop command](../api/walking.md#stop-the-robot) typed ready, and have a second person near the power switch. To break off, press Ctrl+C in the terminal of the launch file; it ends the walking and servo programs, and the servos hold where they are.

Which launch file to use depends on the file you want to fill, because one of them cannot measure both places:

| For the file | Start | Measures |
|---|---|---|
| `example/config/automatic_pick_roi.yaml` | `intelligent_pick.launch.py` | both places |
| `large_models_examples/config/automatic_pick_roi.yaml` | `automatic_pick.launch.py` of `large_models_examples` | both places |

- **Do not use `automatic_pick.launch.py` of the package `example` for the place.** It measures only the pick. With `debug:=place` and its usual setting `place_without_color:=true` it puts down without looking, and with `false` its first picture ends the picture thread with an error.
- **[Stop the robot's programs](../software/operations.md#stop-the-robots-programs) first, with body and arm supported,** because both launch files bring their own drivers up.
- **Build the workspace [with links](settings-and-calibration.md#the-form-of-a-settings-file) for the second file, or build the package again afterwards.** The program writes the file in `src` and at the next start reads the one in `install`.

### What the program does, and when you put the block down

Your part is in step 2, and you have only a few seconds for it. So read all steps before you start (not tried on the robot).

1. The launch file brings the robot's parts up and puts legs and arm into the stored pose `slam`. Then the program takes its stance, and in two of the three programs it moves the arm first: `automatic_pick` of `example` to 500, 700, 85, 150, 500, 700, and the one of `large_models_examples` to the looking pose 500, 700, 155, 70, 500, 700. `intelligent_pick` leaves the arm where it is.
2. In 1.5 s the arm goes down to where it grips, and stays until 5 s have passed. **In these seconds put the block between the open jaws,** or the mark under them, without moving the robot. Push it there with a stick or tongs and keep your fingers out, because the arm moves on by the clock and nothing stops it for a hand. If you are late, leave the block and start again. The position is for `pick` 500, 150, 350, 280, 500, 700, and for `place` 500, 110, 430, 390, 500 with the gripper at 500 (460 in the package `large_models_examples`).
3. In 2 s the arm goes to the looking pose, in all three programs the same, and the block stays where it is. The program waits those 2 s.
4. The program looks for the color and counts pictures; `pick` looks for `red`, `place` in `intelligent_pick` for `blue`. At the 11th picture (the 21st for `pick` in `intelligent_pick`) it writes the middle of the patch into its file. In the package `example` the robot [steps on the spot](example-programs-transport-picking.md#storing-the-pixel-with-debug) while it counts.
5. The number counts at once, and the normal order goes on: the robot squares itself to the block and grips.

The program of the package `large_models_examples` differs in step 4. It waits until you have marked the thing in its window with the mouse, and for `place` it looks only at the upper 70 percent of the picture.

### End the program and check the file

After a pick no program ends by itself. The two of the package `example` wait for the navigation service `/navigation_transport/place`, and the one of `large_models_examples` waits for the next order. If you only wanted the numbers, end them with Ctrl+C, and send the [stop command](../api/walking.md#stop-the-robot) from another shell.

Then look into the file. The program stores the place of the last picture even when it saw nothing, and then writes `-1, -1`. If so, put the old file back, correct the [color](#color-limits), and repeat.

How this is known: the maker's code (`automatic_pick.py` in both packages, `intelligent_pick.py`), read and not run. The maker's words are in its [manual, chapter 8](../overview/references.md#maker-manual-chapter-8) page 18 and [chapter 11](../overview/references.md#maker-manual-chapter-11) page 106.

## Place for the waste cards

The waste cards need the same kind of number, but as a small square instead of a point. The example `garbage_classification` stands still, so the middle of a card must lie in that square before the arm takes it. Its launch file reads what the program writes, so this calibration lasts:

<!-- BEGIN GENERATED table file=data/software/stored-values.yaml columns=key,value,public_value,read_by,written_by where=file:example/config/garbage_classification_roi.yaml -->
| Key | Value on the examined robot | Value in Hiwonder's public code | Read by | Written by |
|---|---|---|---|---|
| roi.x_min, x_max, y_min, y_max | x 367 to 397, y 211 to 241 | x 345 to 375, y 288 to 318 | garbage_classification | garbage_classification with debug:=true |
<!-- END GENERATED -->

The numbers are pixels and stand in `example/config/garbage_classification_roi.yaml`. To measure your own, first [stop the robot's programs](../software/operations.md#stop-the-robots-programs), with body and arm supported, because the launch file starts camera, controllers and object detection itself.

HAZARD: legs and arm move at the start, and the arm grips the card at the end. Keep hands and face away from the arm all the time, and stand where you reach the power switch. Ctrl+C in the terminal ends the programs; the servos then hold where they are.

Then start the example (not tried on the robot):

```sh
ros2 launch example garbage_classification.launch.py debug:=true
```

1. The robot plays the stored motions `garbage_pick_init` and then `garbage_pick_debug`, which stops where the arm grips. **Within 5 s put a card there,** again with a stick or tongs and not with your fingers between the jaws.
2. It plays `garbage_pick_init` again and rests for 2 s.
3. The program now takes any card whose middle lies between columns 30 and 610 and rows 30 and 450. At the 11th picture with a card it stores the middle, less and plus 15 pixels, as whole numbers under `roi`: `x_max`, `x_min`, `y_max`, `y_min`.
4. It then goes on as usual and grips the card. In use the middle must lie strictly inside the square, so a card whose middle lies on the edge is not taken.

How this is known: the maker's code (`garbage_classification.py`), read and not run.

## Regions of the picture

These numbers are chosen and not measured, so nothing has to be done on the robot. The example `color_detect` looks only at parts of the picture. The parts stand in `example/config/roi.yaml`: three strips for a line, and one region each for round and for angular things.

<!-- BEGIN GENERATED table file=data/software/stored-values.yaml columns=key,value,meaning,read_by where=file:example/config/roi.yaml -->
| Key | Value on the examined robot | Meaning | Read by |
|---|---|---|---|
| roi_line.roi_up | [330, 360, 0, 640] | Upper strip in which a line is looked for: rows from, to, columns from, to. | color_detect |
| roi_line.roi_center | [390, 420, 0, 640] | Middle strip, in the same order. | color_detect |
| roi_line.roi_down | [450, 480, 0, 640] | Lower strip, in the same order. | color_detect |
| roi_line.scale | [0.1, 0.2, 0.7] | Weights meant for the three strips. | nothing |
| roi_circle.x_min, x_max, y_min, y_max | 0, 640, 0, 480 | Part of the picture in which round things are looked for. | color_detect |
| roi_rect.x_min, x_max, y_min, y_max | 0, 640, 0, 480 | Part of the picture in which angular things are looked for. | color_detect |

- **roi_line.roi_down:** The strip lies below the 400 rows of the depth camera's picture, so with that camera it is empty.
- **roi_line.scale:** color_detect does not read it; it takes the weights from its service set_line_roi.
<!-- END GENERATED -->

All but the weights are pixels, and the maker's public code has the same numbers. In `roi.yaml` each strip is one list, `[row from, row to, column from, column to]`, while the regions of `circle` and `rect` have four single keys. No program writes the file. The services `set_line_roi`, `set_circle_roi` and `set_rect_roi` change the regions until the program ends.

In the original the strips from the file do not work. The program keeps the parameter objects instead of their values, so the first line it looks for ends its picture thread, unless the service `/color_detect/set_line_roi` was called before (not tried on the robot). In your copy take the values, and choose strips above row 400, because the depth camera's picture ends there.

Two more files of this form lie in the same folder. Nothing reads them, so a rebuild can [leave them out](settings-and-calibration.md#every-settings-file).

<details>
<summary>The two region files that nothing reads</summary>

<!-- BEGIN GENERATED table file=data/software/stored-values.yaml columns=file,key,value,unit,meaning where=group:region,written_by:nothing -->
| File | Key | Value on the examined robot | Unit | Meaning |
|---|---|---|---|---|
| example/config/color_sorting_roi.yaml | roi.x_min, x_max, y_min, y_max | x 292 to 312, y 390 to 410 | pixels | Left over from another program. |
| example/config/line_follow_clean_roi.yaml | roi.x_min, x_max, y_min, y_max | x 280 to 310, y 267 to 297 | pixels | Left over from another program. |
<!-- END GENERATED -->

</details>

How this is known: the maker's code (`color_detect_node.py`) and the files.

## Lenses

To turn a pixel into a direction, a program needs the lens values: the focal lengths fx and fy, the picture's center cx and cy, all in pixels, and the distortion, five numbers that say how the lens bends straight lines.

### The depth camera brings its own

You measure no lens on a robot with the depth camera. The factory's values lie in the camera. The driver fetches them at each start and publishes them on the topics `/depth_cam/rgb/camera_info` and `/depth_cam/depth/camera_info`. Use the table to judge the values of a new camera:

<!-- BEGIN GENERATED table file=data/software/stored-values.yaml columns=key,value,unit,meaning where=group:lens,origin:off-the-shelf -->
| Key | Value on the examined robot | Unit | Meaning |
|---|---|---|---|
| color lens | fx 419, fy 420, cx 318, cy 188; k1 0.01, k2 -0.05, p1 0, p2 0, k3 0.03 | pixels; none | Focal lengths, center and distortion at 640 x 400. |
| infrared lens | fx 422, fy 423, cx 319, cy 201; k1 0.06, k2 -0.10, p1 0.001, p2 -0.001, k3 0.05 | pixels; none | The same for the lens that sees the depth pattern. |
| shift from infrared to color | -10.1, -0.1, 0.5 | mm | Place of one lens against the other; they are turned against each other by less than 0.3 degrees. |

- **color lens:** Rounded, because the exact numbers belong to one unit. The zeros for the distortion in the published reading ros-graph.json come from rounding too.
<!-- END GENERATED -->

A new camera brings other numbers. Expect focal lengths within some percent of these, a shift near 10 mm, and small but not zero distortion. No program of the maker uses the distortion. For the depth picture take the values of the **color** lens ([why](lidar-and-camera-integration.md#turn-a-depth-pixel-into-a-point)).

The camera brings a second calibration, a correction of the depth itself. Eight numbers, different for each camera, bend every distance a little, and the correction is on as shipped (parameter `depth_correction`). The driver fetches these numbers together with the lens values, but it publishes them nowhere. So you meet them only if you [write the camera's library again](depth-camera-library.md#the-numbers-for-the-correction). Those of the examined camera were never read. A camera without any correction would hold 1 for `q` and 0 for the others, so expect numbers near these (inferred).

To check the correction of a new camera, hold it square to a flat wall at 1.00 m, measured with a tape. The middle of the depth picture must show 980 to 1020 mm, the limit of the [acceptance tests](acceptance-tests.md) (not tried on the robot). If it does not, start the driver once with `depth_correction` false. A larger error then means that the correction works and the camera itself is off, so exchange the camera, because none of the robot's programs writes new numbers into it.

### A USB camera must be measured

A robot with a USB camera in place of the depth camera does need a measurement, because the robot's file `peripherals/config/camera_info.yaml` belongs to some other camera. Its driver `usb_cam` reads these numbers; do not use them for yours:

<!-- BEGIN GENERATED table file=data/software/stored-values.yaml columns=key,value,public_value,unit,meaning where=group:lens,origin:maker-custom -->
| Key | Value on the examined robot | Value in Hiwonder's public code | Unit | Meaning |
|---|---|---|---|---|
| camera_matrix | fx 522, fy 525, cx 285, cy 245 | 521.9, 525.1, 339.7, 240.3 | pixels | Focal lengths and center of the USB camera at 640 x 480. |
| distortion_coefficients | -0.47, 0.20, 0.006, 0.005, 0 | -0.471, 0.179, 0.005, -0.009, 0 | does not apply | Distortion of its lens: k1, k2, p1, p2, k3 of the model plumb_bob. |
| projection_matrix | fx 413, fy 466, cx 274, cy 249 | 407.4, 466.2, 338.9, 243.4 | pixels | The same after the distortion is taken out. |

- **camera_matrix:** Rounded, as are the two rows below, because the exact numbers belong to one camera. The examined robot has no USB camera; which camera was measured is not known. The maker's public code has the values of yet another one.
<!-- END GENERATED -->

The container has the ROS program for the measurement, `cameracalibrator` of the package `camera_calibration`. You need a printed chessboard, here with 8 by 6 inner corners and squares of 25 mm, and a screen (not tried on the robot):

```sh
ros2 run camera_calibration cameracalibrator --size 8x6 --square 0.025 --no-service-check -c usb_cam --ros-args -r image:=/depth_cam/rgb/image_raw
```

Move the board through the picture, near and far and tilted, until `CALIBRATE` can be pressed, then save. The result is `/tmp/calibrationdata.tar.gz`; its file `ost.yaml` has the form of `camera_info.yaml`. The driver reads that file from the built workspace, through the address `package://peripherals/config/camera_info.yaml`.

The file has these keys. A matrix is written with `rows`, `cols` and `data`, row by row. All numbers under `data` are fractions, also zeros and ones (`0.0` and `1.0`, or `0.` and `1.` as the calibration program writes them); `rows`, `cols` and the size of the picture are whole numbers.

| Key | Content |
|---|---|
| `image_width`, `image_height` | size of the picture |
| `camera_name` | `narrow_stereo` in the robot's file |
| `camera_matrix` | 3 x 3 |
| `distortion_model` | `plumb_bob` |
| `distortion_coefficients` | 1 x 5: k1, k2, p1, p2, k3 |
| `rectification_matrix` | 3 x 3, the unit matrix |
| `projection_matrix` | 3 x 4, the last column zero |

The name `narrow_stereo` is the calibration program's own default, so somebody made the robot's file with this program (inferred).

How this is known: the depth camera's values from the driver's log of 2026-12-28, which prints no numbers of the depth correction; the correction from the machine code of the camera's library, as told on its page; the calibration program from [its source](../overview/references.md#ros-image-pipeline-source); the files measured.

## Corrections written into programs

The last calibrations have no file. The maker wrote them into the programs, although a robot with other tolerances needs other ones. So copy the numbers as a start, but make them settings in your copy.

### From camera to gripper

The programs that grip turn a point seen by the camera into the arm's coordinates with a fixed matrix. Let `p = (x, y, z)` be the point in meters, with x to the right in the picture, y down and z away from the camera. The same point in the frame of the arm's end is:

- `x' = z - 0.101`
- `y' = -(x - 0.01) + c`, with `c` 0.011 or 0.018
- `z' = -y + 0.045`

The 0.01 is the distance between the two lenses. The arm's end position, asked from [/arm_kinematics](manipulator-kinematics-program.md), then turns this into the arm's [base frame](../api/manipulator.md#coordinates-and-working-area).

### Offsets of each program

Each program then shifts the point by numbers of its own. Look up the program you copy:

| Program | c (m) | Added to the depth (m) | Added in the arm's base frame before the grip, x, y, z (m) |
|---|---|---|---|
| `automatic_pick` of `example` | 0.011 | 0.015 | -0.01, -0.02, -0.03 |
| `intelligent_pick` | 0.018 | 0.015 | none |
| `automatic_pick` of `large_models_examples` | 0.018 | 0.015 | -0.02, -0.01, 0 |
| `track_and_grab` | 0.018 | 0.010 | none; after closing it lifts by 0.03 in z |
| `object_classification` | 0.011 | 0 | x: 0.01 if x is above 0.21, else -0.02. y: 0 if y is above 0, else -0.01. z: sphere -0.015, cylinder 0.02, other 0.01. It goes to this point first and grips 0.05 below it |
| `llm_control` | 0.018 | 0.015; besides, y - 0.035 and z + 0.02 in the camera's point `p` | -0.01, 0, -0.01 |
| `object_volume_measurement` | 0.011, without the 0.01 of the lenses | 0 | it does not grip |

The height of the target also decides how steeply the gripper comes down. The three pick programs and `track_and_grab` approach with a pitch of 80 degrees if the target's height z is below 0.2 m, else 30. In `llm_control` the limit is 0.1 m, and `object_classification` always takes 85 degrees. The height is compared before the last column is added.

### When the grip misses

The maker's manual tells the user to change the three numbers of the first row when the grip misses. Do that by measurement: read how far the jaws are off, in the arm's directions (x forward, y left, z up), and subtract it.

Check the grip again if your camera driver publishes the color lens's values beside the depth picture, as this spec advises. The maker's offsets [were tuned to the other lens's values](lidar-and-camera-integration.md#what-a-rebuild-should-not-copy). The gains with which the programs steer stand with [the transport examples](example-programs-transport.md) and the other programs.

How this is known: the maker's code of each program, read and not run.

## Check your copy

These tests need no robot. They use made-up pictures and colors, so you can run them before the camera is there.

### Distance tests

Import `distance` from [the program above](#measure-them-without-walking), or call your own function, with a picture of 400 rows and 640 columns:

| Test of `distance` | Expected |
|---|---|
| `floor`: a picture of 500 everywhere, the three floor squares 302, 303, 303 | 0.30266666666666664, which is the number in the original's stray file |
| `floor`: the same, half of the left square 0 | the same number: zeros do not count |
| `objects`: a picture of 230 with one point 227 at row 200, column 300, one 0 inside the region, and one 100 at row 10, column 10 | 227: the 0 is no reading, and the 100 lies outside the region |
| `objects`: a picture of 1500 everywhere, and a picture of 0 everywhere | 1000 both times |
| `bridge`: a picture of 900, with 412 in rows 290 to 299, columns 315 to 324 | 0.412 |
| `volume`: a picture of 246; in columns 150 to 499 the rows 50 to 149 are 200, 150 to 159 are 0, 160 to 169 are 1500 | 246; a copy that takes the mean gives 229.6 |
| `volume`: the same with the rows 50 to 189 at 200, 190 to 199 at 0, and 200 to 349 at 1500 | 200; a copy that counts depths of 1000 and more gives 1500 |

### Color tests

Convert each color and test it against the list `Stereo`. The values are those of OpenCV 4.11; the rounded formula gives the same but for one, B of 255, 255, 0, where it gives 222:

| R, G, B | L, A, B | Names that fit |
|---|---|---|
| 255, 0, 0 | 136, 208, 195 | red |
| 150, 30, 30 | 84, 177, 160 | red (in `Mono` also black) |
| 0, 255, 0 | 224, 42, 211 | green and white |
| 0, 120, 60 | 112, 85, 153 | green |
| 30, 60, 160 | 75, 155, 71 | blue (in `Mono` black) |
| 255, 200, 0 | 212, 134, 213 | yellow and white |
| 255, 255, 0 | 248, 106, 223 | green and white, **not** yellow |
| 128, 128, 128 | 137, 128, 128 | none |
| 40, 40, 40 | 41, 128, 128 | black |

The files themselves are tested by their hashes on [settings and calibration: tests](settings-and-calibration-tests.md#files-written-by-a-program).

How this is known: distances were worked out with the original's numbers for this page; the colors were computed with OpenCV 4.11 and with the formula on 2026-12-29, and compared for 140608 colors. The container has OpenCV 4.12, which was not tried.

## What a rebuild should not copy

The worst of these faults is the first, because two of the programs concerned walk near an edge and start with an old number.

- **Saving into a folder that is not read** ([known problem](../api/maker-applications.md#three-depth-camera-examples-do-not-use-the-calibration-they-save)), and the volume example's use of the sorting example's file. Let each program read the file that it writes.
- **The examined robot's distances and grip places,** and those of the maker's public code. Both robots differ from yours.
- **Storing `-1, -1` when nothing was seen.** Store only when the color was found in most of the pictures.
- **Walking on right after a calibration.** End the program instead.

## What it must copy to stay compatible

Original programs read all of the following, so a rebuild keeps them exactly:

- the file names and keys;
- the order L, A, B and the two list names `Stereo` and `Mono`;
- the units: meters for floor and bridge, millimeters for objects.

**Next:** [desktop tools](desktop-tools.md), the windows in which a person changes these colors and the other settings, or the examples that use these numbers: [depth camera](example-programs-depth-and-detection.md) and [carrying objects](example-programs-transport.md).

## Open questions

The numbers of the examined robot were never checked against the robot. Your own measurement replaces them, so these questions matter only for judging the maker's procedures.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Distances to the ground:** run `measure_distance.py` with `floor`, `objects` and `volume` in the poses of the table and compare with 0.32 m, 227 mm and 245 mm.
- TODO(robot-on): **Places for the grip:** only after the stop has worked on a stand: with a red block, free floor all around and a second person near the power switch, start `intelligent_pick.launch.py` with `debug:=pick`, push the block into place with a stick, note whether the block is gripped, and compare the pair in the file before and after.
- TODO(robot-on): **Color limits:** in daylight and in lamplight hold a red, green, blue and yellow block before the camera and note L, A, B of each, to see whether the shipped limits fit.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
- [Hiwonder's manual, chapter 8](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/8_Robotic_Arm_Vision_Applications.html) ([details](../overview/references.md#maker-manual-chapter-8)): page 18
- [Hiwonder's manual, chapter 11](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/11_Large_AI_Model_Course.html) ([details](../overview/references.md#maker-manual-chapter-11)): page 106
- [camera_calibration](https://github.com/ros-perception/image_pipeline/tree/humble/camera_calibration) ([details](../overview/references.md#ros-image-pipeline-source))
- [OpenCV](https://github.com/opencv/opencv/tree/4.9.0) ([details](../overview/references.md#opencv-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
