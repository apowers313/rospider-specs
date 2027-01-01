<!--
title: "Frame: arm and gripper parts"
description: "Drawings and hole lists of every sheet part of the arm and the gripper -- shoulder, arm boxes, forks, wrist, gripper plate, gear links and jaws, with gear data, pivot places and how the gripper moves."
part: rebuild
status: draft
order: 9
group: Hardware
-->
# Frame: arm and gripper parts

The arm carries the gripper and the depth camera of the robot. It is a chain of sheet boxes and forks, and each piece holds the servo that moves the next one. The chain stands on the turntable of the body, bends at three level axes and ends in a wrist that turns
the gripper. You make these parts from sheet and plate; you buy the servos and their horns, the discs on the servo shafts. The inside widths of the forks matter most, because each fork must fit closely over the two horns of its servo. So measure your servos before you bend.

The shapes come from the maker's robot model, in which every part is a body of its own. No part of a real arm was measured, and nobody has built one from these drawings. Outline, holes and places are therefore described in full, while materials, threads and pins are not known.

Read first: [how to read the drawings](frame-and-legs.md#read-the-drawings).

The drawing shows all parts in their places. The arm points straight up and the jaws are 36 mm apart, because in the model every servo stands at count 500, the middle of its range. Follow the chain from the turntable upward: box, fork, box, fork.

![The parts of arm and gripper in their places, seen from behind and from the right of the robot](../images/frame-arm-parts/arm-parts-in-place.svg)

## How the arm holds together

Follow the weight of an object from the jaws back to the body. Two jaws, the finger tips, hold it, and each is pushed over the end of a pair of finger plates. A gear link and a parallel link carry each pair of plates, and all four links turn on the gripper plate. A small angle,
the wrist bracket, screws the gripper plate to the horn of servo 23.

From here on the weight passes through servos. The housing of servo 23 hangs under the top of the wrist yoke. A yoke is a fork with two arms, and this one grips the two horns of servo 22. That servo sits in the second arm box, which stands on the upper arm yoke, and this yoke grips servo 21 in the first arm box.
The lower arm yoke grips servo 20 in the same way. The shoulder foot and the shoulder sleeve hold servo 20 on the upper turntable disc, and the [turntable bearing](frame-body-parts.md#turntable) passes the load to the body.

The motion of the jaws takes a shorter way. Servo 24, behind the gripper plate, turns the left gear link, and gear teeth pass the turn to the right one.

This has three consequences:

- **The yokes need no bearings.** The two shafts of each servo carry the next part, so a yoke that is too narrow or too wide does not fit its horns.
- **The holes around the horns set the zero of each joint.** Their pattern lies in line with the servo's housing at count 500.
- **The camera does not turn with the gripper,** because its bracket sits on the wrist yoke, before the shaft of servo 23.

How this is known: worked out with a program from the shapes in the maker's robot model ([Hiwonder's code](../overview/references.md#maker-code), folder
`src/simulations/rospider_description/meshes`, files `arm/link1.STL to link4.STL, gripper_link.STL, camera_connect_link.STL and gripper/*.STL`). Not measured on a robot. Which servo model sits where is inferred from the same shapes; [servos](../hardware/servos.md) has the full list.

## What you need

Arm and gripper take 17 kinds of parts, 26 pieces in all. You cut them from sheet of 1.0 and 1.5 mm and from plate of 2.0 and 3.0 mm; amounts, and what is known of the alloy, are under [what you need for the frame](frame-and-legs.md#what-you-need). You also need five servos with their horns: one HX-35H, number 20,
and four of the smaller HX-12H, numbers 21 to 24. The screws of each joint are listed under [what is screwed to what](frame-and-legs.md#what-is-screwed-to-what).

The sheet parts of arm and gripper weigh about 140 g together if they are of aluminum. The maker names no material for them; in its pictures the arm looks like the body, while links and jaws of the gripper are black.

### The parts of the arm

These parts reach from the turntable to the wrist and stand in the order in which you meet them from below. They are 1.0 or 1.5 mm thick, the camera bracket and the upper disc 2.0 mm. Two parts are made more than once: the box twice, its cover four times.
Sizes are given along x (forward), y (to the left) and z (along the arm), except for the camera bracket, whose first size runs across the arm. You may ignore the note on the turned wrist yoke while you cut and bend; it matters only when you place the part in the robot model.

<!-- BEGIN GENERATED table file=data/hardware/frame-parts.yaml columns=part,quantity,thickness_mm,size_mm,mass_as_aluminum_g,use where=group:arm -->
| Part | How many | Thickness (mm) | Size (mm) | Mass if of aluminum (g) | What it does |
|---|---|---|---|---|---|
| Upper turntable disc | 1 | 2 | 48.0 x 48.0 x 2.0 | 8.8 | holds the inner ring of the bearing from above; the arm is screwed to it |
| Shoulder foot | 1 | 1.5 | 46.0 x 46.0 x 11.4 | 5.1 | holds servo 20 upright on the disc |
| Shoulder sleeve | 1 | 1 | 29.5 x 34.0 x 30.7 | 7.2 | wraps servo 20 |
| Lower arm yoke, 43 mm wide | 1 | 1.5 | 27.9 x 43.0 x 29.6 | 8.4 | sits on the horns of servo 20 and carries the first arm box |
| Arm box | 2 | 1.5 | 27.9 x 26.7 x 64.9 | 12.3 | holds servo 21, the second one servo 22 |
| Arm box cover | 4 | 1 | 9.0 x 23.7 x 61.0 | 4.5 | closes the open side of an arm box |
| Upper arm yoke, 41 mm wide | 1 | 1.5 | 27.9 x 41.0 x 29.6 | 8.1 | sits on the horns of servo 21 and carries the second arm box |
| Wrist yoke | 1 | 1.5 | 48.0 x 41.0 x 51.0 | 14.9 | sits on the horns of servo 22 and holds servo 23; carries the camera bracket |
| Camera bracket | 1 | 2 | 55.5 x 33.8 x 2.0 | 5.9 | joins the camera to the wrist yoke; how to make it is on rebuild/lidar-and-camera-integration.md |

- **Wrist yoke:** The model draws this part turned by 0.0144 rad (0.83 degrees) about y in its frame. The drawing and the list of holes are turned back by that, so that its faces lie along the axes. A point x, z of the drawing lies at x - 0.0144 z, z + 0.0144 x in the frame.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

### The parts of the gripper

These parts follow on the horn of servo 23. The links and finger plates that move are cut from plate of 3.0 mm, the fixed ones from 1.5 or 2.0 mm. The finger tip is the one part that is not cut from sheet; its shape is described [in numbers](#finger-tip).

<!-- BEGIN GENERATED table file=data/hardware/frame-parts.yaml columns=part,quantity,thickness_mm,size_mm,mass_as_aluminum_g,use where=group:gripper -->
| Part | How many | Thickness (mm) | Size (mm) | Mass if of aluminum (g) | What it does |
|---|---|---|---|---|---|
| Wrist bracket | 1 | 2 | 14.2 x 19.7 x 15.0 | 2.4 | joins the horn of servo 23 to the gripper plate |
| Gripper plate | 1 | 1.5 | 1.5 x 52.9 x 51.0 | 6.7 | carries all links of the gripper |
| Gripper servo bracket | 1 | 1.5 | 27.3 x 41.6 x 43.3 | 6.8 | holds servo 24 behind the gripper plate |
| Left gear link, driven by servo 24 | 1 | 3 | 3.0 x 28.0 x 50.3 | 5.6 | screwed to the horn of servo 24; its teeth drive the right one |
| Right gear link, driven by the left one | 1 | 3 | 3.0 x 27.8 x 50.5 | 6.0 | turns on a pin in the gripper plate |
| Parallel link | 2 | 3 | 3.0 x 7.2 x 37.0 | 1.1 | keeps the finger parallel |
| Finger plate | 4 | 3 | 3.0 x 17.0 x 40.1 | 2.5 | two for each finger, side by side |
| Finger tip | 2 | does not apply | 9.0 x 11.7 x 21.5 | does not apply | the jaw, drawn with teeth |

- **Wrist bracket, Gripper plate, Gripper servo bracket:** The model draws this part turned by 0.0144 rad (0.83 degrees) about y in its frame. The drawing and the list of holes are turned back by that, so that its faces lie along the axes. A point x, z of the drawing lies at x - 0.0144 z, z + 0.0144 x in the frame.
<!-- END GENERATED -->

How this is known: worked out from the shapes in the maker's robot model; the weights are the drawn volumes times the density of aluminum. Colors were looked at in the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) pages 10 and 36.

## How to use the hole lists

Each part below has a drawing of its flat faces and a list of the holes in them. Take the last row of the [wrist yoke](#wrist-yoke) as an example. Letter `I` on face 3 is a slot, 3.2 mm wide, and there are two. The line under the title of face 3 in the drawing says that x points right and y points up, so the middle of the first slot lies at x -18.97, y -7.68.
"Camera bracket" in the last column names the part whose holes lie on the same line.

- Two letters and two faces in one row mean that both faces have the same holes. "How many" then counts one face.
- "+/-" stands for two holes, one on each side of the axis.
- "Does not apply" in the last column marks an opening that takes no screw or pin.

For the yokes and the arm box, z = 0 is the shaft axis of the servo below, so the z of a hole tells how far it lies above that axis. The list does not say on which side of a drawn face the metal lies. Take that, and the size of the flat blank, from [faces, bends and flat blanks](frame-faces-and-blanks.md#faces-bends-and-blanks) before you cut.

## Shoulder

The chain begins at the shoulder, where servo 20 stands upright on the turntable. Its shaft lies across the robot, and its toothed side faces the robot's right. Three parts hold it: a disc, a foot and a sleeve.

### Upper turntable disc

This round disc, 48.0 mm in diameter, clamps the inner ring of the [turntable bearing](frame-body-parts.md#turntable) from above. A second disc does the same from below. Four screws at `B`, the ones at x = 17.73 and -17.73, go through both discs; the arm stands on the four holes `A`.

![Upper turntable disc: flat faces and cross-sections with lettered holes](../images/frame-and-legs/turntable-disc-upper.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:turntable-disc-upper notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | round, 3.0 | 4 | -18.53, 0; 0, +/-18.53; 18.53, 0 | shoulder foot |
| B | 1 | round, 3.2 | 8 | -17.73, +/-8.19; -4.95, +/-4.95; 4.95, +/-4.95; 17.73, +/-8.19 | shoulder foot |
| C | 1 | round, 2.3 | 4 | -7, 0; 0, +/-7; 7, 0 | shoulder foot |
| D | 1 | round, 9.0 | 1 | 0, 0 | does not apply |
<!-- END GENERATED -->

### Shoulder foot

The foot joins the arm to the disc. It is a cross with four round lobes, and the four black M3 x 6 screws that [fix the arm](frame-and-legs.md#what-is-screwed-to-what) go through its lobes `A` into the upper disc. Both parts have these holes drawn 3.0 mm wide, which lets an M3 screw neither pass freely nor hold. So drill the foot 3.2 mm and cut an M3 thread in the disc (a proposal). Four ears, bent up by 90 degrees (inside radius 0.75 mm), hold the lower end of servo 20.

![Shoulder foot: flat faces and cross-sections with lettered holes](../images/frame-and-legs/shoulder-foot.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:shoulder-foot notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | round, 3.0 | 4 | -18.53, 0; 0, +/-18.53; 18.53, 0 | upper turntable disc |
| B | 1 | round, 2.3 | 4 | -7, 0; 0, +/-7; 7, 0 | upper turntable disc |
| C | 1 | round, 3.2 | 4 | -4.95, +/-4.95; 4.95, +/-4.95 | upper turntable disc |
| D | 1 | round, 9.0 | 1 | 0, 0 | does not apply |
| E, G | 2, 4 | round, 2.3 | 1 | -10.28, 10.28 | HX-35H housing |
| F, H | 3, 5 | round, 2.3 | 1 | 10.28, 10.28 | HX-35H housing |
<!-- END GENERATED -->

### Shoulder sleeve

Where the foot holds the lower end of servo 20, the sleeve holds the upper pair of holes in its housing. It is a box without a lid, bent from 1.0 mm sheet (inside radius 0.75 mm), and wraps the servo on four sides. Its floor has a round opening of 22 mm. It stands 2.6 mm above the shoulder foot and touches only the servo.

![Shoulder sleeve: flat faces and cross-sections with lettered holes](../images/frame-and-legs/shoulder-sleeve.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:shoulder-sleeve notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A, B | 1, 2 | slot, 1.6 wide, 17.7 long, upright in the drawing | 1 | 0, 20.98 | does not apply |
| C | 3 | round, 22.1 | 1 | 0, 0 | does not apply |
| D, E | 4, 5 | round, 2.0 | 1 | 10.22, 34.73 | HX-35H housing |
| F, G | 6, 7 | round, 2.0 | 1 | -10.22, 34.73 | HX-35H housing |
<!-- END GENERATED -->

How this is known: worked out with a program from the shape `arm/link1.STL` in the maker's robot model; not measured on a robot. The four screws of the arm: [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) page 20.

## Upper arm and forearm

Above the shoulder come two limbs of the same build: a yoke on the horns of the servo below, and on it a box with the next servo. The first arm box carries servo 21, the second one servo 22. The boxes are the same part, but the yokes are not, because servo 20 is an HX-35H and servo 21 a narrower HX-12H.

### Lower arm yoke, 43 mm wide

This yoke is 40.0 mm wide inside, for the horns of servo 20. Those are the horns of the hip servos, which by the maker's servo model need [40.5 mm](frame-screws-and-fits.md#width-over-the-horns). If yours do, move only the left wall, face 3, outward by the difference: the toothed side and the box above then stay where they are. The shaft axis of the servo is at z = 0, and the box stands on the upper face of the yoke, 27.13 mm above the axis. The four slanted bends are 45 degrees, inside radius 0.75 mm. The half-round cut at the axis leaves room for the center screw of the horn.

![Lower arm yoke, 43 mm wide: flat faces and cross-sections with lettered holes](../images/frame-and-legs/elbow-yoke-43.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:elbow-yoke-43 notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | round, 2.2 | 4 | -7, -0.45; 0, -7.45; 0, 6.55; 7, -0.45 | arm box |
| B | 1 | round, 3.2 | 4 | -4.95, -5.4; -4.95, 4.5; 4.95, -5.4; 4.95, 4.5 | arm box |
| C | 1 | round, 9.0 | 1 | 0, -0.45 | does not apply |
| D, F | 2, 3 | round, 2.2 | 3 | -7, 0; 0, 7; 7, 0 | horn |
| E, G | 2, 3 | round, 3.2 | 2 | -4.95, 4.95; 4.95, 4.95 | does not apply |
<!-- END GENERATED -->

### Arm box

The box is the limb itself: it stands on a yoke and holds the next servo at its upper end. It is a strip bent four times by 90 degrees (inside radius 0.75 mm) into a closed frame. The two ends of the strip meet in the middle of the top, 1.3 mm apart. A half-round cut in each end forms a hole of 15.4 mm there.

Both large walls have a window that shows the servo, and four screws of 2 mm in each wall hold it. The bottom has the same hole pattern as the yokes: four holes of 2.2 mm on a circle of 14.0 mm and four of 3.2 mm between them.

![Arm box: flat faces and cross-sections with lettered holes](../images/frame-and-legs/arm-box.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:arm-box notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A, E | 1, 2 | round, 2.3 | 4 | -11.5, 60; -11.5, 73.26; 11.5, 60; 11.5, 73.26 | HX-12H housing |
| B, F | 1, 2 | opening, 20.4 x 29.9 | 1 | 0, 71.5 | does not apply |
| C, G | 1, 2 | round, 3.2 | 4 | -8.18, 33.06; -8.18, 48.93; 8.18, 33.06; 8.18, 48.93 | arm box cover |
| D, H | 1, 2 | opening, 9.1 x 13.3 | 1 | 0, 43.37 | does not apply |
| I | 3 | round, 2.2 | 4 | -7, -0.45; 0, -7.45; 0, 6.55; 7, -0.45 | lower arm yoke, 43 mm wide |
| J | 3 | round, 3.2 | 4 | -4.95, -5.4; -4.95, 4.5; 4.95, -5.4; 4.95, 4.5 | lower arm yoke, 43 mm wide |
| K | 3 | round, 9.0 | 1 | 0, -0.45 | does not apply |
<!-- END GENERATED -->

### Arm box cover

The box is open in front and behind, so it takes two covers. Each is a shallow channel of 1.0 mm sheet (inside radius 1.25 mm), whose two edges are screwed to the walls of the box. The triangle and the slot show the direction of the arm and carry nothing.

The drawing shows the rear cover, at negative x. For the front one turn the same part half around the upright line x 0, y -0.45, so make four alike. The model mirrors it instead, and only the triangle shows the difference: it moves by 0.4 mm.

![Arm box cover: flat faces and cross-sections with lettered holes](../images/frame-and-legs/arm-box-cover.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:arm-box-cover notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | triangle, 2.9 x 3.1, a mark that shows a direction | 1 | -0.24, 36.63 | does not apply |
| B | 1 | slot, 1.6 wide, 39.0 long, upright in the drawing | 1 | -0.45, 64.37 | does not apply |
| C, D | 2, 3 | round, 3.2 | 2 | -8.18, 33.06; -8.18, 48.93 | arm box |
<!-- END GENERATED -->

### Upper arm yoke, 41 mm wide

This yoke joins the second box to the first. In the frame `link3` that box lies like the first one in `link2`, but 1.13 mm farther to the left (y + 1.13), and so do its two covers. It is built like the lower one but is 38.0 mm wide inside, for the horns of servo 21. Its middle lies 0.65 mm to the left of the frame's origin, because the two horns of an HX-12H stand unequally far from the middle of the box below.
So the arm steps about 1 mm to the left at each HX-12H joint. A copy [keeps the steps](#what-to-keep-and-what-to-change).

![Upper arm yoke, 41 mm wide: flat faces and cross-sections with lettered holes](../images/frame-and-legs/elbow-yoke-41.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:elbow-yoke-41 notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | triangle, 2.6 x 2.6, a mark that shows a direction | 2 | -11.6, 0.65; 11.6, 0.65 | does not apply |
| B | 1 | round, 2.2 | 4 | -7, 0.65; 0, -6.35; 0, 7.65; 7, 0.65 | arm box |
| C | 1 | round, 3.2 | 4 | -4.95, -4.3; -4.95, 5.6; 4.95, -4.3; 4.95, 5.6 | arm box |
| D | 1 | round, 9.0 | 1 | 0, 0.65 | does not apply |
| E, G | 2, 3 | round, 2.2 | 3 | -7, 0; 0, 7; 7, 0 | horn |
| F | 2 | round, 3.2 | 2 | -4.95, 4.95; 4.95, 4.95 | horn |
| H | 3 | round, 3.2 | 2 | -4.95, 4.95; 4.95, 4.95 | does not apply |
<!-- END GENERATED -->

How this is known: worked out in the same way from the shapes `arm/link2.STL` and `arm/link3.STL`; not measured on a robot.

## Wrist

The second arm box carries servo 22, and on its horns sits the last yoke, the wrist. It holds servo 23, whose shaft points along the arm and turns the gripper. It also carries the camera, on a bracket of its own.

### Wrist yoke

This yoke is 38.0 mm wide inside, for the horns of servo 22. Servo 23 hangs under its top face with four screws, and the keyhole lets the shaft and the front of the housing through. The bends are 45 degrees with an inside radius of 0.75 mm. The two slanted faces are alike, so only one is drawn.

On the side of the camera the top runs out into a tongue with two short slots, `I`, for the camera bracket. Make them as slots, not as round holes: they stand 16.67 mm apart and the holes of the bracket 16.17 mm, so each screw sits 0.25 mm toward the other. The slots run across the arm and leave room for that.

![Wrist yoke: flat faces and cross-sections with lettered holes](../images/frame-and-legs/wrist-yoke.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:wrist-yoke notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A, D | 1, 2 | round, 2.2 | 3 | -7, 0; 0, 7; 7, 0 | horn |
| B | 1 | round, 3.2 | 2 | -4.95, 4.95; 4.95, 4.95 | does not apply |
| C, F | 1, 2 | opening, 7.0 x 10.0 | 1 | 0, 16.41 | does not apply |
| E | 2 | round, 3.2 | 2 | -4.95, 4.95; 4.95, 4.95 | horn |
| G | 3 | opening, keyhole, 22.1 x 34.5 | 1 | 6.24, 0.65 | does not apply |
| H | 3 | round, 2.2 | 4 | 6.77, -10.85; 6.77, 12.15; 20.02, -10.85; 20.02, 12.15 | HX-12H housing |
| I | 3 | slot, 3.2 wide, 3.7 long, upright in the drawing | 2 | -18.97, -7.68; -18.97, 8.99 | camera bracket |
<!-- END GENERATED -->

### Camera bracket

The bracket is a flat plate of 2.0 mm between the camera and the tongue of the wrist yoke. The outer pair of holes `A` takes the camera, the inner pair the yoke. The upper opening, `B`, lets the camera's cable through, so it must stay. Screws, places and a better hole size are under [make the camera bracket](lidar-and-camera-integration.md#make-the-camera-bracket).

![Camera bracket: flat faces and cross-sections with lettered holes](../images/frame-and-legs/camera-bracket.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:camera-bracket notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | round, 3.0 | 4 | -22.5, 0; -8.36, 21.53; 7.81, 21.53; 22.5, 0 | camera, wrist yoke |
| B | 1 | slot, 11.8 wide, 18.3 long, across in the drawing | 1 | -0.27, 12.61 | does not apply |
| C | 1 | slot, 5.8 wide, 18.2 long, across in the drawing | 1 | -0.27, -1.19 | does not apply |
<!-- END GENERATED -->

How this is known: worked out in the same way from the shapes `arm/link4.STL` and `arm/camera_connect_link.STL`; not measured on a robot.

## Gripper

Everything beyond the horn of servo 23 turns with the wrist. A small angle bracket holds the gripper plate, which stands beside the wrist axis and carries servo 24 on one side and the links on the other. The parts follow in the order of the chain, from the horn to the jaws. How wide the jaws open at which count is under [how the gripper moves](#how-the-gripper-moves).

### Wrist bracket

This angle of 2.0 mm (inside radius 1.0 mm) joins the gripper to the wrist. Its half ring lies on the horn of servo 23 and is screwed on with three screws of 2 mm. The upright side has two bosses, 8.0 mm across and 2.0 mm high, with holes for M3 that hold the gripper plate and the servo bracket. How the maker made the bosses is not known; [two washers](frame-screws-and-fits.md#screws-from-sheet-to-sheet) serve as well.

The three holes `B` are drawn 1.6 mm wide, so no M2 screw passes. Drill them 2.2 mm (a proposal).

![Wrist bracket: flat faces and cross-sections with lettered holes](../images/frame-and-legs/wrist-bracket.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:wrist-bracket notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | round, 3.2, through a boss 8.0 across and 2.0 high | 2 | -5, 10.16; 5, 10.16 | gripper plate, gripper servo bracket |
| B | 2 | round, 1.6 | 3 | 0, +/-7; 7, 0 | horn |
<!-- END GENERATED -->

### Gripper plate

All four links of the gripper turn on this flat plate, so the places of its four pivots decide whether the jaws stay parallel. The left gear link sits on the horn of servo 24, in the large hole of 22.0 mm around y = 14.01, z = 33.72. The right gear link turns in the hole at y = -13.99, z = 33.71. The parallel links turn in the two holes at y = +/-5.0, z = 52.69.

![Gripper plate: flat faces and cross-sections with lettered holes](../images/frame-and-legs/gripper-plate.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:gripper-plate notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | round, 22.0 | 1 | 14.01, 33.72 | does not apply |
| B | 1 | round, 3.2 | 7 | -13.99, 33.71; -13.11, 10.16; -5, 52.69; -4.99, 10.16; 5.01, 10.16; 5.01, 52.69; 13.13, 10.15 | gripper servo bracket, parallel link, right gear link, driven by the left one, spacer ring 6.0 x 2.0, wrist bracket |
<!-- END GENERATED -->

### Gripper servo bracket

This bracket holds servo 24 behind the gripper plate. It has the shape of a Z (two bends of 90 degrees, inside radius 1.0 mm), and its foot lies on the plate. The servo hangs in the window of the bracket, held at its back by four screws. Its toothed shaft reaches through the 22 mm hole of the plate.

The four holes `B` have the same fault as those of the wrist bracket. They are drawn 1.6 mm wide, the size of the holes in the housing, so no M2 screw passes. Drill them 2.2 mm (a proposal).

![Gripper servo bracket: flat faces and cross-sections with lettered holes](../images/frame-and-legs/gripper-servo-bracket.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:gripper-servo-bracket notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 2 | opening, 20.0 x 29.5 | 1 | 5.51, 33.71 | does not apply |
| B | 2 | round, 1.6 | 4 | -5.99, 22.21; -5.99, 45.22; 7.27, 22.21; 7.27, 45.21 | HX-12H housing |
| C | 3 | round, 3.2 | 4 | -13.11, 10.16; -4.99, 10.16; 5.01, 10.16; 13.13, 10.16 | gripper plate, wrist bracket |
<!-- END GENERATED -->

### Left gear link, driven by servo 24

This link drives the whole gripper. It is screwed to the horn of servo 24 with two screws, 7.0 mm above and below the axis, and its upper hole `B` carries the left finger.

The teeth cover only a part of the rim: seven teeth, one every 20 degrees, from 160 to 280 degrees (0 degrees is y, 90 degrees is z). A full wheel would have 18 teeth. It would have a pitch circle, the circle on which two wheels roll on each other, of 28.0 mm, a tip circle of 31.0 mm and a root circle of 24.9 mm.
The module, the pitch circle divided by the number of teeth, is therefore 1.556.

![Left gear link, driven by servo 24: flat faces and cross-sections with lettered holes](../images/frame-and-legs/gear-link-left.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:gear-link-left notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | round, 8.0 | 1 | 0, 0 | does not apply |
| B | 1 | round, 3.2 | 1 | 0, 30 | finger plate |
| C | 1 | round, 2.2 | 2 | 0, +/-7 | horn |
<!-- END GENERATED -->

### Right gear link, driven by the left one

This link is turned by the teeth of the left one, the other way round. It sits on a pin in the gripper plate, 28.0 mm from the horn's axis. It is not the mirror image of the left link: its seven teeth stand every 20 degrees from 250 to 370 degrees (-110 to 10). So a tooth of one link meets a gap of the other when both links stand at the same angle.

The seven teeth reach only so far. With the gear links more than about 100 degrees away from straight ahead, the last tooth leaves its gap and the right finger is no longer driven. That sets [a limit for servo 24](#how-far-you-may-open-it).

![Right gear link, driven by the left one: flat faces and cross-sections with lettered holes](../images/frame-and-legs/gear-link-right.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:gear-link-right notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | round, 3.2 | 2 | 0, 0; 0, 30 | finger plate, gripper plate |
<!-- END GENERATED -->

### Parallel link

The parallel link keeps the finger from tilting. It is as long as the gear link beside it: a thin bar, 3 mm wide, with an eye of 7 mm at each end, 30.0 mm apart. A ring, 6.0 mm wide and 2.0 mm high with a hole of 3.2 mm, keeps it off the gripper plate. The right gear link needs such a ring too, 2.2 mm high, although the model draws none. All seven pivots are listed layer by layer under [pins of the gripper](frame-screws-and-fits.md#pins-of-the-gripper).

The drawing holds the left link, in `l_in_link`; its second panel, y = 1.50, is only the narrow edge of the bar. The right one is the same part turned over. A point x, y, z of the drawing, also of the ring, lies at x, -y, z in the frame `r_in_link`.

![Parallel link: flat faces and cross-sections with lettered holes](../images/frame-and-legs/parallel-link.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:parallel-link notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | round, 3.0 | 2 | -0.16, 30; 0, 0 | finger plate, gripper plate, spacer ring 6.0 x 2.0 |
<!-- END GENERATED -->

### Finger plate

Both links of one side end at the finger. Each finger is two of these plates on top of each other, 6.0 mm together. The hole at 0, 0 joins the parallel link and the hole at 9.0, -18.98 the gear link. The distance of the two is 21.0 mm, the same as between the two pivots of one side on the gripper plate, so the finger stays upright.

![Finger plate: flat faces and cross-sections with lettered holes](../images/frame-and-legs/finger-plate.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:finger-plate notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | round, 3.2 | 2 | 0, 0; 9, -18.98 | left gear link, driven by servo 24, parallel link, the other finger plate |
| B | 1 | round, 2.0 | 2 | 1.32, 8.18; 1.32, 12.72 | finger tip, the other finger plate |
<!-- END GENERATED -->

### Finger tip

The finger tip is the jaw that touches the object. It is 9.0 mm wide, and is pushed over the end of the two finger plates. It is a solid block, not a sheet part. By the model only, two pins or screws of 2 mm hold it.

**The delivered jaw may not be the drawn one.** The maker's photograph of the gripper shows a smooth, glossy black cap with a straight lower edge, where the model has a round end. No pin or screw can be seen on it, and whether it has teeth on the grip side cannot be made out. So look at a real jaw before you make one, and take the two holes of 2 mm as the model's only. The cap is most likely plastic or rubber (inferred).

These are the shapes of the drawn jaw, in the coordinates of `l_out_link`, the left finger in the robot model:

1. **A block** from x -1.5 to 7.5. Its outline is that of the cut in the drawing: y -6.30 to 5.39, z 4.12 to 25.58, with a round lower end of 4.06 mm radius around y 1.32, z 8.18.
2. **A rounding** of 1.0 mm radius around both outer faces, at x -1.5 and 7.5. That is why the two faces in the drawing are 1.0 mm smaller all around than the cut.
3. **A pocket for the two finger plates,** x 0 to 6.0, open below. It reaches in y from -2.10 to 4.74 and up to z 12.72. Above that follows a half circle of 3.42 mm radius around y 1.32, z 12.72, so its top is at z 16.14. On both sides of the pocket stand cheeks of 1.5 mm. The wall behind it, on the side away from the grip, is only 0.65 mm thick.
4. **Nine notches** on the grip side, V-shaped, 1.0 mm deep, 0.67 mm wide at the face and 1.0 to 1.2 mm apart, over 9 mm. Between them eight flat strips remain, 7.0 mm wide and spread over 8.3 mm. Only they touch a flat object.

The right finger uses the same plates and the same tip. Only its frame in the robot model, `r_out_link`, lies differently: a point x, y, z of these drawings, for finger plate and tip alike, lies there at z, -y, x - 6.0 mm.

![Finger tip: flat faces and cross-sections with lettered holes](../images/frame-and-legs/finger-tip.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:finger-tip notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A, B | 1, 2 | round, 2.0 | 2 | 1.32, 8.18; 1.32, 12.72 | finger plate |
<!-- END GENERATED -->

How this is known: worked out in the same way from the shapes `arm/gripper_link.STL` and `gripper/*.STL`; not measured on a robot. The black color of the jaws is from the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) pages 10 and 36, and the shape of the smooth cap from its photograph on page 36; the material is inferred from both.

## How the gripper moves

The gripper is the one place of the robot where screws alone do not make the joint, because one servo must move two fingers. Servo 24 turns the **left** gear link, a short lever with teeth. The teeth mesh one to one with those of the right gear link, which turns on a plain pin, so the right link turns by the same angle the other way. The robot model hides this: it gives the driven joint the name `r_joint` and lets the left side follow, but the horn of the servo lies on the axis of the left link.

On each side a gear link and a parallel link, both 30.0 mm long, join the gripper plate to the finger. Their lower pivots are 21.0 mm apart on the plate and their upper pivots 21.0 mm apart on the finger, in the same direction. Such a parallelogram keeps the finger upright while it swings on an arc of 30 mm.

In the frame `gripper_link` the lower pivots of the gear links lie at z 33.7 mm, the left one, on the axis of servo 24, at y 14.0 and the right one at y -14.0. Those of the parallel links lie at z 52.7 mm, at y 5.0 and -5.0.

### From the angle to the gap

With `f` as the angle of the gear links away from straight ahead, the gap between the jaws is

`gap = 60.0 mm * sin(f) - 2.6 mm`

and the jaws reach `30.0 mm * cos(f)` further ahead than their pivots. In the robot model `f = 0.698 rad + angle of r_joint`. The table gives the result for four angles that stand out in the model or in the maker's settings:

| `r_joint` (rad) | Count of servo 24 in the model | `f` (rad) | Gap (mm) | Jaw tip from `link5`, along the arm (mm) |
|---|---|---|---|---|
| -0.629, "closed" in motion planning | 350 | 0.069 | 1.6 | 111.7 |
| 0 | 500 | 0.698 | 36.0 | 104.8 |
| 0.507, "open" | 621 | 1.205 | 53.5 | 92.5 |
| 0.75, upper limit | 679 | 1.448 | 57.0 | not given |

On the real robot the count for a given gap differs, because the horn can sit on any of its 25 teeth. The maker asks for 20 to 30 mm at count 500 ([trim the zero](servo-setup.md#trim-the-zero)); then `f` is 0.39 to 0.57 rad at that count.

The trim decides whether the gripper can close. The examined robot's servo 24 stores 380 as its lowest count. With 20 mm at 500 the gap at 380 would be below zero, so the jaws close fully; with the zero of the model they would stop 9 mm apart. The real relation is still to be measured.

### How hard it grips

The linkage also decides how hard the jaws press. The wider they stand, the less they move for each count, and the harder they press for the same torque. This is a calculation without friction, for the moment at which servo 24 is blocked and gives its stall torque of 1.18 N m (inferred):

| Gap (mm) | Force of each jaw at stall (N) |
|---|---|
| 1.6 | 19.7 |
| 36.0 | 25.6 |
| 53.5 | 54.6 |

In between, the force is, within one percent, the torque divided by `0.060 m * cos(f)`. The real force is smaller by the friction, and it was not measured. Do not hold a blocked grip for long, because the servo [can be ruined](../api/manipulator.md#opening-and-closing-the-gripper).

How this is known: inferred. The change of the gap was worked out from the drawn jaws and the joints of the robot model, and the torque is the maker's figure for the [HX-12H](../hardware/servos.md#models), the model that servo 24 most likely is.

### How far you may open it

**Do not open the gripper to the servo's upper limit.** At 800 counts `f` would be 1.65 to 1.83 rad with the maker's trim and 1.95 rad with the zero of the model. But the gap is widest at 1.57 rad, and beyond about 1.75 rad (100 degrees) the last teeth of the two gear links leave each other, so the right finger is no longer driven. The model stops at 0.75 rad of `r_joint`, that is `f` = 1.45. The real linkage gives no warning. With empty jaws servo 24 of the examined robot turned from 380 to 799 counts, and no stop held it before its own limits. Whether the teeth parted there was not looked at, so look at both fingers if a gripper has ever been opened that far.

How this is known: pivots, lengths and gap worked out from the shapes and joints of the robot model; the formula agrees with the drawn jaws within 0.3 mm. The turn of servo 24 was measured on 2026-12-31 under [another program than the maker's](../overview/as-examined.md#readings-under-another-system) ([motor-test.csv](../evidence/2026-12-31-arm-joint-ranges/motor-test.csv)).

## Check your copy

Measure the finished parts before you assemble the arm, because a yoke that does not fit its horns stops the work at the first joint. For sheet metal 0.3 mm is a fair tolerance.

| Measure | Expected (mm) | What it decides |
|---|---|---|
| inside width of the lower arm yoke | 40.0 as drawn, or the width over your horns | fits the horns of servo 20 |
| inside width of the upper arm yoke and of the wrist yoke | 38.0 | fits the horns of servos 21 and 22 |
| axis of servo 20 to axis of servo 21 | 80.0 | where the programs expect the gripper |
| axis of servo 21 to axis of servo 22 | 80.6 | the same |
| hole to hole on a gear link and on a parallel link | 30.0 | the jaws stay parallel |
| the two holes of a finger plate that take the links | 21.0 | the same |
| pivot of a gear link to pivot of the parallel link beside it, on the gripper plate | 21.0 | the same |
| axis of the left gear link to axis of the right one | 28.0 | the teeth mesh |

Then lay the holes that belong to one joint over each other, on paper or in your drawing program; [frame and legs](frame-and-legs.md#check-your-copy) gives the largest miss for the camera bracket on its slots. Last, move the finished gripper by hand, without power and without force.
Its jaws stay parallel from closed to open and reach the middle at the same time.

How this is known: the distances follow from the hole lists above and from the [joints of the arm](../hardware/mechanical.md#joints-of-the-arm) in the robot model. Nobody has tried these checks on a copy.

## What to keep and what to change

The maker's programs reckon with the joints as they lie on the original, so a copy must keep these points:

- the distances of 80.0 and 80.6 mm between the axes, because the programs that move the arm reckon with them;
- the hole patterns in line with the servo housings, because they set the zero of each joint;
- the toothed shafts of servos 20 to 22 on the robot's right, because the signs in the programs depend on it;
- the camera on the wrist yoke, before the wrist turns.

One thing is better not copied, and one you may change in a design of your own. The seven holes of 1.6 mm in the [wrist bracket](#wrist-bracket) and the [gripper servo bracket](#gripper-servo-bracket) are too small for their screws. A copy keeps the two sideways steps of about 1 mm. In your own design they can go: shift the holes of the yokes and bring the wrist back over the middle, if you
[change the robot description too](frame-and-legs.md#what-a-rebuild-should-not-copy).

## Limits of these drawings

The drawings come from one computer model, not from a part, so a real plate may be another version. The model is made of flat triangles, and every place in it is good to about 0.05 mm. What the pictures of the real robot confirm is told under [how far the model can be trusted](frame-and-legs.md#how-far-the-model-can-be-trusted).

A hole is drawn as a plain cylinder. Whether its thread is cut into the sheet or sits in a pressed nut cannot be seen. Proposals for each joint are under [what is screwed to what](frame-and-legs.md#what-is-screwed-to-what).

Some bends are drawn sharp: the cross-section then shows a short slanted step instead of an arc. Use the inside radius in the [table of faces and bends](frame-faces-and-blanks.md#faces-bends-and-blanks) for them.

**Next:** [faces, bends and flat blanks](frame-faces-and-blanks.md) and [corrections, screws and pivots](frame-screws-and-fits.md), which you need before you cut any part, then [servo set-up](servo-setup.md), because every servo needs its number and its zero before it goes into these parts.

## Open questions

You can cut and bend every part without these answers. They concern screws, pins and materials, and whether a real part has the thickness and width of the model.

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **Gripper:** the gear links, parallel links and jaws from the front and from the side beside a ruler; note what is metal and what is plastic, what kind of pin sits in each pivot, whether the jaws are smooth caps or toothed blocks, and what holds them.
- TODO(teardown-measure): **Upper arm and forearm:** thickness of one arm box and one cover, and the inside width of each fork.
- TODO(teardown-photo): **Shoulder:** the screws between the two discs, from above with the arm taken off.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>10 places cited</summary>

  - src/simulations/rospider_description/meshes/arm/link1.STL
  - src/simulations/rospider_description/meshes/arm/link2.STL
  - src/simulations/rospider_description/meshes/arm/link3.STL
  - src/simulations/rospider_description/meshes/arm/link4.STL
  - src/simulations/rospider_description/meshes/arm/camera_connect_link.STL
  - src/simulations/rospider_description/meshes/arm/gripper_link.STL
  - src/simulations/rospider_description/meshes/gripper/l_link.STL
  - src/simulations/rospider_description/meshes/gripper/r_link.STL
  - src/simulations/rospider_description/meshes/gripper/l_in_link.STL
  - src/simulations/rospider_description/meshes/gripper/l_out_link.STL

  </details>

- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - pages 10 and 36
  - page 20

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
