<!--
title: "Frame: leg parts"
description: "Drawings and hole lists of the seven sheet parts of a leg -- hip bracket, upper leg, lower leg and foot, with outline, bends, fork widths and the place of every servo hole."
part: rebuild
status: draft
order: 8
group: Hardware
-->
# Frame: leg parts

A leg carries the weight of the robot from the body to the floor. Three servos move it, one of them in the body. You make the leg from seven bent sheet parts. You buy the servos, their horns (the discs on
their shafts), rivets and screws, and you buy or make the round foot. All six legs use the same seven parts, because each part is symmetrical and fits the left and the right side.
The brackets grip the servos and hang on the body by the hip servo. Remember that the holes around the horns set the zero of each joint: a pattern turned by 5 degrees turns the leg by 5 degrees.

The page rests on the maker's published robot model, in which every part is a body of its own. No real leg has been measured, and nobody has built one from these drawings.

Read first: [how to read the drawings](frame-and-legs.md#read-the-drawings).

## How one leg goes together

The drawing shows the parts in their places around two servo housings, with the body to the left. All servos stand at count 500, the middle of their range of 1000 counts. The cover and the foot saddle are named but not drawn.
"Out" is measured from the hip axis; "up" and "down" are measured from the origin of the hip bracket's frame.

![One leg from the side with all servos at count 500, each part named](../images/frame-and-legs/one-leg-from-the-side.svg)

Follow the load from the body down to the floor. The hip servo sits in the body, and its shaft stands upright. The **hip bracket** is two forks in one part. Its upright fork
grips the horns of the hip servo from above and below, and its level fork grips the horns of the upper leg servo from both sides.

The housing of the upper leg servo is itself a piece of the leg. The **upper leg servo saddle** is screwed to its far end and to the **upper leg frame**. The frame is a
fork too, and it grips the horns of the knee servo. The **upper leg cover** closes and stiffens it.

The housing of the knee servo sits in the **knee servo bracket**. The **shin** slides into the lower end of that bracket, and the **foot saddle** closes the shin and holds the **foot dome**, the half ball on which the leg stands.

This has three consequences:

- **The forks must fit the horns.** Two horns hold each servo, and no joint has a bearing of its own. So the inside width of a fork depends on the horns you buy.
- **The holes around the horns set the zero.** Each pattern is a circle of about 14 mm, in line with the housing of its servo. At count 500 the housing of the upper leg servo is
  then level and that of the knee servo upright. The line from the upper leg axis to the knee axis still falls by 22 degrees, because the frame reaches down as well as outward.
- **Only the servos make a leg left or right.** The toothed shaft of the upper leg servo and of the knee servo faces the front of the robot on both sides. So a right leg is the same metal with the servos the other way round.

How this is known: worked out from the shapes in the maker's robot model.

## The parts of one leg

The table says how many of each part the robot needs and how large the finished part is. The number is for all six legs, so you make 42 pieces. All are 1.5 mm thick.

<!-- BEGIN GENERATED table file=data/hardware/frame-parts.yaml columns=part,quantity,size_mm,mass_as_aluminum_g,use where=group:leg -->
| Part | How many | Size (mm) | Mass if of aluminum (g) | What it does |
|---|---|---|---|---|
| Hip bracket | 6 | 66.1 x 41.1 x 43.5 | 12.7 | joins the horns of the hip servo with the horns of the upper leg servo |
| Upper leg servo saddle | 6 | 9.6 x 27.7 x 35.4 | 4.3 | screwed to the far end of the upper leg servo; joins it to the upper leg frame |
| Upper leg frame | 6 | 42.1 x 53.0 x 41.2 | 12.0 | carries the horns of the knee servo |
| Upper leg cover | 6 | 33.9 x 29.3 x 38.1 | 7.6 | stiffens the frame and closes it on the outside; held by four push rivets |
| Knee servo bracket | 6 | 44.0 x 37.5 x 35.3 | 8.9 | holds the knee servo and joins it to the shin |
| Shin | 6 | 86.3 x 30.5 x 31.9 | 18.4 | the lower leg |
| Foot saddle | 6 | 12.0 x 18.0 x 28.5 | 2.0 | holds the foot dome in the end of the shin |

- **Foot saddle:** The model draws this part turned by 0.0068 rad (0.4 degrees) about z in its frame, as it draws the two holes of the shin. The drawing and the list of holes are turned back about the middle of the part, so they meet the shin's holes within 0.1 mm.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

One leg weighs about 66 g in sheet metal and 104 g in the two servos that move with it. A student team [weighed the parts of its own robot](frame-and-legs.md#masses) and
found 79 g for the hip bracket, upper leg and lower leg with screws, rivets and foot. That fits aluminum of this thickness.

For sheet, rivets and feet see [what you need](frame-and-legs.md#what-you-need) for the whole frame. For the screws see [what is screwed to what](frame-and-legs.md#what-is-screwed-to-what).

### Which way the coordinates point

All drawings show the left front leg, each part in the frame (coordinate system) of its link. The frames turn from link to link, so a part can stand upside down in its drawing. This table says where the axes point on the robot at count 500:

| Parts | Frame | Origin | x | y | z |
|---|---|---|---|---|---|
| hip bracket | `coxa_LF` | on the hip axis | outward along the leg | level, across the leg | up |
| upper leg saddle, frame, cover | `femur_LF` | on the upper leg axis | outward | down | across the leg, to the rear |
| knee bracket, shin, foot saddle | `tibla_LF` | on the knee axis | down along the leg | toward the body | across the leg, to the rear |

So on the upper and lower leg the walls at negative z are the front ones, on the side of the toothed shafts. The maker's names mean hip (`coxa`), upper leg (`femur`) and lower leg (`tibla`, spelled so by the maker); `LF` is left front.

### On the other five legs

To place the parts of another leg in the robot model, for a drawing or a simulation, take the coordinates of the left front leg and move them. On a left leg a point x, y, z of the drawing lies at x, y, z + s, and on a right leg at x, -y, z + s. The shift s, in millimeters, is this:

| Leg | Hip bracket | Upper leg parts | Lower leg parts |
|---|---|---|---|
| left middle | 0.0 | -0.1 | -3.3 |
| left rear | 0.0 | 0.7 | -1.6 |
| right front | 0.0 | 0.0 | -0.1 |
| right middle | 0.0 | -0.25 | 0.0 |
| right rear | 0.0 | 0.6 | -0.25 |

The changed sign of y does not ask for a mirrored part, because each part is alike on both sides. The hip bracket goes on as it is. The upper and lower leg parts are turned by 180 degrees about x. If your program can only turn and not mirror, use x, -y, c + s - z for them, with c = 1.3 for the upper leg, 1.95 for knee bracket and shin, and 2.35 for the foot saddle. The toothed shafts stay at negative z on every leg. The shifts are only [choices of the drawing program](frame-and-legs.md#small-offsets-that-look-odd). Against the places of the joints they cancel out, so on the front and middle legs the metal sits alike.

The two rear legs are the exception: there the model draws everything below the hip bracket 1.4 mm farther to the rear. That is a slip of the drawing and not another part, because the same horns hold the servo on every leg. [Which wall moves](frame-screws-and-fits.md#which-wall-moves) has the places that real horns give.

### How to use the hole lists

Below each drawing stands the list of its holes. The letter and the face number are those in the drawing. "How many" counts the holes in one face.
"Lines up with" names the part that the hole must meet. "Horn" is the disc on a servo's shaft, and "HX-35H housing" is the servo itself; all servos of a leg are of the model HX-35H.
"Does not apply" stands at openings that meet no hole of another part.

How this is known: sizes and volumes worked out from the shapes in the robot model, the directions from its joints; the shifts from the outer limits of each part in the files of all six legs, which agree within 0.05 mm (0.07 mm in y on the left rear leg); the mass is the volume times the density of aluminum.

## Hip

The hip is one part. It turns with the hip servo and carries everything below it.

### Hip bracket

The bracket decides how far the upper leg axis lies from the hip axis: 45.04 mm. It is one flat cross, bent into two forks that stand at a right angle to each other.

| Fork | Faces | Grips | Inside width (mm) |
|---|---|---|---|
| upright | 4 and 5 | the hip servo, from above and below | 40.5 |
| level | 2 and 3 | the upper leg servo, from both sides | 38.1 |

The axis of the level fork lies 1.13 mm above the origin of the frame on the left front leg, and up to 1.18 mm on others.

**Check the inside widths against your horns before you bend.** The model draws the lower side of the upright fork 0.5 mm inside the horn it is screwed to. From horn face to horn face the model's horns take 41.0 mm there, while the maker's 3-D model of the servo with its horns takes [40.5 mm](frame-screws-and-fits.md#width-over-the-horns), just the fork as drawn.
The level fork fits the horns of the model exactly, but those are thinner than the horns that come with the servo. With shop horns it must be wider than 38.1 mm: [measure your servo first](servo-setup.md#what-you-need). Then [move both walls alike](frame-screws-and-fits.md#which-wall-moves).

To bend the cross, start from its middle square. Each arm leaves the middle square with a bend of 45 degrees, runs 10 mm at a slant and bends again by 45 degrees. The inside radius is about 0.5 mm.

The hole of 12 mm in the middle square lets cables through. The four holes around each axis sit on a circle of 13.8 mm, while the horn has its holes on 14.0 mm. So leave them the 0.1 mm of play that this needs.
They are 2.2 mm wide, with a cone of 90 degrees from outside, 3.2 mm across at the surface and 0.5 mm deep.

The cone is too small to sink an M2 flat head of 3.8 mm, and the maker's pictures show round heads of about 3.7 mm that stand on the bracket. So use M2 screws with round heads, and leave the cone out if you like (inferred).

![Hip bracket: flat faces and cross-sections with lettered holes](../images/frame-and-legs/hip-bracket.svg)

The holes B, D, F and H take the horn screws. Through C, E, G and I you reach the screw in the middle of each horn.

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:hip-bracket notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | round, 12.0 | 1 | 0, 1.2 | does not apply |
| B, D | 2, 3 | round, 2.2; countersunk to 3.2 on the outside | 4 | 38.15, 1.16; 45.04, -5.75; 45.06, 8.05; 51.95, 1.14 | horn |
| C, E | 2, 3 | round, 7.9 | 1 | 45.05, 1.15 | does not apply |
| F, H | 4, 5 | round, 2.2; countersunk to 3.2 on the outside | 4 | -6.9, 0; 0, +/-6.9; 6.9, 0 | horn |
| G, I | 4, 5 | round, 7.9 | 1 | 0, 0 | does not apply |
<!-- END GENERATED -->

How this is known: shapes and widths worked out from the robot model (`body/coxa_LF.STL`); the screw heads looked at in the maker's pictures.

## Upper leg

The upper leg hangs in the level fork of the hip bracket. It is made of the upper leg servo itself and three sheet parts: a saddle, a frame and a cover.

### Upper leg servo saddle

The saddle joins the servo to the frame, and it is all that holds the servo in the upper leg. It is a U with two ears on each side (inside radius 0.5 mm).
Each ear takes one self-tapping screw into the far end of the servo's housing. Behind these are M2 x 4; in front, on the side of the toothed shaft, a short screw does not hold and [M2 x 28](frame-screws-and-fits.md#screws-into-servo-housings) goes in (inferred). The base has four holes of 3.2 mm, 18.0 x 20.0 mm apart, for the upper leg frame.

![Upper leg servo saddle: flat faces and cross-sections with lettered holes](../images/frame-and-legs/upper-leg-saddle.svg)

The holes A meet the frame; B to E are the four ears.

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:upper-leg-saddle notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | round, 3.2 | 4 | -8.99, 10.68; -8.97, -9.32; 9.01, 10.7; 9.03, -9.3 | upper leg frame |
| B | 2 | round, 2.2 | 1 | 32.75, -10.05 | HX-35H housing |
| C, E | 3, 5 | round, 2.2 | 1 | 32.76, 10.09 | HX-35H housing |
| D | 4 | round, 2.2 | 1 | 32.76, -10.05 | HX-35H housing |
<!-- END GENERATED -->

### Upper leg frame

The frame carries the knee, so it sets where the knee axis lies: 77.1 mm from the upper leg axis. It is a U, 38.1 mm wide inside (inside radius 0.5 mm), and its two walls are alike.
As at the hip bracket, that width fits the thin horns of the model. Shop horns [need more](servo-setup.md#what-you-need): [move both walls alike](frame-screws-and-fits.md#which-wall-moves), and make the [cover](#upper-leg-cover) wider with them.

The middle of the horn pattern sits at 71.32, 29.33. That is 32.24 mm outward of the face that lies on the saddle and 29.33 mm below the axis of the upper leg servo. The four holes lie along and across the long side of that servo.

The holes for the horn screws, `B` in one wall and `G` in the other, are 1.8 mm wide, with a cone of 90 degrees from outside, 3.2 mm across and 0.7 mm deep. An M2 screw does not pass 1.8 mm. Drill them 2.2 mm if you use M2 (a proposal; the maker's screw is not known).

The four holes `A` in the base are 2.6 mm. M3 screws through the saddle most likely cut or find their thread there (inferred from the two sizes, 3.2 and 2.6 mm).

![Upper leg frame: flat faces and cross-sections with lettered holes](../images/frame-and-legs/upper-leg-frame.svg)

The drawing shows the frame upside down, because y points down on the robot. The holes that matter most are B and G, which set the zero of the knee.

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:upper-leg-frame notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | round, 2.6 | 4 | -8.99, 10.7; -8.97, -9.3; 9.01, 10.72; 9.03, -9.28 | upper leg servo saddle |
| B | 2 | round, 1.8; countersunk to 3.2 on the outside | 4 | 64.33, 29.2; 71.19, 36.32; 71.45, 22.34; 78.32, 29.46 | horn |
| C | 2 | round, 7.7 | 1 | 71.32, 29.33 | does not apply |
| D, I | 2, 3 | opening, 10.2 x 16.5 | 1 | 60.7, 14.28 | does not apply |
| E | 2 | round, 3.2 | 2 | 47.49, -7.29; 62.17, 3.21 | rivet, upper leg cover |
| F, K | 2, 3 | opening, 12.4 x 21.0 | 1 | 51.53, 0.6 | does not apply |
| G | 3 | round, 1.8; countersunk to 3.2 on the outside | 4 | 64.33, 29.2; 71.2, 36.32; 71.45, 22.34; 78.32, 29.46 | horn |
| H | 3 | round, 7.7 | 1 | 71.33, 29.33 | does not apply |
| J | 3 | round, 3.2 | 2 | 47.5, -7.29; 62.17, 3.21 | rivet, upper leg cover |
<!-- END GENERATED -->

### Upper leg cover

The cover stiffens the frame and closes it above and outside. It is bent once by 63.7 degrees (inside radius 0.5 mm) and has four tabs, bent by 90 degrees, that lie inside the walls of the frame. The two windows let you see the cables.

**The cover must be as wide outside as the frame is inside,** 38.1 mm as drawn. If you widen the frame for your horns, move the tabs of the cover outward by the same amount on each side. A cover left at 38.1 mm in a frame of 40.5 mm has 1.2 mm of air under each rivet, and the rivets then bend the walls of the frame inward, against the horns.

Four [push rivets](frame-screws-and-fits.md#screws-from-sheet-to-sheet) hold it. Each has a domed head of about 6 mm and spreads in a hole of 3.2 mm through 3.0 mm of metal. In the maker's pictures the rivets are the four large black dots on each upper leg.
Screws with nuts serve as well if they clear the servo.

![Upper leg cover: flat faces and cross-sections with lettered holes](../images/frame-and-legs/upper-leg-cover.svg)

The holes B to E are for the four rivets; A are the windows.

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:upper-leg-cover notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | opening, 7.6 x 17.0 | 2 | 31.44, 8.43; 31.46, -6.92 | does not apply |
| B, D | 3, 5 | round, 3.2 | 1 | 62.16, 3.21 | rivet, upper leg frame |
| C, E | 4, 6 | round, 3.2 | 1 | 47.49, -7.29 | rivet, upper leg frame |
<!-- END GENERATED -->

How this is known: all three parts worked out from the robot model (`body/femur_LF.STL`); the rivets are drawn there as bodies of their own and were also looked at in the maker's pictures.

## Lower leg

The lower leg hangs in the fork of the upper leg frame by the horns of the knee servo. It is that servo in its bracket, the shin below, and the foot at the end.

### Knee servo bracket

The bracket wraps the knee servo and gives the shin something to be screwed to. It is a channel with two slanted edges, 32.3 mm wide inside (inside radius 0.75 mm), and its two walls are alike.
Large cut-outs in both walls let the raised middle of the servo's housing through. Eight self-tapping screws hold the servo, four on each side, on the servo's own pattern of 20.5 x 24.5 mm. The two in the holes `G`, in front and far from the shaft, are [M2 x 28](frame-screws-and-fits.md#screws-into-servo-housings), the others M2 x 4 (inferred).

![Knee servo bracket: flat faces and cross-sections with lettered holes](../images/frame-and-legs/knee-bracket.svg)

The holes C, D, G and H take the servo; A, E and I take the shin.

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:knee-bracket notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A, E | 1, 2 | round, 3.2 | 2 | 46.04, -8.1; 46.04, 5.03 | shin |
| B, F | 1, 2 | slot, 4.0 wide, 14.7 long, upright in the drawing | 1 | 39.44, -2.11 | does not apply |
| C, G | 1, 2 | round, 2.4 | 2 | 32.75, +/-10.25 | HX-35H housing |
| D, H | 1, 2 | round, 2.2 | 2 | 8.3, +/-10.25 | HX-35H housing |
| I | 3 | round, 3.2 | 1 | 33.42, 0.97 | shin |
| J | 3 | slot, 2.7 wide, 13.0 long, upright in the drawing | 2 | 18.81, 0.98; 24.3, 0.98 | does not apply |
<!-- END GENERATED -->

### Shin

The shin is the long part between knee and foot. It is a channel with the same slanted edges as the bracket, 28.9 mm wide inside and 31.9 mm outside (inside radius 1.0 mm), so it slides into the bracket. Its two walls are alike. The channel is closed on the outside of the leg, where its back wall is, and open toward the body and at its lower end.

Five holes of 2.5 mm, two in each wall and one in the back, meet holes of 3.2 mm in the bracket. They take M3 screws from outside, with the thread most likely in the shin (inferred). The arrows, the slot and the windows carry nothing.

![Shin: flat faces and cross-sections with lettered holes](../images/frame-and-legs/shin.svg)

The holes C, H and M meet the bracket; D and I meet the foot saddle.

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:shin notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | slot, 3.3 wide, 33.4 long, across in the drawing | 1 | 86.92, 0.97 | does not apply |
| B | 1 | opening, 8.6 x 13.2 | 2 | 48.2, 0.97; 58.99, 0.97 | does not apply |
| C | 1 | round, 2.5 | 1 | 33.42, 0.97 | knee servo bracket |
| D, I | 2, 3 | round, 3.2 | 2 | 105.69, -9.8; 110.69, -9.76 | foot saddle |
| E, J | 2, 3 | opening, 6.0 x 14.6 | 1 | 91.12, -8.81 | does not apply |
| F, K | 2, 3 | opening, 6.8 x 11.3 | 1 | 78.36, -8.17 | does not apply |
| G, L | 2, 3 | opening, 5.4 x 13.2 | 1 | 52.9, -4.03 | does not apply |
| H, M | 2, 3 | round, 2.5 | 2 | 46.03, -8.11; 46.03, 5.03 | knee servo bracket |
<!-- END GENERATED -->

### Foot saddle

The foot saddle closes the open end of the shin and carries the foot. It is a U (inside radius 0.5 mm), held by two screws on each side.
Its holes of 2.6 mm meet the shin's holes of 3.2 mm within 0.1 mm. So M3 screws go in from outside and find their thread in the saddle (inferred from the two sizes). The two screws of a side sit close together, so [their heads must be small](frame-screws-and-fits.md#screws-from-sheet-to-sheet).

Inside, the saddle is 25.5 mm wide between its walls and 10.5 mm deep, or 10.2 mm near the rounded corners of the walls. Its rear wall touches the shin, and between its front wall and the shin are 0.42 mm of air.

![Foot saddle: flat faces and cross-sections with lettered holes](../images/frame-and-legs/foot-saddle.svg)

The face that carries the foot has no even width across the leg. It is 18.0 mm wide in a round part around the hole, 15.0 mm on both sides of that and 7.0 mm at the bends.

The single hole A, 3.6 mm wide, lies in the middle of this face. From the middle of the hole to the inside of the shin's back wall are 9.45 mm. On the examined robot the foot is stuck on and not screwed (reported by its owner), so what the hole is for is not known.

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:foot-saddle notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | round, 3.6 | 1 | -9.73, 1.19 | does not apply |
| B, C | 2, 3 | round, 2.6 | 2 | 105.69, -9.73; 110.69, -9.73 | shin |
<!-- END GENERATED -->

### Foot dome

The foot is what touches the floor, and its height is part of the 124.6 mm from the knee axis to the tip. It is half a ball, 18.0 mm in diameter and 9.0 mm high, on the outside of the foot saddle.
The middle of its flat back lies at x = 115.19 in the frame of the lower leg. The model draws this face slightly turned, so its edges lie at 115.13 and 115.25. Its tip lies at x = 124.19, y = -9.73 on a left leg and y = 9.73 on a right one.

In the maker's pictures the foot is black and dull like rubber, but the material is not named anywhere. In the model it is one piece without a hole or a screw.
On the examined robot it is a self-adhesive dome that sticks to the saddle (reported by its owner; not photographed yet). So a stick-on bumper foot of the same size can replace it. A half ball of rubber with an M3 screw molded into its back would also fit the hole of 3.6 mm (a proposal, not the original).

How this is known: bracket, shin, saddle and foot worked out from the robot model (`body/tibla_LF.STL`); none of these sizes was measured on a robot; the look of the foot from the maker's pictures; that the foot is stuck on was reported by the owner of the examined robot.

## Check your copy

These checks find a wrong part before it is screwed into a leg. The widths hold for the horns of the model; if yours are thicker, put your own width in the first two rows.

| Measure | Expected (mm) |
|---|---|
| inside width of the upright fork of the hip bracket | 40.5 as drawn, or the width you measured over your horns |
| inside width of its level fork and of the upper leg frame | 38.1 as drawn, or your width over the horns |
| outside width of the upper leg cover over its tabs | the same as the inside width of your upper leg frame |
| inside width of the knee bracket | 32.3 |
| outside width of the shin | 31.9 |
| hip axis to upper leg axis | 45.0 |
| upper leg axis to knee axis | 77.1 |
| knee axis to foot tip, straight | 124.6 |

Lay the parts of one joint over each other on paper before you drill, each at the coordinates of its list. The holes of saddle and frame, cover and frame, and bracket and shin must meet within 0.05 mm, those of foot saddle and shin within 0.1 mm.
Tolerances and the tests of the assembled leg are under [check your copy](frame-and-legs.md#check-your-copy) of the whole frame.

How this is known: worked out from the robot model. No built part has been checked against these figures.

## What to copy and what not

The programs that move the robot reckon with the shape of the leg, so some measures are fixed. Copy these:

- the three distances between the axes in the table above, with the height of the foot in the last one;
- the horn patterns in line with the housings, so that the housings stand level and upright at count 500;
- the toothed shafts of the upper leg and knee servos toward the front of the robot.

Do not copy these without a check, because the drawing does not suit the parts you can buy:

- the fork widths of hip bracket and upper leg frame, which depend on your horns;
- the holes of 1.8 mm in the upper leg frame, if you use M2 screws;
- the cones of the hip bracket, which are too small for an M2 flat head.

Outlines and windows may differ.

How this is known: each point is explained in the section of its part.

## Limits of these drawings

The worst limit is that no real part stands behind the drawings. Three things follow for your copy:

- **They come from one computer model.** The model is flat triangles, so every place is good to about 0.05 mm, but a real plate may be another version. [What the pictures of the real robot confirm](frame-and-legs.md#how-far-the-model-can-be-trusted) is listed on the main page.
- **Threads cannot be seen.** A hole is drawn as a plain cylinder. Whether its thread is cut into the sheet or sits in a pressed nut is not known.
- **Some bends are drawn sharp.** Their cross-section shows a short slanted step instead of an arc. Use the inside radius in the [table of faces and bends](frame-faces-and-blanks.md#faces-bends-and-blanks), which also tells on which side of each face the metal lies.

How this is known: worked out with a program from the shapes in the maker's robot model ([Hiwonder's code](../overview/references.md#maker-code), folder
`src/simulations/rospider_description/meshes`, files `body/coxa_LF.STL, femur_LF.STL and tibla_LF.STL`).
The same parts were found in the files of the other five legs. That they are symmetrical follows from the hole lists of both walls, which agree within 0.05 mm.
Rivets, screw heads and foot were looked at in the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) pages 10, 20 and 26.

**Next:** [arm and gripper parts](frame-arm-parts.md), the last of the drawings, then [faces, bends and flat blanks](frame-faces-and-blanks.md) before you cut. How a leg part meets its servo is under [put the horn on](servo-setup.md#put-the-horn-on).

## Open questions

These gaps change screws, fork widths and finish, not the outline of the parts.

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **Lower leg:** the foot from the side and from behind, beside a ruler, and what holds it in the saddle.
- TODO(teardown-measure): **Upper leg:** the rivets: diameter of the head, length, and whether they come out without damage.
- TODO(teardown-measure): **Hip:** the inside width of both forks and the thickness of the sheet with a caliper.
- TODO(teardown-photo): **Lower leg:** whether the five holes between knee bracket and shin have a thread, and in which part.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/simulations/rospider_description/meshes/body/coxa_LF.STL
  - src/simulations/rospider_description/meshes/body/femur_LF.STL
  - src/simulations/rospider_description/meshes/body/tibla_LF.STL
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): pages 10, 20 and 26

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
