<!--
title: "Frame: faces, bends and flat blanks"
description: "Planes, bend radii and blank sizes of every sheet part -- on which side of each face the metal lies, how to work out a flat blank, and how to check it before you cut."
part: rebuild
status: draft
order: 10
group: Hardware
-->
# Frame: faces, bends and flat blanks

The frame of the robot is built from 38 different parts cut from sheet or plate: 33 kinds of sheet part, the display's window, and four kinds of links and finger plates for the gripper. Of these, 25 are bent. Servos and neighboring parts are screwed to their faces (the flat areas between the bends), so each face must stand where the drawings put it.
A drawing shows each face from one side only. To make the part you also need the side on which the metal lies, the radius of each bend and the size of the blank, the flat piece you cut before bending.
This page adds those three to the drawings. Take the side from the tables and not by eye, because a face on the wrong side moves its holes by a whole thickness.

This page rests on the maker's robot model, like the drawings. It covers the parts in that model, not the [two plates that the model lacks](frame-body-parts.md#two-plates-that-the-model-lacks). Nobody has bent a part by these figures. Read first: [how to read the drawings](frame-and-legs.md#read-the-drawings).

The picture shows one part, the foot saddle, on its way from faces to blank. Look at the blue lines: face 1 is drawn from inside the U, faces 2 and 3 from outside.

![The foot saddle cut open with both sides of its three faces, one bend enlarged, and the same strip laid flat](../images/frame-faces-and-blanks/from-face-to-blank.svg)

## How a drawing becomes a bent part

Follow the foot saddle, the small U that holds the foot in the end of the shin. Its [drawing](frame-leg-parts.md#foot-saddle) shows three flat faces, and the title of face 1 names the plane x = 113.69, in millimeters in the coordinate system of the lower leg. That is one side of the metal. The row of the foot saddle in the [table for the leg](#legs) says `1: x 113.69, 115.19`, so the metal reaches from the drawn side to x = 115.19.

The same row says "two of 90 deg, 0.5": two bends join the three faces, each with an inside radius of 0.5 mm. The metal in a bend belongs to neither face, but it has a length of its own. Add it to the lengths of the faces, and you have the length of the blank: 48.1 mm. Cut the blank with its holes, bend it twice, and the faces should stand in the planes of the table.

This has three consequences:

- **The drawn side follows no rule.** It can be the inside or the outside, even within one part, so look up every face.
- **The blank depends on your machine.** Sheet metal does not bend alike on every press. The blank sizes here hold for one usual bend allowance, the length of metal reckoned for a bend.
- **Radius and blank go together.** If you bend with another radius, the old blank no longer puts the holes in their places.

## What you need

The page completes other pages, so have these at hand:

- **The drawing of the part**, for outline and holes: [body](frame-body-parts.md), [legs](frame-leg-parts.md), [arm and gripper](frame-arm-parts.md). The thickness stands in its title.
- **Sheet and plate** in the thickness of the part. How much of each is on [frame and legs](frame-and-legs.md#what-you-need).
- **A way to cut and bend.** The parts are made for laser cutting and a bending press.
- **A strip of the same sheet** for a test bend, and a caliper.

## Faces, bends and blanks

The tables answer three questions for each part: where is the metal, how is it bent, how large is the blank? They follow the three pages of drawings, with the gripper apart. A part has the name of its drawing file, for example `foot-saddle` for `foot-saddle.svg`.

- **Faces.** The number is that of the face in the drawing. The first figure is the drawn side, the second the other side. The metal lies between the two.
- **Bends.** The angle says how far the sheet turns out of the flat. The radius is the inside radius as drawn.
- **Flat blank.** The outer size before bending, worked out [as below](#work-out-a-flat-blank). "Does not apply" marks a part without bends: its drawing is already its blank.

Most inside radii are 0.5 or 0.75 mm, less than the thickness of the sheet. Larger ones are on the shin, the feet of the arm tower, the arm box cover, the wrist bracket and the gripper servo bracket.

The outside radius is drawn one thickness larger than the inside radius, with three exceptions. It is 1.5 mm on the knee bracket and 2.0 mm on the wrist bracket and the gripper servo bracket, where the drawing program left the corner thicker. So go by the inside radius, also for the blank: the metal of a bend begins where the inside of the face ends, not where the drawn outside ends.

### Slanted faces

Most faces lie square to an axis, and the table names that axis: x, y or z. A slanted face has a normal instead, that is a direction of length 1 at a right angle to the face. The two figures behind it are the distances of the two sides from the origin along that direction.

Face 2 of the rear side panel is an example. It stands at a right angle to the direction (-0.707, 0.707, 0), and its two sides are 45.55 and 47.05 mm away from the origin in that direction.

A point of a slanted face lies at

`a * right + b * up + d * normal`

where `a` and `b` are its two coordinates in the panel (mm), `right` and `up` are the two directions under the title of the panel, and `d` is one of the two distances (mm).

### Body

The plates of the body are flat, while the battery cover, the panels, the arm tower and the back wall are bent. The two side panels are listed for the left side only, because [the right one is the same part turned over](frame-body-parts.md#rear-side-panel). The two sides of the arm tower are mirror images and have a row each.

<!-- BEGIN GENERATED table file=data/hardware/frame-faces.yaml columns=part,planes,bends,flat_mm where=group:body -->
| Part | Faces: drawn side, other side (mm) | Bends, inside radius (mm) | Flat blank (mm) |
|---|---|---|---|
| bottom-plate | 1: z 0.00, 1.50 | none | does not apply |
| deck | 1: z 33.50, 35.00 | none | does not apply |
| battery-cover | 1: z 0.00, -1.50; 2: x 71.22, 69.72; 3: x -2.78, -1.28 | two of 90 deg, 0.75 | 99.2 x 64.1 |
| front-panel | 1: x 119.23, 120.73; 2: z 33.50, 32.00; 3: z 1.55, 3.05; 4: z 1.55, 3.05; 5: z 33.50, 32.00 | four of 90 deg, 0.75 | 83.4 x 47.2 |
| rear-panel | 1: x -97.07, -98.57; 2: z 33.50, 32.00; 3: z 1.55, 3.05; 4: z 33.50, 32.00; 5: z 1.55, 3.05 | four of 90 deg, 0.75 | 83.4 x 47.2 |
| side-panel-rear-left | 1: y 49.70, 51.20; 2: normal (-0.707, 0.707, 0.000), 45.55, 47.05; 3: z 32.00, 33.50; 4: z 1.45, 2.95; 5: z 1.45, 2.95; 6: z 33.50, 32.00 | one of 45 deg and four of 90 deg, 0.5 | 60.2 x 46.6 |
| side-panel-front-left | 1: y 39.86, 41.36; 2: normal (0.707, 0.707, 0.000), 54.26, 55.76; 3: z 33.55, 32.05; 4: z 3.00, 1.50; 5: z 1.50, 3.00; 6: z 33.55, 32.05 | one of 45 deg and four of 90 deg, 0.5 | 51.4 x 46.6 |
| arm-tower-side-left | 1: y 33.46, 34.96; 2: normal (0.000, 0.874, 0.486), 61.05, 62.55; 3: z 73.58, 75.08; 4: z 36.50, 35.00; 5: z 36.50, 35.00 | 29.1 deg and 60.9 deg, 0.75; two feet of 90 deg, 1.5 | 93.3 x 55.6 |
| arm-tower-side-right | 1: y -33.46, -34.96; 2: normal (0.000, -0.874, 0.486), 61.05, 62.55; 3: z 75.08, 73.58; 4: z 36.50, 35.00; 5: z 36.50, 35.00 | 29.1 deg and 60.9 deg, 0.75; two feet of 90 deg, 1.5 | 93.3 x 55.6 |
| arm-tower-top | 1: z 76.58, 75.08; 2: normal (0.950, 0.000, 0.313), 51.42, 49.92; 3: z 92.73, 91.23 | two of 71.8 deg, 0.75 | 118.4 x 59.0 |
| back-wall | 1: x -99.07, -100.57; 2: normal (-0.950, 0.000, 0.313), 120.00, 118.50; 3: z 35.00, 36.50; 4: z 92.73, 91.23; 5: z 92.73, 91.23 | 18.2 deg, 90 deg and two of 71.8 deg, 0.75 | 84.1 x 73.7 |
| top-plate | 1: z 94.23, 92.73 | none | does not apply |
| display-window | 1: x 117.23, 119.23 | none | does not apply |
| turntable-disc-lower | 1: z 75.08, 76.58 | none | does not apply |
| bearing-ring | 1: z 82.58, 84.58 | none | does not apply |

- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

### Legs

Every part of a leg is bent, and each fits all six legs. The coordinates are those of the left front leg.

<!-- BEGIN GENERATED table file=data/hardware/frame-faces.yaml columns=part,planes,bends,flat_mm where=group:leg -->
| Part | Faces: drawn side, other side (mm) | Bends, inside radius (mm) | Flat blank (mm) |
|---|---|---|---|
| hip-bracket | 1: x 23.28, 21.78; 2: y 19.05, 20.55; 3: y -19.05, -20.55; 4: z 21.45, 22.95; 5: z -19.06, -20.56; 6: normal (0.708, 0.000, 0.706), 26.91, 25.41; 7: normal (0.706, 0.000, -0.708), 25.22, 23.72; 8: normal (0.707, -0.707, 0.000), 5.79, 7.29; 9: normal (0.707, 0.707, 0.000), 7.29, 5.79 | eight of 45 deg, 0.5 | 97.4 x 98.2 |
| upper-leg-saddle | 1: x 37.58, 39.08; 2: z 16.89, 18.39; 3: z -15.52, -17.02; 4: z -15.52, -17.02; 5: z 16.89, 18.39 | four of 90 deg, 0.5 | 27.7 x 50.1 |
| upper-leg-frame | 1: x 39.08, 40.58; 2: z -18.34, -19.84; 3: z 19.76, 21.26 | two of 90 deg, 0.5 | 120.8 x 53.0 |
| upper-leg-cover | 1: normal (0.896, -0.443, 0.000), 59.31, 60.81; 2: y -12.29, -13.79; 3: z -18.34, -16.84; 4: z 19.76, 18.26; 5: z 19.76, 18.26; 6: z -18.34, -16.84 | 63.7 deg and four of 90 deg, 0.5 | 50.3 x 54.6 |
| knee-bracket | 1: z 18.64, 17.14; 2: z -16.68, -15.18; 3: y -22.40, -20.90; 4: normal (0.000, -0.727, -0.686), 22.90, 21.40; 5: normal (0.000, -0.727, 0.686), 24.25, 22.75 | two of 46.7 deg and two of 43.3 deg, 0.75 | 44.0 x 99.1 |
| shin | 1: y -20.70, -19.20; 2: z 15.44, 16.94; 3: z -13.48, -14.98; 4: normal (0.000, -0.727, 0.686), 20.94, 22.44; 5: normal (0.000, -0.727, -0.686), 21.10, 19.60 | two of 46.7 deg and two of 43.3 deg, 1.0 | 86.3 x 82.7 |
| foot-saddle | 1: x 113.69, 115.19; 2: z -13.06, -11.56; 3: z 15.44, 13.94 | two of 90 deg, 0.5 | 18.0 x 48.1 |
<!-- END GENERATED -->

### Arm

The arm is made of bent forks and boxes between two flat plates, the upper turntable disc and the camera bracket. The wrist yoke has a second slanted face, number 5 in the table, that its drawing leaves out. It is the mirror image of face 4 in the plane y = 0.65, and without it the yoke has only one arm. The part's coordinates are those of the drawing, which is [turned back by 0.0144 rad](frame-arm-parts.md#the-parts-of-the-arm) against the robot model.

<!-- BEGIN GENERATED table file=data/hardware/frame-faces.yaml columns=part,planes,bends,flat_mm where=group:arm -->
| Part | Faces: drawn side, other side (mm) | Bends, inside radius (mm) | Flat blank (mm) |
|---|---|---|---|
| turntable-disc-upper | 1: z 2.00, 0.00 | none | does not apply |
| shoulder-foot | 1: z 3.50, 2.00; 2: y -16.00, -17.50; 3: y 16.00, 17.50; 4: y 17.50, 16.00; 5: y -17.50, -16.00 | four of 90 deg, 0.75 | 46.0 x 53.1 |
| shoulder-sleeve | 1: x 14.76, 13.76; 2: x -14.76, -13.76; 3: z 7.07, 6.07; 4: y 17.00, 16.00; 5: y -17.00, -16.00; 6: y -17.00, -16.00; 7: y 16.00, 17.00 | six of 90 deg, 0.75 | 43.7 x 87.6 |
| elbow-yoke-43 | 1: z 27.13, 25.63; 2: y -20.45, -21.95; 3: y 19.55, 21.05; 4: normal (0.000, 0.707, 0.707), 27.50, 29.00; 5: normal (0.000, -0.707, 0.707), 29.64, 28.14 | four of 45 deg, 0.75 | 28.0 x 90.7 |
| arm-box | 1: y 11.38, 12.88; 2: y -13.78, -12.28; 3: z 28.63, 27.13; 4: z 90.50, 92.00; 5: z 90.50, 92.00 | four of 90 deg, 0.75 | 28.0 x 172.3 |
| arm-box-cover | 1: x -14.18, -13.18; 2: y 10.38, 11.38; 3: y -11.28, -12.28 | two of 90 deg, 1.25 | 37.8 x 61.0 |
| elbow-yoke-41 | 1: z 27.13, 25.63; 2: y 21.13, 19.63; 3: y -19.83, -18.33; 4: normal (0.000, -0.707, 0.707), 28.13, 26.63; 5: normal (0.000, 0.707, 0.707), 27.55, 29.05 | four of 45 deg, 0.75 | 28.0 x 88.6 |
| wrist-yoke | 1: y -19.85, -18.35; 2: y 19.65, 21.15; 3: z 48.51, 47.01; 4: normal (0.000, -0.707, 0.707), 44.47, 42.97; 5 (not drawn, the mirror image of face 4 in the plane y = 0.65): normal (0.000, 0.707, 0.707), 45.39, 43.89 | four of 45 deg, 0.75 | 48.0 x 133.4 |
| camera-bracket | 1: z 0.00, 2.00 | none | does not apply |
<!-- END GENERATED -->

### Gripper

Only two parts of the gripper are bent. The wrist bracket has one bend of 90 degrees and a blank of 19.7 x 26.0 mm; the gripper servo bracket has two and a blank of 41.6 x 67.2 mm. All three bends have an inside radius of 1.0 mm. The first three parts in the table are turned back by 0.0144 rad like the wrist yoke.

<!-- BEGIN GENERATED table file=data/hardware/frame-faces.yaml columns=part,planes where=group:gripper -->
| Part | Faces: drawn side, other side (mm) |
|---|---|
| wrist-bracket | 1: x -5.00, -3.00; 2: z 0.00, 2.00 |
| gripper-plate | 1: x 0.50, -1.00 |
| gripper-servo-bracket | 1: z 17.97, 16.47; 2: x 27.82, 26.32; 3: x 0.50, 2.00 |
| gear-link-left | 1: x 0.00, 3.00 |
| gear-link-right | 1: x 3.00, 0.00 |
| parallel-link | 1: x 3.00, 0.00 |
| finger-plate | 1: x 3.00, 0.00 |
<!-- END GENERATED -->

<details>
<summary>Bends and blanks of the seven gripper parts</summary>

<!-- BEGIN GENERATED table file=data/hardware/frame-faces.yaml columns=part,bends,flat_mm where=group:gripper -->
| Part | Bends, inside radius (mm) | Flat blank (mm) |
|---|---|---|
| wrist-bracket | one of 90 deg, 1.0 | 19.7 x 26.0 |
| gripper-plate | none | does not apply |
| gripper-servo-bracket | two of 90 deg, 1.0 | 41.6 x 67.2 |
| gear-link-left | none | does not apply |
| gear-link-right | none | does not apply |
| parallel-link | none | does not apply |
| finger-plate | none | does not apply |
<!-- END GENERATED -->

</details>

How this is known: planes and radii worked out with a program from the shapes in the maker's robot model ([Hiwonder's code](../overview/references.md#maker-code), folder `src/simulations/rospider_description/meshes`).
For every sheet part a solid built from the drawings and these tables has the volume of the original shape within 0.02 cubic centimeters. No part of a real robot was measured.

## Work out a flat blank

The blank sizes in the tables are a check, not a cutting plan, because the right size depends on how your machine bends. So work out each blank yourself:

1. **Find your factor.** The metal in a bend is as long as an arc a little inside the middle of the sheet. The factor `k` says how deep that arc lies. The tables use 0.40, a usual starting value and not the maker's. Bend a test strip on your own machine and put your own factor in its place.
2. **Work out the length of each bend:**

   `L = w * (r + k * t)`, with the factor of the tables `L = w * (r + 0.40 * t)`

   | Symbol | Meaning | Unit |
   |---|---|---|
   | `L` | length of metal in one bend | mm |
   | `w` | angle of the bend | radians (90 degrees are 1.571) |
   | `r` | inside radius, from the table | mm |
   | `k` | how deep the arc lies, as a part of the thickness; 0.40 in the tables | none |
   | `t` | thickness of the sheet | mm |

3. **Add up faces and bends** in the order in which they follow each other in the part.

The foot saddle shows the sum. It has two legs of 10.0 mm, a middle of 24.6 mm between the bends, and two bends of `1.571 * (0.5 + 0.6) = 1.73 mm`. Together that is 48.1 mm, as in the table.

The knee bracket shows it for slanted faces, whose thick corners invite a mistake. Measure each face on its inner side, from one bend to the next. That gives two walls of 29.9 mm, two slants of 7.8 mm and a back of 19.4 mm. The four bends together turn 180 degrees, so they add `3.142 * (0.75 + 0.6) = 4.2 mm`. The sum is 99.1 mm. If you add the outer sides of the faces instead, you get 2.5 mm too much, and every hole of the walls moves.

If your machine cannot bend the drawn radius, keep the planes of the faces and work the blank out again.

How this is known: the blanks in the tables were computed with the factor 0.40. A second program that rebuilt every part from the drawings and planes agrees with all of them within 0.1 mm. Seven were also added up by hand: foot saddle, knee bracket, shoulder foot, shoulder sleeve, arm box, wrist bracket and gripper servo bracket. None was cut or bent.

## Check your copy

Two checks tell you whether the blank is right while it is still flat, and a third whether the bent part fits its neighbor:

1. **Before cutting, the size.** Work out your blank once with the factor 0.40. Its outer size must agree with the table within 0.3 mm.
2. **Before bending, the volume.** Take the area of the blank, holes taken off, times the thickness. It must agree with the volume of the part in the [parts data](../data/hardware/frame-parts.yaml) (field `volume_cm3`) within 2 percent. The wrist bracket is the exception. Its volume of 0.88 cubic centimeters holds two raised rings and a thick corner that are not in the blank, so its blank must have 0.68.
3. **After bending, the width.** Measure over two faces that stand opposite each other. The knee bracket must be 32.3 mm wide inside and the shin 31.9 mm outside, or the shin does not slide in.

Whether the holes of neighboring parts meet is a check of its own, also before you drill or bend: [frame and legs](frame-and-legs.md#check-your-copy) has the limits.

How this is known: the two widths follow from the planes in the table for the leg. The checks were not tried on real parts.

## What to copy and what not

Copy the planes of the faces and the places of the holes. The [distances between the joint axes](frame-and-legs.md) rest on them, and the programs that move the robot reckon with those distances.

Do not copy three things blindly. The factor 0.40 is only a starting value. The thicker corners of the knee bracket, the wrist bracket and the gripper servo bracket come from the drawing program. And some holes and widths of the drawings do not fit the parts they meet. [What to change before you cut](frame-screws-and-fits.md#what-to-change-before-you-cut) lists them all, because the drawing files still show them as the model has them.

**Next:** [corrections, screws and pivots](frame-screws-and-fits.md) before you cut, then [put the frame together](frame-and-legs.md#put-the-frame-together).

## Open questions

The gaps concern the real parts: how they were bent is not known. Until one has been measured, a part made from this page fits the model, and its fit to an original is open.

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-measure): **Faces, bends and blanks:** the outside width of one hip bracket and one knee bracket with a caliper, and the inside radius of one bend with a radius gauge.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>14 places cited</summary>

  - src/simulations/rospider_description/meshes/body/base_link.STL
  - src/simulations/rospider_description/meshes/body/coxa_LF.STL
  - src/simulations/rospider_description/meshes/body/femur_LF.STL
  - src/simulations/rospider_description/meshes/body/tibla_LF.STL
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

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
