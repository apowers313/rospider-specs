<!--
title: Frame and legs
description: "How to make body, legs, arm and gripper again -- parts list, joint tree with every fixed place, room for battery and boards, what is screwed to what, order of assembly, measures to check."
part: rebuild
status: draft
order: 6
group: Hardware
-->
# Frame and legs

The frame holds the servos, the boards, the battery, the lidar and the camera of the robot together, and it decides where every joint axis lies. You make its plates and brackets from aluminum sheet. You buy the servos with their horns (the discs on their shafts), one ball bearing, rivets and screws. The frame must fit the housings of these servos, because they are part of the structure. It must also fit the robot's programs, because these reckon with fixed distances between the axes. Remember one thing: if such a distance is wrong, a foot or the gripper goes to the wrong place. Outlines and windows of the plates may differ.

This page and its pages of drawings rest on the maker's published robot model, a description of the robot's parts and joints for simulation. Its shapes hold each plate, servo, horn and bearing as a body of its own, and a program measured them there. Nobody has opened a robot or built a frame from these pages, so screws, finish and the exact version of each plate are open. What this page suggests in such a place is marked "(proposal)".

Read first: [mechanical](../hardware/mechanical.md#how-a-foot-gets-to-its-place), for what each joint does.

HAZARD: A leg or the arm can move with full force as soon as its servo has power. Fit horns and brackets with the robot on a stand, one servo at a time, as [servo set-up](servo-setup.md) says.

The drawing shows the body from above, with the front up. Each circle is the axis of a joint with the number of the servo that turns it, and the large parts are outlined at their places.

![The body from above with hip axes, servo numbers, turntable, lidar, battery and top plate](../images/frame-and-legs/body-from-above.svg)

## How the load travels

Follow the weight of the robot from the floor upward. It enters at the foot, goes through the shin into the knee bracket, and the bracket holds the housing of the knee servo. That servo has two horns, one on its toothed shaft and one on a plain shaft behind. Both sit in the fork of the upper leg frame, so the servo is held on both sides and needs no other bearing.

The upper leg frame hands the load through a small bent part, the saddle, to the housing of the upper leg servo. The horns of this servo sit in the level fork of the hip bracket. The upright fork of the hip bracket grips the hip servo from above and below. The housing of the hip servo, at last, is screwed between the two plates of the body: the bottom plate and, above it, the deck.

The deck carries everything else. Over its front half stands the arm tower, with a turntable on top that servo 19 turns. The boards stand behind the tower, under a top plate that rests on the tower and on a back wall. The arm rises from the turntable and is built like a leg: a fork, called a yoke, sits on the horns of one servo and carries the box that holds the next. The camera is fixed to the last yoke, and the gripper hangs on the servo in it.

This has three consequences:

- **No joint of legs or arm has a bearing of its own.** The shafts of the servos carry everything. The one exception is the turntable, where a thin ball bearing carries the arm and servo 19 only turns it.
- **A servo housing is part of the frame.** Without its servo a leg falls into loose brackets, and the body's two plates are held apart by panels only.
- **The holes around the horns set the zero of each joint.** The pattern lies in line with the servo's housing at count 500. A count is the servo's unit of position, and 500 is the middle of its range.

How this is known: worked out from the shapes in the maker's robot model ([Hiwonder's code](../overview/references.md#maker-code), folder `src/simulations/rospider_description/meshes`).

## What you need

The frame takes 33 kinds of sheet part, 74 pieces in all, plus the links of the gripper. The table says what to buy for them. Servos, horns and everything else of the robot are in the [bill of materials](bill-of-materials.md).

| What | How much | What for |
|---|---|---|
| Aluminum sheet 1.5 mm, bendable | about 0.3 square meters with waste | most plates and brackets |
| Aluminum sheet 1.0 mm | about 0.02 square meters | the shoulder sleeve and the covers of the arm boxes |
| Plate 2.0 mm | about 0.01 square meters | clamp ring, upper turntable disc, camera bracket, wrist bracket |
| Plate 3.0 mm | about 0.01 square meters | links of the gripper; the material is not known |
| Thin ball bearing 45 x 55 x 6 mm | 1 | the [turntable](frame-body-parts.md#turntable) |
| Push rivets for holes of 3.2 mm and 3.0 mm of metal, head about 6 mm, at most 7 mm long below it | 24 | upper leg covers |
| Half balls of rubber, 18 mm in diameter | 6 | [feet](frame-leg-parts.md#foot-dome) |
| Screws | listed joint by joint | see [what is screwed to what](#what-is-screwed-to-what) |

**Buy the horns before you bend the leg forks.** The forks of the upper leg frame and the level fork of the hip bracket are drawn 38.1 mm wide, for flat horns that no shop package was found to hold. The horns that come with an HX-35H are thicker, so for them these forks must be wider. [Servo set-up](servo-setup.md#what-you-need) tells what to measure.

The parts are made for laser cutting and a bending press. Most inside radii are 0.5 or 0.75 mm, that is less than the thickness of the sheet; shin, tower feet, box covers and two gripper parts have 1.0 to 1.5 mm. [Faces, bends and flat blanks](frame-faces-and-blanks.md) lists them all. A gentler radius moves the hole patterns, so if yours differs, work out the flat length anew.

The maker's product page says anodized aluminum alloy and does not name the alloy. AlMg3 (5052 or 5754) bends to the radii of the drawings without cracks (proposal). As for the color, the maker's photograph of the underside shows a dark gray, matte finish, but its drawings show silver and gray.

How this is known: kinds, numbers and thicknesses from the shapes in the maker's robot model; the areas are estimated from the drawings; the alloy and finish from the maker's product page, photograph and drawings.

## The parts and their drawings

With the sheet at hand you need the shape of each part. Every part has a drawing that holds its exact shape, and a list of its holes. They are on three pages: [body](frame-body-parts.md), [legs](frame-leg-parts.md), [arm and gripper](frame-arm-parts.md). A fourth, [faces, bends and flat blanks](frame-faces-and-blanks.md), tells for each face on which side the metal lies, and gives bend radii and blank sizes. A fifth, [corrections, screws and pivots](frame-screws-and-fits.md), lists what to change in the drawings before you cut.

### Read the drawings

A drawing shows one bent part. It has one panel for each flat face, and one or two cuts through the part that show the bends. These rules turn it into metal:

1. **A panel is a map, not a view.** The line under its title says which coordinate points right and which up. All numbers are millimeters in the frame (coordinate system) of the link the part belongs to. So a hole at the same coordinates in two parts of one link is the same place.
2. **The title names the plane.** "z = 33.50" is the plane of the drawn side of the sheet; the other side is one thickness further. In which direction, the [table of faces](frame-faces-and-blanks.md#faces-bends-and-blanks) says.
3. **A slanted face** names its two directions as vectors. A point of the panel at right a and up b lies at a times the first vector plus b times the second plus the distance times the face's normal, the vector at a right angle to both. Normal and distance stand in the same table, not in the drawing.
4. **The file is an exact copy of the model, faults included.** So make the [changes](frame-screws-and-fits.md#what-to-change-before-you-cut) first. Each SVG file holds the outline as path data in millimeters inside a scaled group. Copy the text of a `path` into your drawing program, or convert the file with the scale of its group taken out, and you have the outline to 0.01 mm.
5. **The blue numbers** are the outer limits of a face, **the red letters** the groups of holes in the list below the drawing. Red dash-dot lines are the axes of the frame.
6. **A flat blank**, the sheet before it is bent, is not drawn. [Work it out](frame-faces-and-blanks.md#work-out-a-flat-blank) from the faces and the bend radii with the bend allowance of your own machine; the table of faces gives its outer size as a check.
7. **Openings that are not round** are cut from the drawing, not from the list, because the list gives only the middle of the smallest rectangle around them.

A link is a rigid piece of the robot between two joints. The frames of the links are the ones of the [joint tree](#the-joint-tree). For the leg parts the left front leg is drawn.

### How far the model can be trusted

The drawings are only as good as the model behind them. The maker's assembly pictures and photographs show a robot that agrees with its shapes wherever both can be compared:

- on the body, the battery cover with its flaps, slots and two screws, the panels between the hips, the rear panel with six holes and a slot, and the six slots of the back wall
- on the legs, the hip brackets, the windows and rivets of the upper legs, and the arrows in the shins
- on the arm, the two arm boxes with their forks, and the links of the gripper

At four places they differ, or the model is silent. All four concern the boards and what covers them, so there go by the pictures and not by the drawings ([what the pictures show](#room-for-battery-boards-and-cables)):

| Place | Pictures | Model |
|---|---|---|
| Middle of the top plate | one large rounded window | two slots |
| Deck, under the control board | four short standoffs | no holes for them |
| Between deck and top plate | control board, black plate, computer, expansion board | nothing |
| On the top plate | the voice device of the kit | the six-microphone array of the Ultimate kit |

How this is known: looked at in the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) pages 9, 10, 20, 26, 34 and 36 and in the [installation guide](../overview/references.md#maker-control-board-installation-guide) page 3. The examined robot itself was not compared.

## The joint tree

The parts are right when the joints between them lie at the right places. The joint tree states these places: it is the list of all links and of the joints between them, from the body outward. A program needs it to work out where a foot or the camera is.

The drawing shows the left front leg twice with all three servos at 500: the walking program takes this for a level upper leg and an upright lower leg, while in the robot model the knee hangs lower, so the foot ends 30 mm lower. **Build the leg on the right,** the one of the model, for the [reasons that speak for it](../hardware/mechanical.md#why-the-model-is-most-likely-right).

![One leg from the side with all angles at zero, in the walking program and in the robot model: joint names, link lengths, directions of positive angle](../images/mechanical/leg-from-the-side.svg)

The names in it return on this page: `coxa` is the hip, `femur` the upper leg and `tibla` the lower leg, spelled this way by the maker. `LF` is left front, `RM` right middle, and so on. The next drawing shows the arm straight up, as it stands with servos 19 to 23 at 500: the lengths that the arm calculation uses are on the left, those of the robot model on the right, and the red arrows show which way each joint turns when its angle grows. For the metal the right side counts.

![The arm from the side, straight up at angle zero, with its five joints, link lengths, camera and gripper](../images/mechanical/arm-from-the-side.svg)

The whole tree has 51 links and 50 joints: 18 joints of the legs, 5 of the arm, 6 of the gripper's linkage, and 21 that never move. The moving ones, with place, rotation, axis and limits, are on [mechanical](../hardware/mechanical.md#legs). So are seven of the fixed ones, the six [feet](../hardware/mechanical.md#joints-of-the-legs) and the point [`end_effector_link`](../hardware/mechanical.md#joints-of-the-gripper) between the jaws.

The other 14 fixed joints are here, all from the maker's code. All places are counted from `base_link`, a point on the center line of the body at the height of the bottom plate's underside, or from the link named as parent. The rows `leg_center_` matter most, because they are the six hip axes.

<!-- BEGIN GENERATED table file=data/hardware/joints.yaml columns=joint,parent_link,child_link,position_mm,rotation_rad,mass_model_g where=group:fixed -->
| Joint | Parent link | Child link | Position x, y, z (mm) | Rotation r, p, y (rad) | Mass, model (g) |
|---|---|---|---|---|---|
| base_joint | base_footprint | base_link | 0, 0, 116.091 | 0, 0, 0 | 427.11 |
| leg_center_LF_joint | base_link | leg_center_LF | 104.63, 50.629, 16.552 | 0, 0, 0 | 70.7 |
| leg_center_LM_joint | base_link | leg_center_LM | 11.327, 73.537, 16.552 | 0, -0.0011, 0.0007 | 70.7 |
| leg_center_LR_joint | base_link | leg_center_LR | -82.126, 50.982, 16.552 | 0, -0.0011, 0.0007 | 70.7 |
| leg_center_RF_joint | base_link | leg_center_RF | 104.63, -50.623, 16.552 | 0, 0, 0 | 70.7 |
| leg_center_RM_joint | base_link | leg_center_RM | 11.327, -73.531, 16.552 | 0, -0.0011, -0.0007 | 70.7 |
| leg_center_RR_joint | base_link | leg_center_RR | -82.126, -50.977, 16.552 | 0, -0.0011, -0.0007 | 70.7 |
| lidar_link_joint | base_link | lidar_link | 101.63, 0.221, 35.152 | 0, -0.0011, 0.0007 | 38.56 |
| lidar_frame_joint | lidar_link | lidar_frame | 0, 0, 0 | 0, 0, 0 | does not apply |
| imu_joint | base_link | imu_link | 4.842, 11.168, -5.74 | 0, 0, -1.5708 | 9.01 |
| camera_connect_joint | link4 | camera_connect_link | -41.706, 0, 44.848 | 0, 0, -1.5708 | 2.9 |
| depth_cam_joint | camera_connect_link | depth_cam_link | 0, 0, 14.475 | 3.1416, -1.5708, -1.5708 | 15.43 |
| depth_cam_joint_sim | depth_cam_link | depth_cam_frame | 0, 0, 0 | -1.5708, 0, -1.5708 | does not apply |
| gripper_joint | link5 | gripper_link | -0.052, 0, 3.5 | 0, 0, 0 | 17.5 |

- **base_joint:** The mass is that of base_link: the volume of the drawn body with its servos, in grams per cubic centimeter 1.00. base_footprint itself has neither shape nor mass.
- **lidar_frame_joint:** lidar_frame and lidar_link are the same place, at the underside of the lidar.
- **imu_joint:** The place is not that of the real sensor: it lies below the body. The plate drawn with it is shifted by hand by 30, 30 and 20 mm. The rotation is right: x to the right of the robot, y to the front.
- **camera_connect_joint:** camera_connect_link is the camera bracket; its origin lies midway between the two camera holes, on the face toward the shoulder.
- **depth_cam_joint:** By this figure the bracket, 2.0 mm thick, would stand 1.7 mm deep in the camera's back. So the real camera most likely sits about 1.7 mm farther from the bracket than drawn (inferred from the two shapes).
- **depth_cam_joint_sim:** The same point, turned to the picture convention: z ahead, x right, y down. No program on the robot uses this frame.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

Two rows describe the model and not the metal. Do not place the motion sensor by `imu_joint`: the real chip lies near x -8.5, y 0 and z 43 mm, by its [place on the control board](control-board-nets-and-parts.md#places-of-chips-and-small-parts) and that board's place on the deck (inferred, within 2 mm, in height within 4). And expect the camera a little farther from its bracket than `depth_cam_joint` says (inferred). The masses are not weights either; use those under [masses](#masses).

### From an angle to a place

To compute with the tree, go from joint to joint. The place of a joint is given along the axes of its parent link. Its rotation is roll r, pitch p and yaw y about the fixed axes x, y and z of the parent, so the rotation matrix is

`R = Rz(y) * Ry(p) * Rx(r)`

and a point `c` of the child link lies at `position + R * A * c` in the parent, where `A` is the turn by the joint's angle about its own axis. For fixed joints `A` is left out. For servos the angle is `s * (count - 500) * 0.0041888` rad; the sign `s` of each servo is on [servos](../hardware/servos.md#position-units).

[Check your copy](#check-your-copy) has points to test your program with. How the model file is written again is on [robot description](robot-description.md).

### Small offsets that look odd

Some numbers of the tree look like mistakes. Copy them into the robot description all the same, so that programs find the same frames as on the original. Metal is another matter, because brackets can only sit on the shafts. Four offsets need this care:

- **The sideways place of the knee joint** differs by 0.6 to 4.1 mm from leg to leg. It only says where on the knee axis the drawing program put its origin. On all six legs the middle of the knee bracket is 1.2 mm behind the middle of the upper leg frame, on the side away from the toothed shaft. The two rear legs hold one more shift: there the model draws upper and lower leg 1.4 mm farther to the rear in the hip bracket. In metal your horns decide [where the leg sits](frame-screws-and-fits.md#which-wall-moves).
- **The upper arm joints** step to the left by about 1 mm each. That one is real in the drawings, because the two horns of an HX-12H stand unequally far from the middle of its housing.
- **The axis of `joint5`** lies 2.0 mm to the left of the shaft of servo 23 as drawn, and the last links are tilted by 0.83 degrees. A horn can only sit on its shaft, so the real wrist axis is at y 0.8 in `link4`, not 2.8 (inferred). So cut the wrist yoke as drawn: its four holes for servo 23 lie around y 0.65 and its slots for the camera at y 0.66, and nothing is shifted. Leave 2.776 in the robot description. The tool point of the model is then 2 mm beside the real one, most likely as on the original.
- **The wrist yoke, servo 23 and the gripper** are drawn tilted forward by 1.65 degrees against the forearm at angle 0 of `joint4`: 0.83 by the frame of `link4` and 0.83 more inside it. The camera is tilted by the first 0.83 only. The holes for the horn are not tilted against the yoke, so this is only the pose in which the arm was drawn. Build the yoke straight.

How this is known: joints from the files under `src/simulations/rospider_description/urdf` of [Hiwonder's code](../overview/references.md#maker-code), the same as the model the examined robot publishes; the reasons for the offsets worked out from the shapes.

### Which limits hold

How far a joint may turn is not one number. Three sets of joint limits exist, and each binds another program. A rebuilt robot needs all three, because the programs expect them:

| Limits | Who applies them | What happens beyond |
|---|---|---|
| in the [servos themselves](../hardware/servos.md#limits-stored-in-each-servo), as counts | each servo | the servo stops at its limit |
| in the motion code, 2.094 rad each way for legs | the [walking program](walking-program.md) | an error, no motion |
| in the robot model | the robot description, and motion planning for the arm | the planner finds no path; the walking program does not look at them |

For the hip of the right middle and right rear leg the model has the limits of a left leg, -1.0 to 1.5 rad. The mirror image, -1.5 to 1.0 rad as on the right front leg, is what the shape of the robot asks for (inferred). **For a rebuild take the model's values,** so that the description equals the original; no program that moves the legs reads them. Change to the mirrored ones only if a program of your own plans leg motions with the model.

Limits of effort and speed stand in the model too, but they are round numbers without meaning: 1 N m and 1 rad/s for the legs, 1000 N m and 10 rad/s for arm and gripper. Friction and damping are not given.

How this is known: the maker's code, both the robot model and the motion programs. The limits in the servos were measured on the examined robot.

## Where each servo sits

The axes of the tree become real in the shafts of the servos. All brackets are built around the servo housings, so check these measures on the servos you bought before you cut metal. The robot has three models: HX-35H in the legs, the hips and the shoulder, one HTS-20H under the turntable, and four HX-12H in the arm and gripper. The measures are given from the axis of the shaft, looking along the long side of the housing. "Near" is the end at which the shaft sits.

| Measure (mm) | HX-35H | HTS-20H | HX-12H |
|---|---|---|---|
| Housing in the plane across the shaft | 45.2 x 24.7 | 40.0 x 20.0 | 35.0 x 26.0 |
| Shaft axis from the near short end | 10.1 | 10.0 | 9.0 |
| Shaft axis from both long sides | 12.35 | 10.0 | 13.0 |
| Fixing holes, from the axis toward the far end | 8.3 and 32.8 | -14.8 and 34.8, in the ears | 6.7 and 20.0 |
| The same holes, from the axis to both sides | 10.25; the far pair on the toothed side 10.0 | 5.0 | 11.5 |
| Housing along the shaft | 35.7 over all steps | 41.5 with its ears | 27.2 |
| Between the two faces that hold the holes, along the shaft | 32.0 | one face only | 23.7 |

Take the HX-35H as an example. In the frame of an upper or lower leg the x axis runs from the shaft along the housing. So the four holes lie at x 8.3 and 32.8, y -10.25 and 10.25, and the housing reaches from x -10.1 to 35.1. Two of its eight holes are [made for a longer screw](frame-screws-and-fits.md#screws-into-servo-housings).

The HTS-20H is held in another way. It has two ears, 54.4 mm from end to end and 5.3 mm thick, with four open slots of 4.5 mm. Its housing hangs down through the opening of the deck, and the underside of its ears lies 19.9 mm above the deck. The model draws nothing between them, but the maker's pictures show brass standoffs there, over the four holes of 4.3 mm. A copy needs them [0.3 mm shorter](frame-body-parts.md#turntable) than the drawn gap.

The next table says which way round each housing sits, with the servo at count 500, the legs straight out and the arm straight up. Get the side of the toothed shaft right, because the programs' directions depend on it.

| Servo | Housing in | Its long side points | Shaft with teeth faces |
|---|---|---|---|
| 5, 6, 11, 12, 17, 18 (hips) | body, between the plates | from the hip axis toward the middle of the body, in line with the leg | down |
| 3, 4, 9, 10, 15, 16 (upper legs) | upper leg | outward, level | the front of the robot |
| 1, 2, 7, 8, 13, 14 (knees) | lower leg | down, upright | the front of the robot |
| 19 (turntable) | body, on the deck | to the rear, level | up |
| 20 | shoulder | down | the robot's right |
| 21, 22 | first and second arm box | down | the robot's right |
| 23 | wrist yoke | away from the camera | up, along the arm |
| 24 | gripper servo bracket | to the robot's right | the camera's side |

The two cable sockets of an HX-35H are on the side opposite to the toothed shaft. So in the legs they face the rear of the robot, and at the hips they face up, under the deck, where you no longer reach them once the body is closed. Horns, their hole circles and thickness are on [servo set-up](servo-setup.md#what-you-need).

The first two tables do not say how far along its shaft each housing sits. This one does: it gives the two faces that hold the fixing holes, in the frame of the link and in millimeters. For the legs it shows the left front one; the [other legs](frame-leg-parts.md#on-the-other-five-legs) follow by the shifts there.

| Servo | Frame, axis | Face on the toothed side | Face on the other side |
|---|---|---|---|
| hips | `base_link`, z | 1.50 | 33.50 |
| upper leg | `femur_LF`, z | -15.55 | 16.45 |
| knee | `tibla_LF`, z | -14.86 | 17.14 |
| 19 | `base_link`, z | 54.9, the underside of its ears; 54.6 on posts of 19.6 mm | does not apply |
| 20 | `link1`, y | -16.00 | 16.00 |
| 21 | `link2`, y | -12.27 | 11.38 |
| 22 | `link3`, y | -11.14 | 12.51 |
| 23 | `link4`, z of the drawing | 47.01 | 23.41 |
| 24 | `gripper_link`, x of the drawing | 2.72 | 26.32 |

Compare these places with the sheet around the housing. In the saddle the housing lies against the front wall, with 0.4 mm of air behind. In the knee bracket it lies against the rear wall, with 0.3 mm in front. The screws pull this small gap shut.

How this is known: measured on the housings in the maker's robot model and compared with its [3-D models of the servos](../hardware/servos.md#models). Which model sits where is inferred from the same shapes.

## Room for battery, boards and cables

Between and above the servos the body must leave room for the electric parts. The battery and cables lie below the deck, and the boards stand above it. The table gives the limits of each space in `base_link`, in millimeters; what goes in must fit between them.

| Space | x | y | z | What is in it |
|---|---|---|---|---|
| Battery bay, between the flaps of the cover | -1.3 to 69.7 | -31.5 to 31.5 | 0 to 27, where servo 19 hangs down | the pack, drawn as 70 x 57 x 19 mm |
| Under the rear of the deck | -95 to -5 | -38 to 38, less the hip servos | 1.5 to 33.5 | cables; in the model a flat box of 43 x 99 x 17 mm behind the battery |
| Between deck and top plate | -94 to 14 | -42 to 42, open at both sides | 35.0 to 92.7 | control board, computer, expansion board |
| Between the sides of the arm tower | 29 to 122 | -33 to 33 | 35.0 to 75.1 | servo 19; the lidar in front |

### The stack of boards

In the third space everything stands one above the other. From below, as the maker's pictures show it:

1. The **control board** stands on four short standoffs on the deck. It reaches forward under the end of the arm tower, so that its battery terminal and servo sockets stay free.
2. A **black plate** with two windows, about 94 x 76 mm, stands on four long brass standoffs. The front two of them pass through the hole and the cut-out of the control board.
3. The **computer** stands on four short standoffs on that plate.
4. The **expansion board** sits on the computer's 40-pin header.
5. An **antenna plate** stands on two more standoffs.

The total binds you: 57.7 mm for control board with plugs, plate, computer with heat sink and expansion board. The single heights were read off one picture only: about 6 mm under the control board, 18 mm under the black plate, 8 mm under the computer, each within 3 mm. So lay your own boards out before you order standoffs. Which holes carry what, and all places on the black plate, are under [two plates that the model lacks](frame-body-parts.md#two-plates-that-the-model-lacks).

### What must stay in reach

When the body is closed you still have to plug, switch and see. Keep these openings free; the sides are those of the robot:

| Side | What must be reached |
|---|---|
| right | power switch, charger jack and battery terminal of the control board; all sockets of the computer |
| left | both USB-C sockets of the control board and its servo sockets |
| ahead of the computer, under the arm tower's bent end | the 40-pin header with the expansion board |
| below | the battery through its cover |
| front | the display's window; the lidar over the front 240 degrees, between z 55 and 68 |

How this is known: the limits worked out from the robot model; order of the stack, sizes and sides from the pictures in the [installation guide](../overview/references.md#maker-control-board-installation-guide) pages 3 to 5 and the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) pages 9 to 11, 26 and 32. The size of the black plate is estimated from a picture whose scale was taken from the deck, within 3 mm. Places on the control board are on [its circuit page](control-board-circuit.md#outline-holes-and-places).

## What is screwed to what

Now the parts can be joined. The tables below list every joint between two parts, from the body outward, with the drawn hole in each. "3.0 on 2.3" means a hole of 3.0 mm in the part named first over one of 2.3 mm in the second.

The maker names screws for a few joints only; these are in bold. In the other rows the last column holds a proposal where the holes suggest one. Three rules hold for all rows:

- **Mind the length.** A screw that is too long can reach the gears of a servo. [Corrections, screws and pivots](frame-screws-and-fits.md) gives the depth of every housing hole, the room behind every horn, and a length for each joint.
- **Where both holes are as wide as the screw** (3.2 and 3.2, 3.0 and 3.0), something else must hold the thread. What it is on the original is not known. For a copy, press a nut into the part that the screw reaches last, or tap that part from a smaller hole: 2.5 mm for M3 (proposal). With M3 x 6 and two sheets of 1.5 mm, 3 mm of thread stand out for a nut.
- **Every horn is also held by a screw in its middle.** The forks have a hole of 7.7 to 7.9 mm there, so that you can loosen it with the bracket in place.

### Body, arm tower and turntable

Most screws here hold the hip servos, because their housings join the bottom plate to the deck. From the row "arm tower sides" on come the tower, which stands on the deck, and the turntable in it. One pair of the tower's holes is drawn wrong, as its second row says. The numbers are for one robot.

| Joint | Screws | Holes (mm) | Screw |
|---|---|---|---|
| hip servo to bottom plate | 24 | plate 2.0 and 2.2, housing 1.6 and 2.2 | self-tapping: 12 M2 x 4 near the shaft, 12 M2 x 28 [in the far pairs](frame-screws-and-fits.md#screws-into-servo-housings) (inferred) |
| hip servo to deck | 24 | plate 2.0 and 2.2, housing 1.6 | self-tapping M2 x 4, as the servo's page shows (inferred) |
| six panels to both plates | 24 | tab 3.2 (rear panel 2.6), plate 2.6, 3.0 or 3.2 | M3 with a nut in the tab, [plates drilled 3.2](frame-screws-and-fits.md#what-to-change-before-you-cut) (proposal) |
| battery cover to bottom plate | 2 | 3.2 and 3.2 | two screws, size not named by the maker |
| back wall to deck | 2 | 3.2 and 3.2 | M3 (proposal) |
| **top plate** to back wall and arm tower | 4 | 3.2 and 3.2 | **black M3 x 6** (the maker) |
| lidar to deck | 2 | plate 2.0 | [see there](lidar-and-camera-integration.md#fasten-the-lidar) |
| display and window to front panel | 2 | 4.1 | [see there](small-devices-integration.md#place-and-fixing) |
| arm tower sides to deck | 4 | 3.0 on 2.3 | M3, with [both parts drilled wider](frame-screws-and-fits.md#what-to-change-before-you-cut) (proposal) |
| arm tower top to its sides | 4 | 3.2 and 3.2; the rear pair is drawn [1.0 mm off](frame-body-parts.md#arm-tower-top) | M3 (proposal) |
| clamp ring to arm tower top | 4 | 3.2 and 3.2 | M3 (proposal) |
| both turntable discs together | 4 | 3.2 and 3.2 | M3 (proposal) |
| lower disc to the horn of servo 19 | 4 | 2.3 on 1.6 | M2 (proposal) |
| ears of servo 19 through four posts to the deck | 4 | 4.5 on 4.3 | six-sided brass standoffs, silver screws with round heads from above (seen in a picture); M3 with washers, or M4 if the posts are [6 mm wide at most](frame-body-parts.md#standoffs-of-the-control-board) (proposal) |

### Legs

All six legs are alike, so the numbers are for one leg. Look at the second row before you drill: the drawn hole is too small for the screw proposed there.

| Joint | Screws on each leg | Holes (mm) | Screw |
|---|---|---|---|
| hip bracket to four horns | 16 | 2.2, countersunk to 3.2; horns 1.6 (hip) and 1.8 | M2, round head, about 6 long (head seen in pictures; the servo's page shows flat heads) |
| upper leg frame to two horns | 8 | 1.8, countersunk to 3.2; horn 1.8 | not known; M2 does not pass, so drill the frame 2.2 for it (proposal) |
| saddle to upper leg servo | 4 | 2.2 on 1.6, in front on 2.2 | self-tapping: 2 M2 x 4 behind, 2 M2 x 28 in front (inferred) |
| saddle to upper leg frame | 4 | 3.2 on 2.6 | M3 (proposal) |
| cover to upper leg frame | 4 rivets | 3.2 and 3.2 | push rivet |
| knee bracket to knee servo | 8 | 2.2 and 2.4 on 1.6; two in front on 2.2 | self-tapping: 6 M2 x 4, and 2 M2 x 28 in front far from the shaft (inferred) |
| knee bracket to shin | 5 | 3.2 on 2.5 | M3 (proposal) |
| foot saddle to shin | 4 | 3.2 on 2.6 | M3 (proposal), [heads narrower than 5.0](frame-screws-and-fits.md#screws-from-sheet-to-sheet) |

### Arm and gripper

This table goes from the turntable up to the jaws, and its numbers are for one robot. Two brackets have holes as small as those of the horn or housing behind them, so drill these wider as their rows say.

| Joint | Screws | Holes (mm) | Screw |
|---|---|---|---|
| **arm to turntable** | 4 | 3.0 and 3.0 | **black M3 x 6** (the maker) |
| shoulder foot and sleeve to servo 20 | 8 | 2.3 and 2.0 on 1.6; two of the foot on 2.2 | self-tapping: 6 M2 x 4, and 2 M2 x 28 in the foot on the robot's right (inferred) |
| forks to the horns of servos 20, 21, 22 | 18 | 2.2 on 1.6 | M2 (proposal) |
| forks to the arm boxes | 8 of the 16 holes, at most 16 | 2.2 and 2.2, 3.2 and 3.2 | not known |
| arm boxes to servos 21, 22 | 16 | 2.3 on 1.6 | self-tapping M2 (proposal) |
| arm box covers | 16 | 3.2 and 3.2 | black screws in the pictures, M3 (proposal) |
| wrist yoke to servo 23 | 4 | 2.2 on 1.6 | self-tapping M2 (proposal) |
| **camera, its bracket and the wrist yoke** | 4 | 3.0 | **black M3 x 6** (the maker) |
| wrist bracket to the horn of servo 23 | 3 | 1.6 on 1.6 | M2 (proposal), with the bracket's holes drilled 2.2 |
| gripper plate, servo bracket, wrist bracket | 4, two of them through all three | 3.2 | M3 (proposal) |
| gripper servo bracket to servo 24 | 4 | 1.6 on 1.6 | self-tapping M2 (proposal), with the bracket's holes drilled 2.2 |
| left gear link to the horn of servo 24 | 2 | 2.2 on 2.5 | not known |
| pins of the gripper's links | 7 | 3.0 to 3.2 | M3 shoulder screws or pins, [layer by layer](frame-screws-and-fits.md#pins-of-the-gripper) (proposal) |

To make the copy look like the original, take black screws with round heads and a cross, because nearly all screws in the maker's pictures are of this kind. Silver ones are seen on the deck and the bottom plate at the two holes nearest to each hip axis, at the housings of the arm servos and on the horns of the arm. The heads on the horns of the legs are about 3.7 mm wide, which is the size for M2.

How this is known: pairs and hole sizes from holes that lie on one line in the assembled model; the maker's own screws from its [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.2.1; screws for housing and horn from a picture on the [HX-35H product page](../overview/references.md#maker-hx-35h-product-page); heads and colors looked at in the same chapter, pages 9, 10, 26 and 34. No screw was taken out of a robot. The [teardown record](../teardown/teardown-record.md) will hold the real ones.

## How the gripper moves

One joint is made by teeth and not by screws alone: servo 24 turns the left gear link of the gripper, and gear teeth pass the turn to the right one. The linkage, the formula for the gap between the jaws and [how far you may open them](frame-arm-parts.md#how-far-you-may-open-it) are with the [parts of the gripper](frame-arm-parts.md#how-the-gripper-moves).

## Put the frame together

When all parts are cut, bent and [checked against each other](#lay-the-parts-of-one-joint-on-each-other), join them in the order below, which leaves every screw within reach. You need the servos numbered and set to 500, as [servo set-up](servo-setup.md#set-up-one-servo) describes. Nobody has tried this order; the maker shows only the last steps.

HAZARD: A servo that holds 500 resists your hand with full force. Do not turn a joint by hand while it has power, and keep fingers out of the forks. All of this is done without a supply, except where a joint is set or checked at count 500: then only the one servo or leg on the bench has power, from a bench supply with a current limit. Before the first step break every sharp edge of the sheet with a file, above all at the openings for cables, because it cuts hands, and it cuts through a supply wire that then shorts to the frame.

1. **Deck.** Everything that is out of reach once step 4 is done goes in now.
   - Put four posts of [about 19.6 mm](frame-body-parts.md#turntable) on the holes of 4.3 mm and fix servo 19 on them by its ears, the shaft toward the front and up.
   - Screw in the standoffs of the boards.
   - Fasten the [lidar](lidar-and-camera-integration.md#fasten-the-lidar), with its cable plugged, while both sides of the deck can be reached.
   - Fasten the [display](small-devices-integration.md#place-and-fixing) in the front panel.
2. **Turntable, on the bench.** Join horn, both discs, bearing, clamp ring and arm tower top to one piece, as [the order for the bench](frame-screws-and-fits.md#put-the-turntable-together-on-the-bench) says, because the nuts under the lower disc are out of reach later.
3. **Arm tower.** Screw the two sides to the deck beside the servo, and the back wall behind. Set the turntable piece onto the shaft of servo 19 at count 500, two holes of the horn in line with the housing. Tighten the screw in the middle, then the tower top on its sides. The discs must turn freely by hand with the servo without power. If they run hard, [the servo sits too high](frame-body-parts.md#turntable).
4. **Hips.** Lay the six hip servos on the bottom plate, toothed shaft down, sockets up. Set the six panels in place. Lead both cables of each hip servo up through [the notch of the deck above it](wiring-harness.md#openings-and-heights), not through the box. Close with the deck and screw it to servos and panels.
5. **Legs, six times.** For the lower leg, put the knee servo into the knee bracket, the shin into the bracket and the foot into the shin. For the upper leg, screw the servo to the saddle and the saddle to the frame, and put the cover on last, because the rivets close it. These are bench pieces; they are joined in the next step. All servos have both horns on already, set [at count 500](commissioning.md#fit-each-horn), because a closed fork holds the horn on its teeth.
6. **Hip brackets, then the legs on them.** Push the upright fork of the hip bracket over the hip servo's horns from outside. Then push the upper leg with its servo's horns into the level fork, and the lower leg with its horns into the fork of the upper leg frame. At count 500 the bracket's edge is parallel to the hip servo's long side, the housing of the upper leg servo is level, and that of the knee servo upright. [Check and trim](commissioning.md#check-and-trim-each-joint) each joint before you add the next.
7. **Arm.** From the shoulder foot upward: servo 20 into foot and sleeve, fork, arm box with servo 21, fork, arm box with servo 22, wrist yoke with servo 23. All horns at count 500 with all parts in one line.
8. **Gripper.** Wrist bracket on the horn of servo 23, plate and servo bracket on the wrist bracket. Set both gear links to the same angle before their teeth meet, because from then on the teeth turn both by the same amount.
9. **Boards, cables, top plate, arm on the turntable, battery:** as on [from parts to a walking robot](commissioning.md#6-assemble-the-robot).

How this is known: that lidar and display come first follows from the drawn holes, and the place of each housing from the robot model; the last steps are from the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1). The rest is a proposal.

## Masses

A frame that is joined can be weighed, and a simulation needs its masses. No part of the examined robot has been weighed. The drawn volume times the density of aluminum gives an estimate that is good enough for a first simulation:

| Group | Mass (g) | From |
|---|---|---|
| body, without servos | 300 | drawn volume, aluminum |
| six legs, without servos and feet | 395 | the same |
| arm and gripper, without servos | 140 | the same |
| 19 servos HX-35H, 1 HTS-20H, 4 HX-12H | 1190 | the servos' manuals |
| lidar | 45 to 47 | its data sheet |
| not known: battery, boards, computer, camera, horns, screws, cables, feet | about 1100 | the rest to 3200 |
| whole robot | 3200 | the maker, for the Ultimate kit |

For one moving link add the servo that sits in it. An upper leg then has 24 g of sheet and rivets plus 52 g, a lower leg 29 g plus 52 g and the foot. The center of mass of a part follows from its drawing. The masses inside the maker's model are [not weights](../hardware/mechanical.md#masses).

A student team took its own robot apart and [weighed the parts](../overview/references.md#rospider-2nd-model-mass-errors). Its figures are the only real weights known, and they agree with the estimate for aluminum:

| Part of that robot | Weighed (g) | Estimate for the same part (g) |
|---|---|---|
| hip bracket | 14 | 12.7 |
| upper leg without servo | 27 | 24 |
| lower leg without servo, with its foot | 38 | 29 without foot and screws |
| one servo of a leg | 59 | 52 by the manual, without horns |
| one leg with its two moving servos | 201 | 170 without horns, foot and screws |
| body with the six hip servos, arm and all the rest | 2047, by subtraction | none |
| depth camera | 43 | none |
| whole robot | 3253 | none |

So horns and screws add about 7 g to each servo. For a simulation take the weighed figures. What battery, boards and computer weigh, and where the center of mass lies, is still open. Whether the maker's 3.2 kg include the battery is not stated.

How this is known: the estimates worked out from the robot model; the weights from the student team, the servos' manuals, the lidar's data sheet and the maker.

## Check your copy

These tests tell you whether your frame is the frame that the programs expect. Do them in this order: the loose parts, the finished frame, then your joint tree. Each expected value comes from the robot model, not from a real robot.

### Lay the parts of one joint on each other

Do this before you drill or bend, on paper or in your drawing program, each part at the coordinates of its list. All holes that belong to one joint must lie over each other within these limits:

| Joint | Largest miss (mm) |
|---|---|
| panels, battery cover, back wall, tower sides and top plate on their neighbors | 0.05 |
| foot saddle on the shin | 0.1 |
| knee bracket on the shin; saddle on the upper leg frame; cover on the frame | 0.05 |
| camera bracket on the slots of the wrist yoke, after a shift of 0.5 mm toward the arm | 0.35, taken up by the slots |
| arm tower top on the sides, rear pair | 1.0 as drawn; 0 once you drill it at 25.23 mm to each side of the middle line |
| hip servo in the plates | 0.3 in the bottom plate and 0.5 in the deck as drawn; below 0.05 with the servo's own pattern |
| upper leg cover in the frame, both widened for your horns | 0.05; and no air between tabs and walls |
| control board: hole of 7.3 mm and round cut-out over the long standoffs at x -0.4, y -24.4 and 33.6 | 0.5 |

### Measure parts and joints with a caliper

The distances between the axes matter most, because the programs reckon with them. Where only sheet metal is compared, 0.3 mm is a fair tolerance; across a whole leg allow 1 mm.

| Measure | Expected (mm) |
|---|---|
| hip axis to upper leg axis | 45.0 |
| upper leg axis to knee axis | 77.1 |
| knee axis to foot tip, straight | 124.6 |
| axis of servo 20 to 21, 21 to 22 | 80.0, 80.6 |
| hip axis to hip axis across the body: front, middle, rear | 101.3, 147.1, 102.0 |
| hip axis to hip axis along one side, front to rear | 186.8 |
| hip axis to hip axis, front left to rear right | 212.6 |
| inside width of the hip bracket's upright fork | 40.5 as drawn; [yours follows your horns](frame-screws-and-fits.md#width-over-the-horns) |
| inside width of its level fork, and of the upper leg frame | 38.1, for the horns of the model; [wider for others](servo-setup.md#what-you-need) |
| inside width of the forks on servos 20, 21 and 22 | 40.0 as drawn or the width over your horns, 38.0, 38.0 |
| underside of the body (battery cover) to the upper side of the deck | 36.5 |
| middle of the hole in the foot saddle to the knee axis, across the leg | 9.7 |

### Measure the whole robot

Rest the body on a stand with all feet hanging free, or hang the robot up. Then bring the servos to 500, one at a time and slowly, with hands clear ([how](commissioning-joints.md#a-program-that-moves-one-joint)). The foot tips then lie 135.8 mm below the origin of `base_link`. So the deck's upper side is 170.8 mm above the plane of the feet, the battery cover 134.3 mm, and the arm points straight up.

### Move every joint by hand

Move each joint slowly by hand, without power and without force. If it stops well before the angles below, something sits otherwise than in the model. In the drawn parts the first contact comes at these angles:

| Joint (angle in the robot model, rad) | Free from | to | What touches |
|---|---|---|---|
| hip, left front | -0.9 | 1.8 | hip bracket and deck edge; upper leg and hip servo |
| hip, left middle | -1.5 | 1.5 | upper leg servo and the neighboring hip servo |
| hip, left rear | -1.8 | 0.9 | as in front, mirrored |
| upper leg | -2.1 | 2.1 | upper leg servo and hip bracket |
| knee | -1.6 | 1.9 | knee bracket or shin and upper leg frame |
| `joint2` | -2.1 | 1.5 with the microphone array, 1.68 without | arm box and array, or second arm box and top plate; at -2.1 fork and shoulder sleeve |
| `joint3` | -2.1 | 2.1 | fork and arm box |
| `joint4` | -1.9 | 2.2 | the same |

Right legs have the mirrored signs at the hip. The values hold for one joint at a time with all others at zero, without cables, and to about 0.05 rad. The examined robot agrees as far as it was turned: its servos moved every upper leg from 0.36 to 1.84 rad and every knee from -1.46 to -0.26 rad, and nothing held them back. Two joints that hung loose lay close to ends of the table: the left front upper leg was [found](../evidence/2026-12-30-servo-holding/README.md) at 2.13 rad, which fits the drawn end, and a knee at -1.59 rad. Nobody looked whether metal touched metal there ([counts and how they were measured](commissioning-joints.md#how-far-a-joint-may-go)).

**Do not lean the arm farther back than level, and with the microphone array on the plate no farther than 1.42 rad,** about 840 counts of servo 20. With the array the arm touches its housing at about 1.5 rad, before it is level. Without the microphone array the straight arm meets the rear edge of the top plate at about 1.68 rad. That is 96 degrees from upright, or about 901 counts of servo 20 with the zero of the model. Neither the servo, which accepts 1000, nor the limit of 2.09 rad in the robot model stops it before that. With the arm level, at 1.57 rad or 875 counts, [17 mm remain](frame-body-parts.md#room-under-the-arm). If `joint3` or `joint4` bends the arm down toward the rear, it meets the plate earlier. Bent the other way it got a little farther on the examined robot. With `joint3` folded forward to about -1.9 rad, `joint2` was held back at 1.76 to 1.77 rad, 919 to 923 counts, most likely by this plate (measured; how is on [first movements](commissioning-joints.md#how-far-a-joint-may-go)).

**Neighboring legs meet earlier than that,** because at the hips they are only 75 mm apart. The table gives the hip angle at which two legs on one side come within 1 mm of each other, in steps of 0.05 rad. It is the turn toward the neighbor, away from zero:

| Pose of both legs | Front or rear leg turns, middle leg at 0 | Middle leg turns, the other at 0 | Both turn toward each other |
|---|---|---|---|
| upper legs and knees at 0 | 1.35 | 1.2 | 0.65 each |
| standing, about 0.88 at the upper leg and -0.82 at the knee | 1.25 to 1.3 | 1.2 | 0.65 each |
| stretched out level, 0.39 and 1.35 | 1.1 | 1.05 | 0.55 each |

So two neighbors are safe from each other in these poses as long as both hips stay within 0.5 rad of zero. The joint limits of the model allow more. The two front legs do not reach each other, because the edge of the deck stops each of them first.

Turn the arm and close the gripper by hand too. With servo 19 without power the arm turns with little force and without play up and down. The jaws of the gripper stay parallel from closed to open, and both reach the middle at the same time.

### Test your joint tree with a program

These points in `base_link` test every joint of the left front leg, the right front leg and the arm. All values are in millimeters, and all angles not named are zero. They check the robot description, not the metal. The foot tip is the point 124.19, -9.735, 0 of the lower leg on the left side and 124.19, 9.735, 0 on the right.

| Angles (rad) | Point | x | y | z |
|---|---|---|---|---|
| all zero | knee axis, left front (`tibla_LF`) | 186.65 | 133.21 | -11.52 |
| all zero | knee axis, right rear (`tibla_RR`) | -165.81 | -131.85 | -11.60 |
| all zero | `end_effector_link` | 62.42 | 4.08 | 415.68 |
| all zero | `depth_cam_link` | 22.78 | 1.30 | 344.88 |
| `coxa_LF_joint` 0.3 | foot tip, left front | 163.18 | 162.51 | -135.70 |
| `femur_LF_joint` 0.3 | foot tip, left front | 223.08 | 169.75 | -104.84 |
| `tibla_LF_joint` 0.3 | foot tip, left front | 219.26 | 165.85 | -127.23 |
| `femur_RF_joint` 0.3 | foot tip, right front | 222.92 | -169.70 | -104.97 |
| `coxa`, `femur`, `tibla` 0.3, 0.5, -0.6, left front | foot tip | 159.80 | 156.20 | -98.28 |
| the same, right front | foot tip | 209.62 | -106.62 | -98.36 |
| `joint1` to `joint5` 0.5, -0.6, -0.9, -0.4, 0.3 | `end_effector_link` | 281.60 | 122.96 | 157.88 |
| the same | `depth_cam_link` | 235.38 | 94.53 | 218.28 |

How this is known: worked out from the robot model with a program of its own; the joint tree gives the same frames as those the examined robot published on 2026-12-29, within rounding.

## What a rebuild should not copy

If a test fails, look here first: the model has faults of its own, and you need not repeat them.

- **The model's zero of the gripper.** Trim it as the maker asks, 20 to 30 mm at count 500.
- **The two sideways steps of the arm,** but only in a robot of your own design. A copy keeps them, in the metal and in the robot description. If you shift the holes of the forks by 1 mm each and bring the wrist back over the middle, change `joint4` and `joint5` in the robot description too. The gripper and the camera then stand 1 to 2 mm to the right of the original's.
- **The misplaced foot frame** `end_RM` and the hip limits of two right legs in the model: [faults in the model](../hardware/mechanical.md#faults-in-the-model).

### What it must copy to stay compatible

Keep the places of the hip axes, and the distances from axis to axis: 45.0 and 77.1 mm along each leg and 124.6 mm on to the foot tip, 80.0 mm and 80.6 mm along the arm. Keep the housings level and upright at count 500. Keep the sides that the toothed shafts face, because the programs' signs depend on them. Keep the place and forward direction of the lidar, and the camera on the link before the wrist.

**Next:** the drawings: [body parts](frame-body-parts.md), [leg parts](frame-leg-parts.md), [arm and gripper parts](frame-arm-parts.md), and the page to have beside them when you cut, [faces, bends and flat blanks](frame-faces-and-blanks.md). Read [wiring harness](wiring-harness.md) before you close the body.

## Open questions

With these pages you can make a frame that fits the bought servos and the programs. You cannot yet make one of which every plate swaps with an original, because no original has been measured.

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **How far the model can be trusted:** lay each part taken off the robot beside its drawing here and note every hole or edge that differs.
- TODO(teardown-measure): **What is screwed to what:** thread, length and head of the screw at each line of the table, and whether the thread is in the sheet, in a pressed nut or in a loose nut.
- TODO(teardown-measure): **Room for battery, boards and cables:** length of every standoff; places of the four standoffs of the control board on the deck; size and thickness of the black plate and which holes of the deck its standoffs use.
- TODO(teardown-measure): **Masses:** weigh one upper leg, one lower leg, the arm, the battery and the empty body.
- TODO(teardown-photo): **What you need:** alloy and finish: is the sheet marked, is the color anodized or painted.
- TODO(teardown-measure): **Check your copy:** play of one knee and one hip at the foot tip, with the servos holding.
- TODO(teardown-photo): **Room for battery, boards and cables:** the way of the cables along one leg and along the arm, with the clips that hold them and the length left at each joint.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>14 places cited</summary>

  - src/simulations/rospider_description/urdf/base.urdf.xacro joint base_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint leg_center_LF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint leg_center_LM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint leg_center_LR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint leg_center_RF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint leg_center_RM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint leg_center_RR_joint
  - src/simulations/rospider_description/urdf/lidar.urdf.xacro joint lidar_link_joint
  - src/simulations/rospider_description/urdf/lidar.urdf.xacro joint lidar_frame_joint
  - src/simulations/rospider_description/urdf/imu.urdf.xacro joint imu_joint
  - src/simulations/rospider_description/urdf/depth_camera.urdf.xacro joint camera_connect_joint
  - src/simulations/rospider_description/urdf/depth_camera.urdf.xacro joint depth_cam_joint
  - src/simulations/rospider_description/urdf/depth_camera.urdf.xacro joint depth_cam_joint_sim
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint gripper_joint

  </details>

- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - pages 9, 10, 20, 26, 34 and 36
  - pages 9 to 11, 26 and 32
  - section 1.2.1
- [Hiwonder's computer installation guide](https://drive.google.com/drive/folders/1HM3E9xxl7PZJHqrnvMKtVOu6GwA3-yYU#ROSpider%20Controller%20Installation%20Guide.pdf) ([details](../overview/references.md#maker-control-board-installation-guide))
  - page 3
  - pages 3 to 5
- [HX-35H product page](https://www.hiwonder.com/products/hx-35h) ([details](../overview/references.md#maker-hx-35h-product-page))
- [Student project: weighed parts](https://github.com/rospider/rospider-2nd/blob/main/docs/issues/official-urdf-mass-errors.md) ([details](../overview/references.md#rospider-2nd-model-mass-errors))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
