<!--
title: Depth camera
description: "The color and depth camera on the arm -- its model, how its position follows the arm, its picture streams, lens calibration, specified and measured performance, and the settings it is started with."
part: hardware
status: draft
order: 15
group: Sensors
-->
# Depth camera

The depth camera gives the robot its pictures: color, infrared, and a distance for the points it can measure. Every program
that looks for a color, a hand or a block, or that grips by sight, depends on it. It rides on the arm and sends its pictures over USB to the
[computer](computer.md), so a program must know the arm's angles to tell where a thing is. Remember one thing before you build on it: after a normal
start, the pictures can stop arriving after some minutes. The camera is not broken then:
[start its program again with more shared memory](../software/operations.md#restart-the-camera-program-with-larger-shared-memory).

This page rests on readings and recordings of the examined robot, the public source of the camera's driver, the manufacturer's documents and the maker's
robot model. The camera was not taken off or measured by hand, its distances were compared only with the lidar's, and most settings were not tried.

<!-- BEGIN GENERATED hazards id=camera-firmware-parameter form=short -->
- HAZARD: The depth camera's parameter `update_file_path` makes its driver write that file into the camera as firmware. ([full text](#settings))
<!-- END GENERATED -->

## How a distance reaches your program

The drawing shows the way from the dots that the camera projects to the topic (a named stream of ROS 2 messages) that your program reads. What stands in the upper box
happens inside the camera, what stands in the lower box on the computer.

```mermaid
flowchart TB
  scene([Thing in view])
  subgraph camera [Depth camera, on the arm]
    projector[Dot projector]
    ir[Infrared lens]
    color[Color lens]
    depth[Works out distances]
  end
  subgraph computer [Computer]
    library[Camera library]
    driver["Camera driver, /aurora/aurora"]
    program[Your program]
  end
  projector -- "dots" --> scene
  scene --> ir --> depth
  scene --> color
  depth -- "distances and infrared, by USB" --> library
  color -- "color, by USB" --> library
  library -- "lined-up set" --> driver
  driver -- "topics under /depth_cam" --> program
```

Follow one distance. The camera projects a pattern of infrared dots onto whatever is in front of it. Its infrared lens sees the pattern, and the camera works out the distances
itself. It sends a finished set of three pictures over the USB cable: color, infrared and distance. Do not expect to see the dots clearly in the infrared picture that you receive ([why](#settings)). The distance picture is also called the depth picture.

On the computer, a compiled library from the camera's manufacturer, Deptrum, takes the set. As shipped, it drops distances outside the chosen range, removes specks, and cuts a strip off
each edge. Then it moves every distance to the pixel where the color lens sees the same spot. The library hands the finished set to the camera driver, a node (a running ROS 2 program) named
`/aurora/aurora` in the [container](../software/container.md). The driver publishes each picture that is switched on under `/depth_cam`, on a topic of its own. It also publishes the set
as a list of colored points in space.

This has three consequences:

- The distance picture has the geometry of the *color* lens, although an infrared lens measured it. Work with the [color lens's values](#lens-calibration) for both.
- No program for ordinary webcams finds this camera. It has no `/dev/video` device, so only its own driver can read it.
- The pictures are large, and the memory through which the driver hands them on is small by default. That is most likely where [pictures get lost](#known-limits).

How this is known: the pattern and the work inside the camera from the manufacturer's documents; the work of the library from its machine code
([depth camera library](../rebuild/depth-camera-library.md#from-message-to-picture)), in a version slightly older than the robot's; the driver from its
[public source](../overview/references.md#deptrum-aurora-930-ros2-driver-source); the topics and the missing `/dev/video` device measured.

## At a glance

Two bought things stand behind this chain, the camera and its driver. You need their exact names when you order a spare or look for a document:

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,made_by,model where=page:hardware/depth-camera.md -->
| Name | Made by | Model |
|---|---|---|
| Depth camera | Deptrum (Hiwonder's document) | Aurora 930 |
| Depth camera driver | Deptrum | deptrum-ros-driver-aurora930, version 0.2.11 |

- **Depth camera:** The maker's product page calls it Aurora930 Pro; the device reports the product name Aurora 930. The manual names two manufacturers in neighboring sentences, Orbbec and Deptrum. The camera's driver and its compiled library are Deptrum's.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

So search for documents under "Deptrum Aurora 930", and look for the camera at Hiwonder under "Aurora930 Pro"
([which camera to order](../rebuild/lidar-and-camera-integration.md#which-camera-to-order)). The two companies do not describe it alike: the
[Aurora 930 specification](../overview/references.md#deptrum-aurora-930-data-sheet) and the maker's own
[page on the camera](../overview/references.md#maker-aurora-930-introduction) differ in size, range and picture rate. All documents are listed in the
[reference section](#reference).

How this is known: model and driver version measured; the manufacturer's name from Hiwonder's manual, section 1.8.2.3.

## Picture streams

What your program sees of the camera is four streams. Pick a row by what you want to know: what a thing looks like, how far it is, or where it is in space. The points in
`/depth_cam/points2` are worked out from the color and distance pictures, so they tell you nothing new, but they save you the arithmetic.

<!-- BEGIN GENERATED table file=data/hardware/sensor-streams.yaml columns=stream,read_through,size,unit,no_reading_value where=page:hardware/depth-camera.md notes=no -->
| Stream | Read through | Size | Unit | Value for no reading |
|---|---|---|---|---|
| Color picture | `/depth_cam/rgb/image_raw` | 640 x 400 | does not apply | none |
| Distance picture | `/depth_cam/depth/image_raw` | 640 x 400 | mm (part maker's document) | 0 (inferred) |
| Infrared picture | `/depth_cam/ir/image` | 640 x 400 | does not apply | none |
| Colored points in space | `/depth_cam/points2` | 256000 places, as many as pixels; 8192000 bytes | m (part maker's document) | x, y and z all 0, in the unused places at the end of the list (inferred) |
<!-- END GENERATED -->

Four things matter to a program that reads them:

- **Check for 0 before you use a distance.** In two walks through a home, about two thirds of the pixels had none.
- **The place of a point in the list does not tell its pixel,** because the driver leaves out points without a distance and moves the others up. Leave out the points at 0, 0, 0. The message says that every
  point is valid (`is_dense`), which is not so.
- **The points are the largest message of the robot,** 8192000 bytes each. Subscribe to them only if you need them.
- **The infrared picture is off after a normal start.** The launch file (the file that starts the driver with its settings) on the examined robot sets `ir_enable` to false. [Settings](#settings) says how to change that, and why
  the picture is nearly blank if you change nothing else.

A color picture and the distance picture that belongs to it carry the same time stamp, so match them by it. By these stamps the camera made 13.5 sets a second at rest and
10.5 to 10.6 during walks, not the 15 that the launch file asks for. Single gaps lasted up to 1.0 s, so do not stop at the first late picture. Your program can receive fewer:
the measured rate of each topic and code hints are on [sensor interfaces](../api/sensor-interfaces.md#depth-camera). The exact message formats are in the
[reference section](#reference).

The camera itself can do more. [Another program than the maker's](../overview/as-examined.md#readings-under-another-system) asked the camera's library for 15 pictures a second, without ROS, and got 14.7 for an hour, with none left out. Beside four programs that each
kept a core busy it still got 14.2 to 14.6. That was with the robot still and the control board without power.
So the camera and its USB link can give more than 13.5, and something else probably holds the rate back (inferred). What that is, is not known, because library version, kernel and programs
all differed. Whether the camera can also give more than the 10.5 during walks was not tried.

The pictures also cost the computer one of its four processor cores. The maker's driver used 94 percent of a core on average, the most of all the maker's programs. So plan
a program of your own that computes much as if only three cores were there. The library alone is not that hungry: a small program on it used about 6 percent of a core. But it took only 10 sets a second, and it left out
the lining up, the removal of specks and the points.

How this is known: measured on 2026-12-28 and 2026-12-29; that 0 means no reading is inferred, as is the filling at the end of the point list. The units are the
manufacturer's. The driver's share of a core was measured on 2026-12-29, the rates without ROS on 2026-12-30 while the computer ran another system than the maker's. The rate of the points and the range of
their values have not been evaluated.

## Mounting and axes

To say where in the room a pixel lies, you also need to know where the camera was. It has no fixed place in the body: it hangs on `link4`, the part of the arm that `joint4` moves. So the
joints 1 to 4 carry the camera along, while turning the wrist (`joint5`) or the gripper does not move it.

ROS 2 says where things are by frames: a frame is a named point with three axes. The drawing follows the frames from the body (`base_link`) over the four moving parts of the arm to the camera, in the
pose that the arm takes after a start. In that pose the camera looks 29.2 degrees below level.

![The coordinate frames from base_link over link1 to link4 to the depth camera, seen from the right side, with the axes of each frame](../images/depth-camera/frames-from-body-to-camera.svg)

With all joints at zero the arm and the view point straight up. [Mechanical](mechanical.md#arm-and-gripper) shows how to work out the direction of view for any other pose,
and [manipulator](../api/manipulator.md) how to move the arm.

The last piece of the chain never changes. In the maker's robot model, the camera's frame `depth_cam_link` stands at -41.7, 0, 59.3 mm in `link4` and is turned by
0, -90, 0 degrees (roll, pitch, yaw: the turns about x, y and z). These numbers come from a drawing, not from the robot, so check them on your own robot before you do millimeter work. The exact joints are on
[robot description](../rebuild/robot-description.md#camera), size and mass on [mechanical](mechanical.md#size-and-mounting-of-boards-and-parts), and all frames of the robot on
[sensor interfaces](../api/sensor-interfaces.md#coordinate-frames).

How this is known: Hiwonder's code (the robot model), and the pose after a start from the frames that the robot published on 2026-12-29.

### Frames of the camera

The pictures do not name `depth_cam_link` but two more frames, whose axes point the way that picture programs expect:

| Frame | Which way its axes point | Sent by |
|---|---|---|
| `depth_cam_link` | x along the view | the robot model |
| `depth_camera_link`, named in the depth picture and the points | z along the view, x to the right in the picture, y down | the maker's launch file |
| `rgb_camera_link`, named in the color picture | the same | **two programs:** the camera's driver and the maker's launch file |

**Do not look up `rgb_camera_link`,** because its two senders disagree. The launch file puts both lenses at the point of `depth_cam_link`. The driver puts the color lens about
10 mm beside the depth lens, from the camera's own calibration. A listening program keeps the message that came last; on 2026-12-29 one that was started late got the launch file's.
Work out the place of a thing in `depth_cam_link` instead, which only the robot model sends
([formula](../rebuild/lidar-and-camera-integration.md#turn-a-depth-pixel-into-a-point)).

By the drawings, neither of the two places is right. In the robot model's shape of the camera, `depth_cam_link` lies on neither lens. Seen from behind the camera, in the direction of view, the infrared lens
is 20 mm and the color lens 10 mm to the left of it. The color lens therefore lies 10 mm to the *right* of the infrared one, but the driver publishes it 10 mm to the left. The numbers, and what a rebuild should publish instead, are on
[lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md#where-the-lenses-are).

How this is known: the frames and their two senders measured; the places of the lenses inferred, from the model's drawing and the
[Aurora 930 specification](../overview/references.md#deptrum-aurora-930-data-sheet) section 4, not measured on the robot.

## Lens calibration

The place of the camera is one half of the way from a pixel to a point in the room. The other half is the lens: its focal length and center tell in which direction a pixel looks. The camera holds these
values as its own factory calibration. The driver reads them at every start and publishes them on two topics:

| Topic | Holds |
|---|---|
| `/depth_cam/rgb/camera_info` | focal length, center and distortion of the color lens |
| `/depth_cam/depth/camera_info` | the same for the infrared lens, from which the depth is made |

**Use the values of `/depth_cam/rgb/camera_info` for both pictures.** As shipped, the setting `align_mode` is on, by which the library lines the distance picture up with the color picture, so that the same pixel of
both shows about the same spot. With the other topic's values your points come out about 13 rows, or 1.8 degrees, too high or too low. The formula is on
[lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md#turn-a-depth-pixel-into-a-point).

The values differ from camera to camera, so read them from the topic and never copy them from another robot. The pictures themselves are not corrected for distortion, the way in which a lens bends straight lines. Rounded values of the examined camera, to compare
yours with, are on [camera calibrations](../rebuild/camera-calibrations.md).

The lining up works well for near things. Up to 2.5 m away the edges of the color picture lay within 1 pixel of the outlines in the distance picture, in one case 3, and from 2.5 to 4 m they lay 3 to 4 pixels beside
them. So if you find a thing by its outline in the color picture, take its distance from pixels some way inside that outline. An error of 13 rows would have shown, so these recordings confirm which lens values fit.

Lining up also leaves the edges of the distance picture empty. In 3260 recorded pictures no distance stood outside the columns 6 to 615 and the rows 0 to 370
([why](../rebuild/depth-camera-library.md#from-message-to-picture)), so keep a thing that you want to measure away from the edge, above all the lower one.

How this is known: the topics and the empty edges measured; `align_mode` from the
[driver source](../overview/references.md#deptrum-aurora-930-ros2-driver-source), its usage document; the error of 13 rows worked out from the two sets of lens values.
How well the edges meet was measured in ordinary scenes of two walks on 2026-12-28, not with a test object.

## What it can see

Even a pixel worked out correctly helps only if the camera measured something there. How far, how wide and how completely it sees decides where you must hold it. The table says what the examined
camera did. Look first at the pixels without a distance:

<!-- BEGIN GENERATED table file=data/hardware/sensor-specifications.yaml columns=quantity,measured_value,unit,conditions,known_by where=page:hardware/depth-camera.md,kind:measured -->
| Quantity | Measured | Unit | Conditions | Known by |
|---|---|---|---|---|
| Picture sizes that the camera offers | 320 x 200, 480 x 300, 640 x 400 | pixels | Listed by the driver when it was started on 2026-12-28; the sizes are numbered 0 to 2, and 2 is in use | measured |
| Pictures per second | 13.5 at rest; 10.5 to 10.6 in recordings with walking | Hz | From the time stamps in the pictures: 134 color pictures in 10 seconds, and 1566 and 1693 in two walks, all on 2026-12-28 | measured |
| Pictures per second through the camera's library, without the maker's programs | 14.7; 14.2 to 14.6 beside four busy programs | Hz | Color pictures of 640 x 400 on 2026-12-30, library 1.1.19, 15 a second asked for; 60 minutes undisturbed and twice 60 seconds under load | measured |
| Processor time of the maker's camera driver | 94 | percent of one of the four cores | Average over the 18 h 52 min since the start of the computer, 2026-12-29: 17 h 44 min. All of the maker's programs running, infrared picture off, robot not moving | measured |
| Field of view of the color picture | about 75 across, 51 up and down | degrees | Lens distortion not taken into account | inferred |
| Field of view of the depth picture | about 74 across, 51 up and down | degrees | Lens distortion not taken into account | inferred |
| Distance between the infrared and the color lens | about 10 | mm | From the calibration that the driver printed on 2026-12-28 | inferred |
| Pixels without a distance | 65 and 67 on average (49 to 81 in single pictures) | percent | Two walks through a home on 2026-12-28, all 3260 pictures, pixels with the value 0 | measured |
| Pixels without a distance in a still view with near walls and floor | 29 to 35 | percent | Three single pictures on 2026-12-29 and 2026-12-30, library 1.1.19, infrared exposure as the camera has it; half of the distances below 0.87 to 0.95 m | measured |
| Shift of the picture from one to the next while walking, upper arm up | 3.0 to 3.2 up and down, 1.6 to 1.8 sideways; 11 to 12 and 7 to 8 | pixels | Half of all shifts are smaller than the first figures, 95 of 100 smaller than the second. Color pictures of 640 x 400, about 0.095 s apart; maker's gait 2, stride 40, time 1.0, one walk out and back on 2026-12-28, camera level. Arm: joint2 0.922, joint3 -1.550, joint4 -0.955 rad | measured |
| Shift of the picture from one to the next while walking, upper arm low | 1.2 to 1.3 up and down, 1.2 sideways; about 6 and 6 to 7 | pixels | Half of all shifts are smaller than the first figures, 95 of 100 smaller than the second. Color pictures of 640 x 400, about 0.095 s apart; maker's gait 2, stride 40, time 1.0, one walk out and back on 2026-12-28, camera level. Arm: joint2 1.424, joint3 -1.562, joint4 -1.466 rad | measured |
| Smallest and largest distance given | 152 and 4000 | mm | The same pictures; not a test of the limits. The unit is the one that the camera manufacturer's guide states | measured |
| Places with a distance, by how far away the lidar saw something | 45 to 63 at 1 to 3 m, 30 to 42 at 3 to 3.5 m, under 0.5 at 4.2 to 5 m | percent | Two walks through a home on 2026-12-28, at the level of the lidar, not while turning | measured |
| Floor pixels without a distance | 7 to 8 at 0.8 to 1.0 m, 37 to 45 at 1.25 to 1.5 m, 88 and more beyond 1.5 m | percent | Two walks on one indoor floor on 2026-12-28, the camera level and about 0.35 m above it | measured |
| Distance by the camera minus distance by the lidar, straight ahead | 3 to 11 at 1.2 to 2 m, 24 to 38 at 2 to 3 m, 89 to 103 at 3 to 4.1 m | mm | Medians of two walks on 2026-12-28, upright surfaces; the last figure rests on 38 and 36 readings | measured |
| Spread of a distance from picture to picture | 2 at 0.7 to 1.0 m, 5 at 1.0 to 1.5 m, 15 to 16 at 2.0 to 2.5 m, 49 to 52 at 3 to 4 m | mm | Robot standing at the start of two walks on 2026-12-28; standard deviation, median of the pixels that always had a distance | measured |
| Strip without distances beside a nearer thing | 7 on its right side, 16 to 17 on its left side | pixels | Median width along the rows of the picture, two walks on 2026-12-28 | measured |
| Shift between the edges of the color picture and the outlines of the depth picture | 0 to 1 up to 2.5 m, once 3; 3 to 4 from 2.5 to 4 m | pixels | The larger of the shift sideways and the shift up or down; ordinary scenes of two walks on 2026-12-28, no test object | measured |

- **Picture sizes that the camera offers:** Another source says: Hiwonder's page on the camera and its manual name 320 x 240 as the second size.
- **Pictures per second:** Single gaps lasted up to 1.0 s. Color and depth pictures come in pairs with the same time stamp.
- **Pictures per second through the camera's library, without the maker's programs:** Measured while the computer ran another system than the maker's, only the computer powered, robot not moving; one robot. In the two runs under load a second reader, which took color and depth unpacked, got 14.3 and 10.0 sets a second. The maker's driver was not tried with all other programs stopped.
- **Processor time of the maker's camera driver:** For comparison, a small program on the library 1.1.19 used about 6 percent at 640 x 400 and 3 percent at 320 x 200. It did less: 10 sets a second, without lining up, removal of specks and points, and under another system than the maker's.
- **Field of view of the color picture, Field of view of the depth picture:** Reasoning: Worked out from the focal length in the calibration that the camera reports and the size of the picture. Another source says: The table in the manufacturer's data sheet states 70 across and 48 up and down, each +-3 degrees; the drawing in section 4 of the same data sheet shows 74 and 51.
- **Distance between the infrared and the color lens:** The maker's launch file nevertheless puts the frames of the two pictures at the same point. Reasoning: The driver prints the shift between the two lenses without a unit. Its source divides the same numbers by 1000 for a message that is in meters, so they are millimeters.
- **Pixels without a distance in a still view with near walls and floor:** Measured while the computer ran another system than the maker's, only the computer powered, robot not moving; one robot. The picture with 29 percent was not lined up with the color, so it lacks part of the empty edge that the other two have. Library and exposure differ from those of the walks.
- **Smallest and largest distance given:** Values below 489 came only as 129 pixels in 6 pictures of one walk; the smallest in the other walk was 502. Values above 3000, the end of the stated working distance, do occur; 4000 is where the driver is set to cut off.
- **Places with a distance, by how far away the lidar saw something:** In one walk the distances thinned out from 3 m on, in the other they ended at the driver's limit of 4 m.
- **Floor pixels without a distance:** At 1.5 to 2 m the camera saw the floor at 11 to 12 degrees.
- **Distance by the camera minus distance by the lidar, straight ahead:** In all directions and nearer than 2 m the median difference was at most 2.3 percent, and there the camera read up to 18 mm too short. The lidar's own error was not checked, and no tape was used.
- **Strip without distances beside a nearer thing:** Its cause is not settled.
- **Shift between the edges of the color picture and the outlines of the depth picture:** The last pixel with a distance on a nearer thing lay 1 pixel before the color edge on its right side and 2 to 3 on its left side (median).
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

On the walks about two of three pixels had no distance. With the robot standing still before near walls and floor it was only about one of three. So the share probably depends most on what stands in front of the camera (inferred). A program that looks at one single pixel will therefore often find nothing there, so let it look at the pixels around it too.
The view itself is about 75 degrees across and 51 up and down, for color and distance nearly alike (inferred).
What lies outside it you reach by moving the arm.

### Where distances are missing

The recordings of the two walks show four kinds of places that stay empty:

- **Things beyond about 4 m.** Where the lidar saw something 4.2 to 5 m away, the camera gave practically nothing. In one walk the distances thinned out from 3 m on. In the other they ended at 4.000 m,
  where the driver is set to cut, so a higher limit may gain you little (inferred).
- **Floor farther than about 1.5 m.** With the camera level and about 0.35 m above the floor, at least 88 percent of these pixels had no distance. At 0.8 to 1.0 m it was only 7 to 8 percent. So an empty
  patch of floor ahead does not mean that there is a hole.
- **Dark wood, glass, sunlit glossy tiles, thin frames and legs.** Of the places where the lidar saw something 1 to 3 m away, only about half had a distance. **So never take an empty place for a free way,** and ask the
  lidar too.
- **A strip along outlines.** Beside a nearer thing the pixels are empty, about 7 wide on its right side and 16 to 17 on its left. What makes the strip is not settled.

How this is known: measured in all 3260 pictures of two walks on 2026-12-28, in one home by daylight and with the maker's settings; the materials were named by looking at the pictures. No single surface was tested.

### How far you can trust a distance

The distances that do arrive are not all equally good. The manufacturer states a working distance of 150 to 3000 mm, and Hiwonder one of 300 to 3000 mm. But as shipped, the driver passes on distances up to
4000 mm. So treat everything beyond 3000 mm as a hint, not as a measurement. At 1 m the manufacturer states an accuracy of 8 mm and a precision of 7 mm; at 0.5 m the precision is 3 mm. Nobody has checked
these figures with a tape measure. All stated figures are in the [reference section](#reference).

A comparison with the robot's lidar fits that advice. On upright surfaces nearer than 2 m the two differed by at most 2.3 percent (median). Farther away the camera reads too long: straight ahead by 24 to 38 mm at 2 to
3 m, and by 89 to 103 mm at 3 to 4.1 m, where there were few readings. The lidar's own error is in these numbers too. A single distance also jumps from picture to picture, while nothing moves: by about 2 mm
at 0.7 to 1 m, 5 mm at 1 to 1.5 m, 15 mm at 2 to 2.5 m and 50 mm at 3 to 4 m. So let a program that reacts to a change ask for more change the farther away the thing is.

**While the robot walks, the whole picture jumps.** The body nods and rolls in every step ([specifications](specifications.md#how-the-body-moves-while-it-walks)), and the arm carries the camera. With the upper arm up, half of all pictures
were shifted by more than 3 pixels up or down against the one before, and one in twenty by more than 11. With the upper arm tipped low over the body, and the camera again level, it was about half as much or less up and
down; sideways the gain was small. So a program that compares two pictures must take the shift of the whole picture out first, or the robot must stand. Keep the arm low while it walks if the
pictures matter. This is one comparison of two walks, so take the direction from it and not the factor.

How this is known: the table marks each row; the comparison and the spread from the two walks; the shift was measured in the recorded pictures of 2026-12-28 ([picture-shift.csv](../evidence/2026-12-28-walking-body-and-camera/picture-shift.csv)), and that the arm is the cause is inferred; the stated figures from the [Aurora 930 specification](../overview/references.md#deptrum-aurora-930-data-sheet) section 3 and the maker's
[page on the camera](../overview/references.md#maker-aurora-930-introduction) section 1.3.

## Settings

Some of these limits are set by the parameters of the driver (named values that a program is started with): the rate, the picture size and the farthest distance that it passes on. **The driver reads them once, when it
starts.** `ros2 param set` is accepted and changes nothing. So put the value into the launch file `/home/ubuntu/ros2_ws/src/peripherals/launch/include/aurora930_launch.py` in the container, or give it as an
argument, and [start the camera program again](../software/operations.md#restart-one-program). The robot does not move, but all pictures stop until the program runs again. If you start it
[with more shared memory](../software/operations.md#restart-the-camera-program-with-larger-shared-memory), the same restart also cures the pictures that stop arriving. To undo a change, write the old value
back and start the program once more. The steps for the infrared picture, with the command that shows whether it arrives, are on
[sensor interfaces](../api/sensor-interfaces.md#switch-a-stream-on-or-off).

One parameter in that file must stay as it is:

<!-- BEGIN GENERATED hazards id=camera-firmware-parameter -->
- HAZARD: **A camera parameter writes firmware into the camera.** Do not set the parameter `update_file_path` of the depth camera's driver. With any text in it the driver sends that file to the camera as a firmware update at the start and then exits. A wrong file or a lost supply can make the camera unusable. Leave it empty, as the maker's launch file does. (Known by: inferred.)
<!-- END GENERATED -->

Of the others, these are worth knowing. Look up in the first column what you want to be different. Except for `ir_enable`, no change was tried on the robot:

| To change | Parameter | As shipped | What you can set |
|---|---|---|---|
| Rate of all pictures | `ir_fps` | 15 | 5, 10, 12 or 15. Another value ends the driver. `rgb_fps` has no effect on this camera |
| Picture size | `resolution_mode_index` | 2 | 0 is 320 x 200, 1 is 480 x 300, 2 is 640 x 400, as the camera reported |
| Which streams are sent | `rgb_enable`, `depth_enable`, `ir_enable`, `point_cloud_enable` | all true but `ir_enable` | true or false |
| Exposure of the infrared camera | `exposure_enable`, `exposure_time` | true, 10: fixed at 1.0 ms, whatever the light | 1 to 31, in steps of 0.1 ms; `false` in the first gives automatic exposure |
| Sensitivity of the infrared camera | `gain_enable`, `gain_value` | true, 10 | 10 to 159; more gives a brighter picture with more noise |
| Nearest and farthest depth | `minimum_filter_depth_value`, `maximum_filter_depth_value` | 150, 4000 | in mm; the camera is specified only up to 3000 mm |
| Strength of the dot projector | `laser_power` | 1 | 1 automatic, 2 indoors, 3 outdoors |

**When you switch on the infrared picture, change the exposure too.** With the maker's 1.0 ms and gain 10 the picture was nearly blank on the examined robot, and the room could not be seen. Of the pixels that were not 0, 98 percent lay between 40 and 54
of 255. Color and distances of the same moments were normal. Read through its library, in a program that set no exposure, the same camera gave a picture whose pixels spread from 37 to 136, though of another view at another
time. So the fixed short exposure is the likely cause (inferred). Try `exposure_enable` false first (not tried on the robot). Look at the distances again afterwards, because they are made from the same lens.

**In the one clear infrared picture there were no dots to see.** That picture, read through the library, was even and brightest on the floor just ahead, without any pattern. Yet 71 percent of the pixels in the depth picture of
the same run had a distance. In the nearly blank pictures of the maker's driver a [faint grain](../evidence/2026-12-28-camera-pictures/README.md) is there, about as strong as the picture's own noise, which may be the dots (inferred). So an infrared picture without dots does not mean that the projector is broken, and you cannot work out distances of your own from it. Perhaps the camera lights this picture with its
[infrared lamp](../rebuild/lidar-and-camera-integration.md#where-the-lenses-are) and takes the dots in a second exposure that it keeps to itself (inferred).

A smaller picture or a lower rate has a price: at any other size or rate than the shipped one, the library [no longer removes specks](../rebuild/depth-camera-library.md#from-message-to-picture) from the
distance picture (inferred).

Three things you may look for are not there. No parameter changes exposure or white balance of the color picture. The driver has 17 parameters that it reads and never uses with this camera, because they are meant for others of the
same manufacturer. And the parameter `enable_imu` reads true, but the camera gives no motion data.

The driver's launch file runs only if the maker's switch for the camera type names this camera; the switches are on [configuration](../software/configuration.md). How the driver is built, started and
renamed is on [lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md#build-the-camera-driver) and in
[Hiwonder's guide to the camera driver](../overview/references.md#maker-aurora-930-ros-guide). Where it comes from is on [software stack](../software/software-stack.md).

How this is known: the shipped values from Hiwonder's code and the running robot; what each parameter does inferred from the
[driver's public source](../overview/references.md#deptrum-aurora-930-ros2-driver-source), whose files are the same as the robot's; the picture sizes measured. The brightness of the infrared picture was
measured on 2026-12-28 and, through the library, on 2026-12-29. That it shows no dots was [seen in one picture](../evidence/2026-12-29-camera-public-library/README.md), while the computer ran another system than the maker's. The price of another size or rate was
read in the machine code of the library, in a version slightly older than the robot's.

## Connector and cable

When no picture comes at all, look at the cable before you look at the settings, because one cable carries both the supply and the pictures. It runs from the camera's own small socket to the upper left USB socket of the computer, which feeds the camera with 5 V.

To see whether the computer finds the camera, run `lsusb -d 3251:1930` on the computer. One line means that supply and data arrive. No line means that the computer does not see the camera, so check
the cable and both of its ends.

A line now does not prove a good contact. The examined camera left USB 23 times on one day and came back by itself each time, mostly at times when somebody was handling the robot, and ten times within 8 seconds while it was picked up ([what to do](#known-limits)). So if pictures
have short gaps, move the cable gently near each plug while `dmesg -w` runs on the computer. Every `USB disconnect` of the camera's line is one loss. Whether the plug or the cable is at fault on the examined robot is not
known, because nobody has looked.

You need the contacts of the camera's socket only if you make or repair that cable. VBUS is the 5 V of a USB cable, and D+ and D- are its two data lines. Seen from the front of the camera with the socket on the lower edge, pin 1 is at the left end:

<!-- BEGIN GENERATED table file=data/hardware/pins.yaml columns=pin,signal,direction where=board:depth-camera notes=no -->
| Pin | Signal | Direction |
|---|---|---|
| 1 | VBUS, supply | power-in |
| 2 | VBUS, supply | power-in |
| 3 | USB D+ | both |
| 4 | USB D- | both |
| 5 | ground | ground |
| 6 | ground | ground |
<!-- END GENERATED -->

Mind that D+ comes before D-. The camera takes 5 V plus or minus 10 percent, so at most 5.5 V.

The camera asks for a supply that can give 1.5 A, but two USB sockets of the computer, one above the other, give at most 1 A together ([computer](computer.md#connectors)). The camera runs from its socket all the
same: the manufacturer states an average power of at most 1.6 W. Its real current has not been measured. So put nothing that draws much into the USB socket below it.

The family of the plug is not known, and the pitch of 1.25 mm (inferred) comes from the robot model, so buy the camera with its cable. All cables are on [wiring](wiring.md). How to join this one to a USB plug, and the
bracket, are on [lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md#wire-the-camera).

How this is known: the contacts and the supply from the [Aurora 930 specification](../overview/references.md#deptrum-aurora-930-data-sheet) sections 3 and 5; the cable from Hiwonder's manual; the USB address
measured. The 1 A is NVIDIA's statement about its own board, not measured on the robot's. The losses were [read in the kernel's messages](../evidence/2026-12-31-camera-lost-on-usb/README.md) of 2026-12-31, on battery, while
the computer ran another system than the maker's.

## Known limits

Five problems are known. The worst is the first: the pictures stop, while the small messages beside them go on. No message says that something is wrong, so let your
program note the time of the last picture. The second makes a gap of about 2 seconds, which ends by itself. It was seen on the examined robot only, mostly while somebody handled it, and may be a fault of that one. The third concerns
you only if a second computer reads the pictures. The other two put points in the wrong place, also without any warning.

<!-- BEGIN GENERATED problems page=hardware/depth-camera.md -->
### Camera pictures stop arriving after some minutes

- **Affects:** depth camera topics
- **What you see:** Programs receive fewer and fewer color and depth pictures and, after some minutes, none; small messages such as the camera's calibration keep arriving.
- **Why:** A color picture (0.77 MB) is larger than, and a depth picture (0.51 MB) about as large as, the shared-memory block of about 0.5 MB that the camera program's messaging library (Fast DDS) uses by default, so pieces are discarded. Why the loss grows to total is not explained. (inferred)
- **What to do:** Start the camera program again with a Fast DDS settings file that asks for a 64 MB block (software/operations.md, section "Restart the camera program with larger shared memory").
- **Known by:** measured
- **Evidence:** pending: recordings and notes of 2026-12-28

### The camera drops off USB and comes back

- **Affects:** all pictures of the depth camera
- **What you see:** No picture comes for about 2 seconds. The maker's driver prints `DeviceConnectedCallback type:2` and once `Get frames error,139280`, and then goes on.
- **Why:** Not known. It happened under the maker's system and under another one with another kernel, so the maker's system alone is not the cause. Most losses fell into times when somebody was handling the robot, three while the arm moved or the robot turned on the spot. So a loose plug or a strained cable at the camera is suspected (inferred); nobody has looked. The camera itself probably kept running, because the counter of its starts read the same before and after the two losses under the maker's system (inferred).
- **What to do:** Look at both plugs of the camera's cable, with the robot switched off, and see that the arm does not pull at it. With the maker's driver there is nothing to restart: pictures came again 2.0 and 2.3 seconds after the two losses seen. Let your program bear such a gap. A program of your own on the camera's library must ask for this recovery, or close the camera and open it again (rebuild/lidar-and-camera-camera-driver.md, section "When the camera drops off USB").
- **Known by:** measured
- **Evidence:** [evidence/2026-12-28-camera-lost-on-usb/driver-output.txt](../evidence/2026-12-28-camera-lost-on-usb/driver-output.txt); [evidence/2026-12-28-camera-start/driver-output.txt](../evidence/2026-12-28-camera-start/driver-output.txt); [evidence/2026-12-31-camera-lost-on-usb/kernel-all-losses.txt](../evidence/2026-12-31-camera-lost-on-usb/kernel-all-losses.txt); [evidence/2026-12-31-camera-lost-on-usb/robot-at-the-losses.csv](../evidence/2026-12-31-camera-lost-on-usb/robot-at-the-losses.csv)

### One slow reader can slow every camera stream

- **Affects:** all topics of the depth camera
- **What you see:** While a second computer received the camera pictures over USB, every camera topic fell to 1.2 messages a second, the small lens values and the points included. A student team saw this on its own ROSpider, with a faster computer, for 30 seconds. It was not tried on the examined robot.
- **Why:** The driver publishes all streams one after another from one thread, reliably and with a queue of 1, and ROS 2's messaging library by default sends inside the thread that publishes. So while it is busy with one slow reader, everybody waits. (inferred)
- **What to do:** Do not subscribe to the full pictures or the points from a second computer. Shrink or compress them in a program on the robot, and send that. If all camera topics are slow at once, end the readers one by one and watch the rate with `ros2 topic hz`.
- **Known by:** inferred
- **Evidence:** [rospider-2nd-robot-measurements](../overview/references.md#rospider-2nd-robot-measurements) section 13; [deptrum-aurora-930-ros2-driver-source](../overview/references.md#deptrum-aurora-930-ros2-driver-source) src/ros2_device.cc function FramePublisherThread

### The color camera frame is published with two different places

- **Affects:** frame `rgb_camera_link`
- **What you see:** Two programs can disagree by about 10 mm about where the color camera sits.
- **Why:** The camera driver publishes the frame relative to `depth_camera_link` with the camera's own calibration, and the maker's launch file publishes it again relative to `depth_cam_link` with no offset. Each listening program keeps the message that reached it last.
- **What to do:** Do not look this frame up. Do not use the driver's offset as it stands either: by the camera's drawing the color lens lies 10 mm to the right of the infrared lens in the picture's direction, and the driver publishes 10 mm to the left (inferred). In a rebuild publish one frame for both (rebuild/lidar-and-camera-integration.md).
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topic /tf_static, publishers; pending: reading of 2026-12-28, camera-restarted.log, Ir to Rgb Extrinsic; robot:/home/ubuntu/ros2_ws/src/peripherals/launch/include/aurora930_launch.py; [ros2-geometry2-source](../overview/references.md#ros2-geometry2-source) tf2/src/static_cache.cpp, insertData

### The lens values published for the depth picture belong to another lens

- **Affects:** `/depth_cam/depth/camera_info`
- **What you see:** Points worked out from the depth picture with the values of `/depth_cam/depth/camera_info` are off by about 13 rows, about 1.8 degrees up or down on the examined camera.
- **Why:** The camera lines the depth picture up with the color picture (`align_mode`), but the driver goes on publishing the infrared lens's values beside it. The first points of three stored messages of `/depth_cam/points2` fall on whole pixels only with the color lens's values, and in the recordings of two walks the edges of both pictures lie on each other, not 13 rows apart.
- **What to do:** Use the values of `/depth_cam/rgb/camera_info` for the depth picture too, without lens distortion.
- **Known by:** measured
- **Evidence:** [evidence/2026-12-28-camera-pictures/color-against-depth.csv](../evidence/2026-12-28-camera-pictures/color-against-depth.csv); [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topics /depth_cam/points2, /depth_cam/rgb/camera_info and /depth_cam/depth/camera_info; pending: reading of 2026-12-28, topics.json and topics-first.json, topic /depth_cam/points2; [deptrum-aurora-930-ros2-driver-source](../overview/references.md#deptrum-aurora-930-ros2-driver-source) src/ros2_device.cc function FramePublisherThread
<!-- END GENERATED -->

## Reference

These are the complete tables behind the sections above, for looking up an exact name or figure. The one that programs need most often stands open: the message format of each
stream, with its rate by the time stamps. All of it was measured, unless a cell says otherwise.

<!-- BEGIN GENERATED table file=data/hardware/sensor-streams.yaml columns=stream,read_through,format,rate_hz,range where=page:hardware/depth-camera.md -->
| Stream | Read through | Format | Rate at the sensor (Hz) | Range as delivered |
|---|---|---|---|---|
| Color picture | `/depth_cam/rgb/image_raw` | sensor_msgs/msg/Image, bgr8: 8 bits each of blue, green and red, 768000 bytes | 13.5 (measured) | 0 to 255 |
| Distance picture | `/depth_cam/depth/image_raw` | sensor_msgs/msg/Image, mono16: 16-bit whole numbers, low byte first, 512000 bytes | 13.5 (measured) | 152 to 4000 seen in walks 2 and 3, below 489 only a few specks |
| Infrared picture | `/depth_cam/ir/image` | sensor_msgs/msg/Image, mono8: 8 bits of brightness, 256000 bytes | 13.5 (measured) | 0 to 255 |
| Colored points in space | `/depth_cam/points2` | sensor_msgs/msg/PointCloud2, 32 bytes a point: x, y, z and the color as 32-bit floating point at bytes 0, 4, 8 and 16; the color's four bytes are blue, green, red and 0 | unknown (read it from the robot while it is switched on) | unknown (read it from the robot while it is switched on) |

- **Color picture:** A color picture and the depth picture that belongs to it carry the same time stamp. By their time stamps the pictures came 13.5 times a second in ten seconds at rest and 10.5 to 10.6 times a second during the walks of 2026-12-28; the 15 that the launch file asks for was not reached. The camera itself comes close to it. Read through its library, without the maker's programs, it gave 14.7.
- **Distance picture:** The camera lines this picture up with the color picture before it sends it (align_mode is on), so pixel for pixel it belongs to the color lens, not to the infrared lens whose values are on /depth_cam/depth/camera_info. To turn a pixel into a point use the values of /depth_cam/rgb/camera_info; the camera's own points are made that way. Edges of the two pictures meet within about 1 pixel up to 2.5 m and within 3 to 4 farther away.
- **Infrared picture:** Not there after a normal start: the launch file on the examined robot switches this stream off. It was switched on for the reading of 2026-12-28. With the maker's exposure it was then nearly blank: 98 percent of the pixels that were not 0 lay between 40 and 54. Another source says: The public version of the launch file (src/peripherals/launch/include/aurora930.launch.py) switches the infrared stream on.
- **Colored points in space:** By far the largest message of the robot. Points without a distance are left out and the others moved up, so the place of a point in the list does not tell its pixel. The points are measured from the color lens although the message names the frame depth_camera_link. The message says that every point is valid (is_dense), which is not so; leave out the points at 0, 0, 0.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

<details>
<summary>All 43 parameters of the driver, and those of the two programs that publish the camera's frames</summary>

The nodes named `/static_transform_publisher_<random>` are the two programs that the launch file starts beside the driver, to publish `depth_camera_link` and `rgb_camera_link`.

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,node,shipped_value,unit,set_in,effect,known_by where=page:hardware/depth-camera.md -->
| Parameter | Node | Value as shipped | Unit | Set in | Effect | Known by |
|---|---|---|---|---|---|---|
| frame_id | /static_transform_publisher_&lt;random> | depth_cam_link | does not apply | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | The frame in which the position and turn below are given: the camera as named in the robot model. (part maker's document) | measured |
| child_frame_id | /static_transform_publisher_&lt;random> | depth_camera_link | does not apply | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | The name of the frame that this node adds, for the depth camera. (part maker's document) | measured |
| translation.x | /static_transform_publisher_&lt;random> | 0.0 | m | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | How far the added frame is shifted along x. (part maker's document) | measured |
| translation.y | /static_transform_publisher_&lt;random> | 0.0 | m | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | How far the added frame is shifted along y. (part maker's document) | measured |
| translation.z | /static_transform_publisher_&lt;random> | 0.0 | m | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | How far the added frame is shifted along z. (part maker's document) | measured |
| rotation.x | /static_transform_publisher_&lt;random> | -0.49999984146591736 | does not apply | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | The x part of the turn of the added frame, as a quaternion. (part maker's document) | measured |
| rotation.y | /static_transform_publisher_&lt;random> | 0.49960183664463337 | does not apply | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | The y part of the turn of the added frame, as a quaternion. (part maker's document) | measured |
| rotation.z | /static_transform_publisher_&lt;random> | -0.49999984146591736 | does not apply | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | The z part of the turn of the added frame, as a quaternion. (part maker's document) | measured |
| rotation.w | /static_transform_publisher_&lt;random> | 0.5003981633553667 | does not apply | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | The w part of the turn of the added frame, as a quaternion. (part maker's document) | measured |
| frame_id | /static_transform_publisher_&lt;random> | depth_cam_link | does not apply | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | The frame in which the position and turn below are given: the camera as named in the robot model. (part maker's document) | measured |
| child_frame_id | /static_transform_publisher_&lt;random> | rgb_camera_link | does not apply | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | The name of the frame that this node adds, for the color camera. (part maker's document) | measured |
| translation.x | /static_transform_publisher_&lt;random> | 0.0 | m | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | How far the added frame is shifted along x. (part maker's document) | measured |
| translation.y | /static_transform_publisher_&lt;random> | 0.0 | m | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | How far the added frame is shifted along y. (part maker's document) | measured |
| translation.z | /static_transform_publisher_&lt;random> | 0.0 | m | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | How far the added frame is shifted along z. (part maker's document) | measured |
| rotation.x | /static_transform_publisher_&lt;random> | -0.49999984146591736 | does not apply | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | The x part of the turn of the added frame, as a quaternion. (part maker's document) | measured |
| rotation.y | /static_transform_publisher_&lt;random> | 0.49960183664463337 | does not apply | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | The y part of the turn of the added frame, as a quaternion. (part maker's document) | measured |
| rotation.z | /static_transform_publisher_&lt;random> | -0.49999984146591736 | does not apply | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | The z part of the turn of the added frame, as a quaternion. (part maker's document) | measured |
| rotation.w | /static_transform_publisher_&lt;random> | 0.5003981633553667 | does not apply | peripherals/launch/include/aurora930_launch.py, arguments of static_transform_publisher | The w part of the turn of the added frame, as a quaternion. (part maker's document) | measured |
| rgb_enable | /aurora/aurora | true | does not apply | peripherals/launch/include/aurora930_launch.py, argument rgb_enable | Whether the driver opens the color picture topics and publishes on them. (part maker's document) | Hiwonder's code |
| depth_enable | /aurora/aurora | true | does not apply | peripherals/launch/include/aurora930_launch.py, argument depth_enable | Whether the driver opens the depth picture topic and publishes on it. (part maker's document) | Hiwonder's code |
| ir_enable | /aurora/aurora | false | does not apply | peripherals/launch/include/aurora930_launch.py, argument ir_enable | Whether the driver opens the infrared picture topic and publishes on it. (part maker's document) | Hiwonder's code |
| point_cloud_enable | /aurora/aurora | true | does not apply | peripherals/launch/include/aurora930_launch.py, argument point_cloud_enable | Whether the driver opens the point cloud topic and publishes on it. (part maker's document) | Hiwonder's code |
| rgbd_enable | /aurora/aurora | true | does not apply | peripherals/launch/include/aurora930_launch.py, argument rgbd_enable | If true, color, depth and infrared pictures are taken from the camera as one combined stream and the points carry color; if false, as separate streams, and the points have no color. (part maker's document) | Hiwonder's code |
| boot_order | /aurora/aurora | 1 | does not apply | peripherals/launch/include/aurora930_launch.py, argument boot_order | With several cameras (device_numbers above 1), the place of this program in the order in which the cameras are opened; above 1 it is also added to the frame names. (part maker's document) | Hiwonder's code |
| ir_fps | /aurora/aurora | 15 | pictures per second (part maker's document) | peripherals/launch/include/aurora930_launch.py, argument ir_fps | The rate of the infrared and depth pictures; the color pictures follow it. Pictures that arrive can be fewer. (part maker's document) | Hiwonder's code |
| rgb_fps | /aurora/aurora | 15 | does not apply | peripherals/launch/include/aurora930_launch.py, argument rgb_fps | None with this camera: the driver reads the value and never uses it. The color pictures follow ir_fps. (part maker's document) | Hiwonder's code |
| exposure_enable | /aurora/aurora | true | does not apply | peripherals/launch/include/aurora930_launch.py, argument exposure_enable | If true, automatic exposure is switched off and exposure_time is used; if false, the camera chooses the exposure. (part maker's document) | Hiwonder's code |
| exposure_time | /aurora/aurora | 10 | 0.1 ms (part maker's document) | peripherals/launch/include/aurora930_launch.py, argument exposure_time | Exposure of the infrared camera, from which the depth is worked out. Used only if exposure_enable is true. (part maker's document) | Hiwonder's code |
| gain_enable | /aurora/aurora | true | does not apply | peripherals/launch/include/aurora930_launch.py, argument gain_enable | If true, gain_value is set in the camera when the driver starts. (part maker's document) | Hiwonder's code |
| gain_value | /aurora/aurora | 10 | does not apply | peripherals/launch/include/aurora930_launch.py, argument gain_value | Gain of the infrared camera: a higher value gives a brighter picture with more noise. Used only if gain_enable is true. (part maker's document) | Hiwonder's code |
| usb_port_number | /aurora/aurora | '' | does not apply | peripherals/launch/include/aurora930_launch.py, argument usb_port_number | Chooses the camera by the USB port it is plugged into. Empty: not used. (part maker's document) | Hiwonder's code |
| threshold_size | /aurora/aurora | 110 | unknown (ask Hiwonder) | peripherals/launch/include/aurora930_launch.py, argument threshold_size | Threshold for the removal of noise points from the picture. (part maker's document) | Hiwonder's code |
| depth_correction | /aurora/aurora | true | does not apply | peripherals/launch/include/aurora930_launch.py, argument depth_correction | Switches on the camera's own correction of errors in the depth values. By the driver's document it makes sense only with align_mode true and equal sizes of infrared and color picture. (part maker's document) | Hiwonder's code |
| align_mode | /aurora/aurora | true | does not apply | peripherals/launch/include/aurora930_launch.py, argument align_mode | If true, color, depth and infrared pictures are brought into line with each other. (part maker's document) | Hiwonder's code |
| laser_power | /aurora/aurora | 1.0 | does not apply | peripherals/launch/include/aurora930_launch.py, argument laser_power | Sets the camera for its surroundings: 1 automatic, 2 indoor, 3 outdoor. (part maker's document) | Hiwonder's code |
| minimum_filter_depth_value | /aurora/aurora | 150 | mm (part maker's document) | peripherals/launch/include/aurora930_launch.py, argument minimum_filter_depth_value | Depth values below this one are left out. (part maker's document) | Hiwonder's code |
| maximum_filter_depth_value | /aurora/aurora | 4000 | mm (part maker's document) | peripherals/launch/include/aurora930_launch.py, argument maximum_filter_depth_value | Depth values above this one are left out. (part maker's document) | Hiwonder's code |
| resolution_mode_index | /aurora/aurora | 2 | does not apply | peripherals/launch/include/aurora930_launch.py, argument resolution_mode_index | Which of the camera's three picture sizes is used: 0 is 320x200, 1 is 480x300 and 2 is 640x400. (measured) | Hiwonder's code |
| log_dir | /aurora/aurora | /tmp/ | does not apply | peripherals/launch/include/aurora930_launch.py, argument log_dir | The folder in which the driver writes its own log and that of the camera's library, deptrum-stream.log. It must end with a slash. (part maker's document) | Hiwonder's code |
| stream_sdk_log_enable | /aurora/aurora | true | does not apply | peripherals/launch/include/aurora930_launch.py, argument stream_sdk_log_enable | Whether the camera's library writes its log file. (part maker's document) | Hiwonder's code |
| heart_enable | /aurora/aurora | false | does not apply | peripherals/launch/include/aurora930_launch.py, argument heart_enable | Whether driver and camera exchange a regular sign of life. If it fails, the driver only writes a warning to its log. (part maker's document) | Hiwonder's code |
| update_file_path | /aurora/aurora | '' | does not apply | peripherals/launch/include/aurora930_launch.py, argument update_file_path | Leave it empty. With the path of a file, the driver writes this file into the camera as firmware when it starts, and then ends. (part maker's document) | Hiwonder's code |
| depth_frequency_fusion_threshold | /aurora/aurora | 300.0 | does not apply | the maker's launch file does not set it | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | measured |
| device_numbers | /aurora/aurora | 1 | does not apply | the maker's launch file does not set it | How many cameras are opened by programs that wait for each other; with 1 the program does not wait. (part maker's document) | measured |
| enable_imu | /aurora/aurora | true | does not apply | the maker's launch file does not set it | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | measured |
| ext_rgb_mode | /aurora/aurora | 0 | does not apply | the maker's launch file does not set it | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | measured |
| filter_type | /aurora/aurora | 1 | does not apply | the maker's launch file does not set it | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | measured |
| flag_enable | /aurora/aurora | true | does not apply | the maker's launch file does not set it | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | measured |
| heart_timeout_times | /aurora/aurora | 8 | does not apply | the maker's launch file does not set it | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | measured |
| ir_frequency_fusion_threshold | /aurora/aurora | 16 | does not apply | the maker's launch file does not set it | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | measured |
| mtof_crop_down | /aurora/aurora | 80 | does not apply | the maker's launch file does not set it | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | measured |
| mtof_crop_up | /aurora/aurora | 50 | does not apply | the maker's launch file does not set it | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | measured |
| mtof_filter_level | /aurora/aurora | 1 | does not apply | the maker's launch file does not set it | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | measured |
| outlier_point_removal_flag | /aurora/aurora | false | does not apply | the maker's launch file does not set it | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | measured |
| ratio_scatter_filter_threshold | /aurora/aurora | 0.03999999910593033 | does not apply | the maker's launch file does not set it | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | measured |
| serial_number | /aurora/aurora | '' | does not apply | the maker's launch file does not set it | Chooses the camera by its serial number. Empty: the first camera that can be opened is used. (part maker's document) | measured |
| shuffle_enable | /aurora/aurora | false | does not apply | the maker's launch file does not set it | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | measured |
| slam_mode | /aurora/aurora | 0 | does not apply | the maker's launch file does not set it | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | measured |
| stof_filter_level | /aurora/aurora | 1 | does not apply | the maker's launch file does not set it | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | measured |
| stof_minimum_range | /aurora/aurora | 10 | does not apply | the maker's launch file does not set it | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | measured |
| undistortion_enable | /aurora/aurora | false | does not apply | the maker's launch file does not set it | None with this camera: the driver reads the value and never uses it; it is meant for other cameras of the same maker. (part maker's document) | measured |

- **frame_id:** The end of this node's name is random and is new after every start; ask for the node by the frame it publishes.
- **rotation.x:** The launch file gives the turn as yaw -1.57, pitch 0 and roll -1.57 rad. That is a little less than a quarter turn, so the four parts are not exactly 0.5.
- **ir_enable:** Another source says: the maker's public code (aurora930.launch.py) sets it to true; the launch file on the examined robot sets false
- **rgb_fps:** Another source says: The driver's document says that this sets the rate of the color pictures, up to that of ir_fps; in the driver's code the lines that would do so are switched off.
- **exposure_enable:** On the examined robot this is true, so the exposure is fixed at 1.0 ms whatever the light.
- **minimum_filter_depth_value:** With the values of the maker's launch file, distances from 0.15 m to 4 m are kept. The driver's document says that camera firmware 1.7.3 does not follow values from 150 to 300; the examined camera has 2.0.8.
- **enable_imu:** The camera gives no motion data on this robot although the value reads true.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>19 stated figures: range, accuracy, field of view, light, supply, temperature</summary>

Rows that end in "by Hiwonder" are the maker's own statements; the others are the manufacturer's.

<!-- BEGIN GENERATED table file=data/hardware/sensor-specifications.yaml columns=quantity,minimum,typical,maximum,unit,known_by where=page:hardware/depth-camera.md,kind:specified -->
| Quantity | Minimum | Typical or stated | Maximum | Unit | Known by |
|---|---|---|---|---|---|
| Working distance | 150 | does not apply | 3000 | mm | part maker's document |
| Working distance, by Hiwonder | 300 | does not apply | 3000 | mm | Hiwonder's document |
| Accuracy of a distance | does not apply | 8 | does not apply | mm | part maker's document |
| Precision of a distance | does not apply | 3 at 0.5 m, 7 at 1 m | does not apply | mm | part maker's document |
| Baseline (spacing used to work out distances) | does not apply | 40 | does not apply | mm | part maker's document |
| Picture size, all three kinds | does not apply | 640 x 400 | does not apply | pixels | part maker's document |
| Picture size, all three kinds, by Hiwonder | does not apply | 640 x 400 or 320 x 240 | does not apply | pixels | Hiwonder's document |
| Pictures per second, all three kinds | does not apply | 12 | does not apply | Hz | part maker's document |
| Pictures per second, all three kinds, by Hiwonder | 5 | does not apply | 15 | Hz | Hiwonder's document |
| Pictures per second that can be set | does not apply | 5, 10, 12 or 15 | does not apply | Hz | part maker's document |
| Field of view, all three kinds | does not apply | 70 across, 48 up and down, each +-3 | does not apply | degrees | part maker's document |
| Field of view, all three kinds, by Hiwonder | does not apply | 71 across, 46 up and down | does not apply | degrees | Hiwonder's document |
| Ambient light | 3 | does not apply | 80000 | lx | part maker's document |
| Ambient light, by Hiwonder's robot manual | 3 | does not apply | 6000 | lx | Hiwonder's document |
| Supply voltage | 4.5 | 5 | 5.5 | V | part maker's document |
| Average power | does not apply | does not apply | 1.6 | W | part maker's document |
| Operating temperature | -10 | does not apply | 55 | degrees Celsius | part maker's document |
| Operating humidity, by Hiwonder | 0 | does not apply | 95 | percent | Hiwonder's document |
| Laser safety class | does not apply | Class 1 | does not apply | does not apply | part maker's document |

- **Accuracy of a distance:** Hiwonder states the same figures for accuracy, precision, lens spacing, supply, power, operating temperature and laser class.
- **Pictures per second that can be set:** The maker's launch file asks for 15. The measured rate is lower.
- **Field of view, all three kinds:** The drawing in section 4 of the same data sheet shows 74 across and 51 up and down for both lenses, which is what the examined camera's calibration gives.
- **Ambient light, by Hiwonder's robot manual:** Hiwonder's two other descriptions of the camera state 3 to 80000 lx, as the manufacturer does.
<!-- END GENERATED -->

</details>

<details>
<summary>Conditions of each stated figure, and where it is stated</summary>

The maker's name for the camera is Aurora930 Pro, the manufacturer's Aurora 930.

<!-- BEGIN GENERATED table file=data/hardware/sensor-specifications.yaml columns=quantity,part_model,conditions,evidence where=page:hardware/depth-camera.md,kind:specified notes=no -->
| Quantity | Model the figure is for | Conditions | Evidence |
|---|---|---|---|
| Working distance | Aurora 930 | does not apply | [deptrum-aurora-930-data-sheet](../overview/references.md#deptrum-aurora-930-data-sheet) section 3 |
| Working distance, by Hiwonder | Aurora930 Pro | does not apply | [maker-aurora-930-introduction](../overview/references.md#maker-aurora-930-introduction) section 1.3; [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.8.2.3, page 97 |
| Accuracy of a distance | Aurora 930 | at 1 m | [deptrum-aurora-930-data-sheet](../overview/references.md#deptrum-aurora-930-data-sheet) section 3 |
| Precision of a distance | Aurora 930 | does not apply | [deptrum-aurora-930-data-sheet](../overview/references.md#deptrum-aurora-930-data-sheet) section 3 |
| Baseline (spacing used to work out distances) | Aurora 930 | does not apply | [deptrum-aurora-930-data-sheet](../overview/references.md#deptrum-aurora-930-data-sheet) section 3 |
| Picture size, all three kinds | Aurora 930 | does not apply | [deptrum-aurora-930-data-sheet](../overview/references.md#deptrum-aurora-930-data-sheet) section 3 |
| Picture size, all three kinds, by Hiwonder | Aurora930 Pro | does not apply | [maker-aurora-930-introduction](../overview/references.md#maker-aurora-930-introduction) section 1.3; [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.8.2.3, page 98 |
| Pictures per second, all three kinds | Aurora 930 | 640 x 400 | [deptrum-aurora-930-data-sheet](../overview/references.md#deptrum-aurora-930-data-sheet) section 3 |
| Pictures per second, all three kinds, by Hiwonder | Aurora930 Pro | does not apply | [maker-aurora-930-introduction](../overview/references.md#maker-aurora-930-introduction) section 1.3; [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.8.2.3, page 98 |
| Pictures per second that can be set | Aurora 930 | Set for the infrared picture; the color picture follows | [deptrum-aurora-900-sdk-guide](../overview/references.md#deptrum-aurora-900-sdk-guide) section 5.2.12 |
| Field of view, all three kinds | Aurora 930 | does not apply | [deptrum-aurora-930-data-sheet](../overview/references.md#deptrum-aurora-930-data-sheet) section 3; [deptrum-aurora-930-data-sheet](../overview/references.md#deptrum-aurora-930-data-sheet) section 4 |
| Field of view, all three kinds, by Hiwonder | Aurora930 Pro | does not apply | [maker-aurora-930-introduction](../overview/references.md#maker-aurora-930-introduction) section 1.3; [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.8.2.3, page 98 |
| Ambient light | Aurora 930 | does not apply | [deptrum-aurora-930-data-sheet](../overview/references.md#deptrum-aurora-930-data-sheet) section 3 |
| Ambient light, by Hiwonder's robot manual | Aurora930 Pro | does not apply | [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.8.2.3, page 97; [maker-depth-camera-introduction](../overview/references.md#maker-depth-camera-introduction) page 3; [maker-aurora-930-introduction](../overview/references.md#maker-aurora-930-introduction) section 1.3 |
| Supply voltage | Aurora 930 | from a supply that can give 1.5 A | [deptrum-aurora-930-data-sheet](../overview/references.md#deptrum-aurora-930-data-sheet) section 3 |
| Average power | Aurora 930 | does not apply | [deptrum-aurora-930-data-sheet](../overview/references.md#deptrum-aurora-930-data-sheet) section 3 |
| Operating temperature | Aurora 930 | does not apply | [deptrum-aurora-930-data-sheet](../overview/references.md#deptrum-aurora-930-data-sheet) section 3 |
| Operating humidity, by Hiwonder | Aurora930 Pro | without condensation | [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.8.2.3, page 97 |
| Laser safety class | Aurora 930 | does not apply | [deptrum-aurora-930-data-sheet](../overview/references.md#deptrum-aurora-930-data-sheet) section 3 |
<!-- END GENERATED -->

</details>

<details>
<summary>What each figure measured on the examined robot rests on</summary>

Look here if one of the figures under "What it can see" does not fit your robot. "Pending" marks a reading that is not published in this repository yet.

<!-- BEGIN GENERATED table file=data/hardware/sensor-specifications.yaml columns=quantity,evidence where=page:hardware/depth-camera.md,kind:measured notes=no -->
| Quantity | Evidence |
|---|---|
| Picture sizes that the camera offers | pending: reading of 2026-12-28, camera-restarted.log, the list "device supported frame_mode" |
| Pictures per second | pending: reading of 2026-12-28, probe-pictures-2, time stamps of the pictures; pending: reading of 2026-12-28, recorded pictures of walks 2 and 3, their time stamps |
| Pictures per second through the camera's library, without the maker's programs | [evidence/2026-12-30-camera-rates/one-hour.txt](../evidence/2026-12-30-camera-rates/one-hour.txt); [evidence/2026-12-30-camera-rates/undisturbed.txt](../evidence/2026-12-30-camera-rates/undisturbed.txt); [evidence/2026-12-30-camera-rates/four-busy-programs-first.txt](../evidence/2026-12-30-camera-rates/four-busy-programs-first.txt); [evidence/2026-12-30-camera-rates/four-busy-programs-second.txt](../evidence/2026-12-30-camera-rates/four-busy-programs-second.txt) |
| Processor time of the maker's camera driver | [evidence/2026-12-29-camera-driver-load/processes.txt](../evidence/2026-12-29-camera-driver-load/processes.txt); [evidence/2026-12-29-camera-public-library/640x400.txt](../evidence/2026-12-29-camera-public-library/640x400.txt); [evidence/2026-12-29-camera-public-library/320x200.txt](../evidence/2026-12-29-camera-public-library/320x200.txt) |
| Field of view of the color picture | [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topic /depth_cam/rgb/camera_info |
| Field of view of the depth picture | [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topic /depth_cam/depth/camera_info |
| Distance between the infrared and the color lens | pending: reading of 2026-12-28, camera-restarted.log, "Ir to Rgb Extrinsic"; [deptrum-aurora-930-ros2-driver-source](../overview/references.md#deptrum-aurora-930-ros2-driver-source) src/camera_parameters.cc function PublishDepthToRgbTf |
| Pixels without a distance | [evidence/2026-12-28-camera-pictures/summary.csv](../evidence/2026-12-28-camera-pictures/summary.csv) |
| Pixels without a distance in a still view with near walls and floor | [evidence/2026-12-29-camera-public-library/pixels-without-a-distance.csv](../evidence/2026-12-29-camera-public-library/pixels-without-a-distance.csv); [evidence/2026-12-30-camera-library/still-view.txt](../evidence/2026-12-30-camera-library/still-view.txt) |
| Shift of the picture from one to the next while walking, upper arm up | [evidence/2026-12-28-walking-body-and-camera/picture-shift.csv](../evidence/2026-12-28-walking-body-and-camera/picture-shift.csv) |
| Shift of the picture from one to the next while walking, upper arm low | [evidence/2026-12-28-walking-body-and-camera/picture-shift.csv](../evidence/2026-12-28-walking-body-and-camera/picture-shift.csv) |
| Smallest and largest distance given | [evidence/2026-12-28-camera-pictures/summary.csv](../evidence/2026-12-28-camera-pictures/summary.csv); [deptrum-aurora-900-sdk-guide](../overview/references.md#deptrum-aurora-900-sdk-guide) section 4.3 |
| Places with a distance, by how far away the lidar saw something | [evidence/2026-12-28-camera-pictures/share-by-lidar-distance.csv](../evidence/2026-12-28-camera-pictures/share-by-lidar-distance.csv) |
| Floor pixels without a distance | [evidence/2026-12-28-camera-pictures/floor.csv](../evidence/2026-12-28-camera-pictures/floor.csv) |
| Distance by the camera minus distance by the lidar, straight ahead | [evidence/2026-12-28-camera-pictures/difference-from-lidar.csv](../evidence/2026-12-28-camera-pictures/difference-from-lidar.csv) |
| Spread of a distance from picture to picture | [evidence/2026-12-28-camera-pictures/spread-while-standing.csv](../evidence/2026-12-28-camera-pictures/spread-while-standing.csv) |
| Strip without distances beside a nearer thing | [evidence/2026-12-28-camera-pictures/strip-at-outlines.csv](../evidence/2026-12-28-camera-pictures/strip-at-outlines.csv) |
| Shift between the edges of the color picture and the outlines of the depth picture | [evidence/2026-12-28-camera-pictures/color-against-depth.csv](../evidence/2026-12-28-camera-pictures/color-against-depth.csv); [evidence/2026-12-28-camera-pictures/strip-at-outlines.csv](../evidence/2026-12-28-camera-pictures/strip-at-outlines.csv) |
<!-- END GENERATED -->

</details>

<details>
<summary>Place of the camera on the arm, in the robot model and measured</summary>

The position is given from the origin of `link4`.

<!-- BEGIN GENERATED table file=data/hardware/sensors.yaml columns=name,location,frame,parent_frame,position_mm,rotation_deg,position_measured_mm where=page:hardware/depth-camera.md notes=no -->
| Sensor | Location | Frame | Parent frame | Position x, y, z (mm) | Rotation roll, pitch, yaw (degrees) | Position measured x, y, z (mm) |
|---|---|---|---|---|---|---|
| Depth camera | On the arm, on the link that joint 4 moves (link4), so it moves with the arm. (Hiwonder's code) | depth_cam_link (Hiwonder's code) | link4 (Hiwonder's code) | -41.7, 0, 59.3 (Hiwonder's code) | 0, -90, 0 (Hiwonder's code) | unknown (measure it during the teardown) |
<!-- END GENERATED -->

</details>

<details>
<summary>The lens calibration as a setting: where it is stored and what applies it</summary>

The first table says what the calibration holds, the second where it is kept and which program hands it on.

<!-- BEGIN GENERATED table file=data/hardware/sensor-settings.yaml columns=setting,value,effect,known_by where=page:hardware/depth-camera.md -->
| Setting | Value as shipped | Effect | Known by |
|---|---|---|---|
| Lens calibration of the color and the infrared camera | Focal length, center and distortion of each of the two lenses, and the shift between them | Describes each lens, so that a pixel can be turned into a direction. The pictures themselves are not corrected; the driver's parameter undistortion_enable is read only for another camera model. | measured |

- **Lens calibration of the color and the infrared camera:** The calibration on the depth topic is that of the infrared lens and does not fit the depth picture as shipped, which is lined up with the color picture; use the color lens's for both. Take the values from the topics of your own robot. Rounded values of the examined camera, distortion and shift included, are on rebuild/camera-calibrations.md.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/sensor-settings.yaml columns=setting,kind,set_in,applied_by,one_unit_only where=page:hardware/depth-camera.md notes=no -->
| Setting | Kind | Set in | Applied by | For one unit only |
|---|---|---|---|---|
| Lens calibration of the color and the infrared camera | inside-sensor (inferred) | the camera itself (inferred) | published by the camera driver on `/depth_cam/rgb/camera_info` and `/depth_cam/depth/camera_info` | yes |
<!-- END GENERATED -->

</details>

<details>
<summary>The camera on USB, its cable, its socket and the voltages of the pins</summary>

The four tables follow the cable from the computer to the camera: the address on USB, the two ends of the cable, the camera's socket, and its pins.

<!-- BEGIN GENERATED table file=data/hardware/bus-devices.yaml columns=device,bus,address,port_path,driver,how_to_check,known_by where=page:hardware/depth-camera.md -->
| Device | Bus | Address | USB port | Driver | How to check | Known by |
|---|---|---|---|---|---|---|
| Depth camera Aurora 930 | computer USB 2.0 bus | 3251:1930 | 1-2.1 | the camera node of the maker's workspace, through usbfs; the kernel has no driver for it | `lsusb -d 3251:1930` | measured |

- **Depth camera Aurora 930:** It is not a standard USB camera: the computer has no `/dev/video` device, and the robot reads it through the manufacturer's driver.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/connections.yaml columns=cable,from_board,from_connector,to_connector,known_by where=covers:cable,to_board:depth-camera notes=no -->
| Cable | From | Connector | Connector there | Known by |
|---|---|---|---|---|
| depth camera cable | computer-carrier | USB socket, upper left | USB socket of the camera | Hiwonder's document |
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/connectors.yaml columns=designator,purpose,family,pitch_mm,pin_count,pin_1_mark,known_by where=board:depth-camera -->
| Designator | Purpose | Family | Pitch (mm) | Pins | Where pin 1 is | Known by |
|---|---|---|---|---|---|---|
| USB socket of the camera | Supply and USB 2.0 data of the camera. | unknown (photograph it during the teardown) | 1.25 (inferred) | 6 | Seen from the front of the camera with the socket on the lower edge, pin 1 is at the left end of the socket. | part maker's document |

- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/pins.yaml columns=connector,pin,signal,direction,voltage_mv,max_voltage_mv,known_by where=board:depth-camera -->
| Connector | Pin | Signal | Direction | Voltage (mV) | Highest allowed (mV) | Known by |
|---|---|---|---|---|---|---|
| depth-camera-connector | 1 | VBUS, supply | power-in | 5000 | 5500 | part maker's document |
| depth-camera-connector | 2 | VBUS, supply | power-in | 5000 | 5500 | part maker's document |
| depth-camera-connector | 3 | USB D+ | both | not recorded | not recorded | part maker's document |
| depth-camera-connector | 4 | USB D- | both | not recorded | not recorded | part maker's document |
| depth-camera-connector | 5 | ground | ground | not recorded | not recorded | part maker's document |
| depth-camera-connector | 6 | ground | ground | not recorded | not recorded | part maker's document |

- **depth-camera-connector:** The camera takes 5 V plus or minus 10 percent and asks for a supply that can give 1.5 A.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>What the camera measures, its firmware, and the documents about it and its driver</summary>

The label of the camera has not been read, and no photographs are published yet.

<!-- BEGIN GENERATED table file=data/hardware/sensors.yaml columns=name,measures,fitted,origin,known_by where=page:hardware/depth-camera.md -->
| Sensor | Measures | On the examined robot | Origin | Known by |
|---|---|---|---|---|
| Depth camera | Color, infrared light, and distance for each point of the picture. An infrared camera sees a pattern of dots that the camera projects, and the camera works out the distances itself. | fitted | off the shelf | measured |

- **Depth camera:** On 2026-12-28 the camera gave its name as Aurora 930 and its firmware version as 2.0.8. The pictures name two other frames, depth_camera_link for distance and points and rgb_camera_link for color. The maker's launch file puts both at the same point as depth_cam_link and turns them so that z points along the view, x to the right and y down. The camera driver also publishes the place of rgb_camera_link, about 10 mm from depth_camera_link, from the calibration of the camera. So this frame is published twice with different places; a program that asked on 2026-12-29 got no distance between the two.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,references,origin,known_by where=page:hardware/depth-camera.md notes=no -->
| Name | Documents | Origin | Known by |
|---|---|---|---|
| Depth camera | [Aurora 930 specification](https://www.deptrum.com/uploads/website/2026/10/d5ca0db15257d5bbcfced93d8b3a7d96.pdf) ([entry](../overview/references.md#deptrum-aurora-930-data-sheet)); [Hiwonder's page on the depth camera](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/1.Introduction_to_Depth_Camera.html) ([entry](../overview/references.md#maker-aurora-930-introduction)); [Hiwonder's depth camera introduction](https://drive.google.com/drive/folders/1bd7zg2JFq-uzFDHSLXaKPBB5euOoWMF-#1%20Introduction%20to%20Deptrum%20Depth%20Camera.pdf) ([entry](../overview/references.md#maker-depth-camera-introduction)); [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([entry](../overview/references.md#deptrum-aurora-930-ros2-driver-source)); [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([entry](../overview/references.md#deptrum-aurora-900-sdk-guide)) | off the shelf | measured |
| Depth camera driver | [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([entry](../overview/references.md#deptrum-aurora-930-ros2-driver-source)); [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([entry](../overview/references.md#deptrum-aurora-900-sdk-guide)); [Community copy of the camera driver](https://github.com/SaiOogcn/dev_ws_DanZhao) ([entry](../overview/references.md#saioogcn-aurora-930-driver-copy)) | off the shelf | measured |
<!-- END GENERATED -->

</details>

**Next:** [sensor interfaces](../api/sensor-interfaces.md#depth-camera), to read the pictures from your own program; [IMU](imu.md), the sensor that feels how the body moves; or [lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md), to fit, wire and
start a camera yourself.

## Open questions

You can use the camera without these answers. What is missing matters if you want to trust its distances to the millimeter: neither its true place on the arm nor its accuracy has been measured.

<details>
<summary>Values that are not known yet</summary>

<!-- BEGIN GENERATED unknowns files=data/components.yaml,data/hardware/sensors.yaml,data/hardware/sensor-streams.yaml,data/hardware/sensor-specifications.yaml,data/hardware/sensor-settings.yaml where=page:hardware/depth-camera.md -->
**Measure it during the teardown** (1)

- `data/hardware/sensors.yaml` depth-camera, position measured mm

**Read it from the robot while it is switched on** (2)

- `data/hardware/sensor-streams.yaml` camera-points, range
- `data/hardware/sensor-streams.yaml` camera-points, rate hz: the data sheet of the camera gives no rate for the points, and their time stamps have not been evaluated
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **Connector and cable:** photograph the bracket that holds the camera and compare it with the drawing on the rebuild page.
- TODO(teardown-photo): **At a glance:** copy the text of the label, without the serial number: maker, model, revision and light safety class.
- TODO(teardown-photo): **At a glance:** the camera from the front, the back and the sides, with its label and its socket legible.
- TODO(teardown-photo): **At a glance:** the front, annotated: which opening is the color camera, the infrared camera and any light source.
- TODO(teardown-photo): **Mounting and axes:** the camera installed on the arm.
- TODO(teardown-measure): **Mounting and axes:** measure the position of the color lens on that link.
- TODO(robot-on): **Mounting and axes:** check the direction of view and which way is up in the picture for each stance the maker's programs use.
- TODO(teardown-measure): **Connector and cable:** measure the slack of the cable left when the arm is moved by hand to its furthest positions.
- TODO(saved-files): **Connector and cable:** enter the port of the [computer](computer.md) it is on and the USB speed at which it runs in `data/hardware/buses.yaml`.
- TODO(robot-on): **Connector and cable:** measure the current the camera draws, idle and with each picture stream on.
- TODO(robot-on): **Picture streams:** measure the time between a color picture and the depth picture that belongs to it.
- TODO(robot-on): **Lens calibration:** check the calibration with a printed pattern of known size.
- TODO(robot-on): **What it can see:** measure the field of view of each stream with an object of known size at a known distance.
- TODO(robot-on): **What it can see:** measure the accuracy of depth at several distances against a tape measure. So far it was compared only with the lidar.
- TODO(robot-on): **What it can see:** measure the shortest and longest distance at which depth is given, on light, dark and shiny surfaces.
- TODO(robot-on): **What it can see:** measure the delay from an event to the picture that shows it.
- TODO(robot-on): **What it can see:** measure how the [94 percent](../software/operations.md#what-the-programs-use-of-the-computer) of a processor core that the driver uses with the streams as shipped divide among the streams: switch one off at a time.
- TODO(robot-on): **At a glance:** describe any light on the camera and what it means, and when any infrared light source is on.
- TODO(robot-on): **What it can see:** put single surfaces at a known distance, in and out of the sun: glass, dark wood, glossy tiles. The recordings show that such places can be empty, not how often.
- TODO(robot-on): **Settings:** switch on the infrared picture with `exposure_enable` false, and note how bright it is, whether it shows dots, and whether more or fewer pixels have a distance.
- TODO(robot-on): **Known limits:** find out why the camera drops off USB: look at both plugs, then move the cable, the plugs and the arm one at a time while the kernel's messages run.
- TODO(ask-maker): ask whether the model that the product page names differs from the model name that the camera reports.
- TODO(not-findable): name the chips inside the sealed housing; opening it would likely spoil the camera.
- TODO(robot-on): **Picture streams:** hold an object with sharp edges in front of the camera and compare a color picture with the depth picture that belongs to it. This checks the 1 to 4 pixels found in ordinary scenes.
- TODO(robot-on): **Frames of the camera:** start `ros2 run tf2_ros tf2_echo depth_camera_link rgb_camera_link` several times with the camera running, before and after the camera program, and note whether it shows about 10 mm or 0.
- TODO(robot-on): **What it can see:** stop all programs but the camera's driver and count the pictures. The camera reaches 14.7 a second without the maker's programs, so this shows whether the driver or the other programs hold it back.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>14 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/peripherals/launch/include/aurora930.launch.py static_transform_publisher
  - src/simulations/rospider_description/urdf/depth_camera.urdf.xacro
  - src/simulations/rospider_description/urdf/depth_camera.urdf.xacro joints camera_connect_joint and depth_cam_joint
  - src/simulations/rospider_description/meshes/arm/depth_cam_link.STL
- [Hiwonder's manual](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/) ([details](../overview/references.md#maker-manual)): section 1.8.2.3
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - section 1.8.2.3, page 97
  - section 1.8.2.3, page 98
  - section 1.2.1.2
- [Hiwonder's depth camera introduction](https://drive.google.com/drive/folders/1bd7zg2JFq-uzFDHSLXaKPBB5euOoWMF-#1%20Introduction%20to%20Deptrum%20Depth%20Camera.pdf) ([details](../overview/references.md#maker-depth-camera-introduction)): page 3
- [Hiwonder's page on the depth camera](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/1.Introduction_to_Depth_Camera.html) ([details](../overview/references.md#maker-aurora-930-introduction)): section 1.3
- [Hiwonder's guide to the camera driver](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/2.Configuration_and_Usage_in_ROS.html) ([details](../overview/references.md#maker-aurora-930-ros-guide))
- [Aurora 930 specification](https://www.deptrum.com/uploads/website/2026/10/d5ca0db15257d5bbcfced93d8b3a7d96.pdf) ([details](../overview/references.md#deptrum-aurora-930-data-sheet))

  <details>
  <summary>6 places cited</summary>

  - section 4
  - section 3
  - sections 3 and 5
  - section 5.1
  - page 4
  - section 5

  </details>

- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-ros2-driver-source))

  <details>
  <summary>17 places cited</summary>

  - src/aurora900_ros2_device.cc, function SetDeviceParams
  - src/ros2_device.cc function depth_frame_publish
  - src/ros2_device.cc function PointCloudFrameToColorRos
  - src/camera_parameters.cc function PublishDepthToRgbTf
  - src/ros2_device.cc function FramePublisherThread
  - file src/aurora900_ros2_device.cc, constructor of Aurora900RosDevice
  - file src/ros2_device.cc, function FramePublisherThread
  - file src/aurora900_ros2_device.cc, function Start
  - file src/ros2_node.cc, function main
  - file src/camera_parameters.cc, function Initialize
  - file src/aurora900_ros2_device.cc, function InitDevice
  - file docs/usage_aurora930.md
  - file src/ros2_device.cc, constructor of RosDevice
  - file src/aurora900_ros2_device.cc
  - file src/aurora900_ros2_device.cc, function SetDeviceParams
  - src/camera_parameters.cc
  - src/stellar400_ros2_device.cc SetUndistortion

  </details>

- [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([details](../overview/references.md#deptrum-aurora-900-sdk-guide))

  <details>
  <summary>11 places cited</summary>

  - section 4.3
  - section 5.2.12
  - section 5.2.33
  - section 5.2.35
  - section 5.2.20
  - section 5.2.39
  - section 5.2.19
  - section 5.2.37
  - section 5.2.38
  - page 35
  - section 5.2.46

  </details>

- [Fast DDS shared memory](https://fast-dds.docs.eprosima.com/en/v2.6.8/fastdds/transport/shared_memory/shared_memory.html) ([details](../overview/references.md#eprosima-fast-dds-shared-memory-documentation)): section "Shared Memory Transport", default of segment_size
- [rmw_fastrtps](https://github.com/ros2/rmw_fastrtps/tree/humble) ([details](../overview/references.md#ros2-rmw-fastrtps-source)): section "Change publication mode"
- [tf2](https://github.com/ros2/geometry2/tree/0.25.6) ([details](../overview/references.md#ros2-geometry2-source))
  - tf2/src/static_cache.cpp, insertData
  - file tf2_ros/src/static_transform_broadcaster_node.cpp at tag 0.25.6
- [Student project: measurements](https://github.com/rospider/rospider-2nd/blob/main/docs/experiments/2026-11-17-robot-readonly-measurement.md) ([details](../overview/references.md#rospider-2nd-robot-measurements)): section 13
- [Community copy of the camera driver](https://github.com/SaiOogcn/dev_ws_DanZhao) ([details](../overview/references.md#saioogcn-aurora-930-driver-copy))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
