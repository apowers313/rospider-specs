<!--
title: "Frame: corrections, screws and pivots"
description: "What to change in the drawings before you cut, and how the parts are joined -- corrected holes and widths, screw lengths, where the thread goes, the turntable on the bench, and the pins of the gripper."
part: rebuild
status: draft
order: 11
group: Hardware
-->
# Frame: corrections, screws and pivots

The parts of the frame meet each other and the bought servos at about five hundred screws and seven pins. This page says what those meetings need: which holes and widths of the drawings you must change, how long each screw may be, what holds its thread, and in which order the turntable goes together. Read it before you cut, because several changes are holes. The one consequence to remember: the drawing files show the parts as the maker's robot model has them, faults included, so a shop that gets only the files cuts the faults.

The stacks, gaps and hole depths were measured in the maker's robot model and in its 3-D models of the servos. No screw was taken out of a robot, and nobody has built a frame by this page. Everything marked "(proposal)" is a choice of this page and not the maker's.

Read first: [how to read the drawings](frame-and-legs.md#read-the-drawings).

## How a joint is held

Follow one screw, the one that joins the knee servo to its bracket. It goes through a hole of 2.2 mm in the sheet and cuts its own thread in the housing behind, whose hole is 1.6 mm wide and 5 mm deep. The sheet takes 1.5 mm of the screw, so an M2 x 4 holds with 2.5 mm. One longer than M2 x 6 would meet the bottom of the hole.

The joints of the frame are of three kinds, and each limits the screw in its own way:

- **Sheet on a servo housing.** The plastic holds the thread, and the depth of its hole limits the screw.
- **Sheet on a horn,** the disc on a servo's shaft. The metal of the horn holds the thread. The housing behind it limits the screw, because the horn turns only 0.3 to 3 mm in front of it.
- **Sheet on sheet.** Two sheets of 1.5 mm hold no more than a few turns of thread, so most of these joints need a nut.

How this is known: worked out from the shapes in the maker's robot model ([Hiwonder's code](../overview/references.md#maker-code), folder `src/simulations/rospider_description/meshes`) and the maker's 3-D models of the [HX-35H](../overview/references.md#maker-hx-35h-3d-model) and the [HX-12H](../overview/references.md#maker-hx-12h-3d-model).

## What to change before you cut

This table collects every place where a part made exactly as drawn does not fit its neighbor, or differs from the real robot. Make the changes in your copy of the drawing files. All of them are proposals but the window, which the maker's pictures show.

| Part | Drawn | Change to | Why |
|---|---|---|---|
| [bottom plate](frame-body-parts.md#bottom-plate), [deck](frame-body-parts.md#deck) | holes for the hip servos 0.25 mm to one side | the [places below](#holes-for-the-hip-servos-in-numbers), all 2.4 mm wide | they set the direction of each leg |
| [deck](frame-body-parts.md#standoffs-of-the-control-board) | no holes for the control board | four holes at x -6 and -43, y -45.75 and 45.75, 3.2 mm wide for M3 | the board stands there |
| [deck](frame-body-parts.md#holes-for-the-lidar) | four holes of 2.0 mm for the lidar | the front right and the rear left one, [2.2 mm for M2](lidar-and-camera-integration.md#fasten-the-lidar) | only two take a screw |
| [bottom plate](frame-body-parts.md#bottom-plate), [deck](frame-body-parts.md#deck) | holes for the panels: `A` below and `C` above 2.6 mm, `F` below and `I` above 3.0 mm | 3.2 mm | so that M3 passes into the nut in the panel's tab; the holes of the rear side panels, `D` and `N`, are 3.2 already |
| [arm tower sides](frame-body-parts.md#arm-tower-side-left), [deck](frame-body-parts.md#deck) | feet, holes `E` and `F`, 3.0 mm; deck, the four holes `B` at x 40.97 and 115.28, 2.3 mm | feet 3.2 mm; deck M3 thread, drilled 2.5 mm, or 3.2 mm with a nut below | so that M3 passes the foot and holds in the deck |
| [arm tower top](frame-body-parts.md#arm-tower-top) | rear pair of holes at y 24.22 and -24.22 | y 25.23 and -25.23 | it misses the tower sides by 1.0 mm |
| [top plate](frame-body-parts.md#top-plate-as-the-robot-model-draws-it) | two slots in the middle | one window, and four holes for the voice device | the computer's heat; the real plate has them |
| posts of servo 19 | a gap of 19.9 mm | [19.6 mm](frame-body-parts.md#turntable) | the horn would lift the bearing |
| [hip bracket](frame-leg-parts.md#hip-bracket) | forks 40.5 and 38.1 mm wide inside | the width over your own horns; the 40.5 fits the horns sold for the servo, the 38.1 does not | [the horns decide](#width-over-the-horns), and [both walls move alike](#which-wall-moves) |
| [upper leg frame](frame-leg-parts.md#upper-leg-frame) | 38.1 mm wide inside; horn holes 1.8 mm | the width over your own horns; 2.2 mm | the same; M2 does not pass 1.8 mm |
| [upper leg cover](frame-leg-parts.md#upper-leg-cover) | 38.1 mm wide outside | as wide as the frame is inside | its tabs lie against the walls of the frame, and the rivets pull them together |
| [lower arm yoke](frame-arm-parts.md#lower-arm-yoke-43-mm-wide) | 40.0 mm wide inside | the width over your own horns; move only the left wall, face 3 | the horns of servo 20 are those of the hips |
| [upper turntable disc](frame-arm-parts.md#upper-turntable-disc) | holes `A` 3.0 mm wide | M3 thread, drilled 2.5 mm | a hole of 3.0 mm lets an M3 screw neither pass freely nor hold |
| [shoulder foot](frame-arm-parts.md#shoulder-foot) | holes `A` 3.0 mm wide | 3.2 mm | so that M3 passes |
| [camera bracket](frame-arm-parts.md#camera-bracket) | holes `A` 3.0 mm wide | [3.2 mm](lidar-and-camera-integration.md#make-the-camera-bracket) | so that M3 passes |
| [wrist bracket](frame-arm-parts.md#wrist-bracket), [gripper servo bracket](frame-arm-parts.md#gripper-servo-bracket) | holes `B` 1.6 mm wide | 2.2 mm | so that M2 passes |

The drawing files also hold a few traces of the triangles that the model is made of. Draw these edges straight:

- on the back wall, the lower edge of face 2, which runs 0.2 mm out of level over its 84 mm
- on the finger tip, the nub of 0.15 mm at y -5.45, z 13.6 on both faces
- on the shoulder sleeve, the step of 0.25 mm at one side of face 1

As a rule, a step or slant of less than 0.3 mm that has no partner on the other side of the part is such a trace.

### Holes for the hip servos in numbers

The hip servos hang between the plates, and their housings have two patterns. On the upper side all four holes are 20.5 mm apart across the housing. On the lower side, that of the toothed shaft, the pair far from the shaft is only 20.0 mm apart and wider, because long screws go in there. The table gives the middle of each hole in `base_link`, in millimeters. The holes of the right side have the same x and the opposite y.

| Left leg | Both plates, pair near the shaft | Deck, far pair | Bottom plate, far pair |
|---|---|---|---|
| front | 91.51, 52.00 and 106.02, 37.51 | 74.24, 34.70 and 88.74, 20.21 | 74.41, 34.52 and 88.57, 20.39 |
| middle | 1.08, 65.24 and 21.58, 65.24 | 1.08, 40.79 and 21.58, 40.79 | 1.33, 40.79 and 21.33, 40.79 |
| rear | -83.50, 37.86 and -69.01, 52.37 | -66.20, 20.58 and -51.71, 35.09 | -66.02, 20.76 and -51.89, 34.91 |

The plates as drawn miss these places by about 0.25 mm at most holes, and by 0.5 mm at one hole of each far pair in the deck.

How this is known: the places worked out from the hip axes of the [joint tree](frame-and-legs.md#the-joint-tree) and the holes in the maker's 3-D model of the servo; the housings in the robot model have their holes at the same places within 0.02 mm. The 3.2 mm for the control board follow from the holes in the board.

### Width over the horns

A fork must be as wide inside as its servo is over both horns. For the HX-35H with horns of four holes the maker's drawings do not agree. Plan with 40.5 mm, and measure one servo with its horns screwed on before you bend, because that figure decides up to 19 forks.

| Width over both horns (mm) | Where it stands |
|---|---|
| 40.5 | the maker's 3-D model of the HX-35H with its two horns: the horn on the toothed side stands 4.0 before the face with the fixing holes, the other one 4.5 |
| 40.5 | the upright fork of the hip bracket in the robot model |
| 40.3 | inside width of the straight U-shaped bracket that the maker offers for the HX-35H, by its 3-D model |
| 40.0 | horns and fork of servo 20 in the robot model, with the same servo and the same horns |
| 41.0 | the horns that the robot model draws at the hips |
| 39.0 | dimension drawing on the product page, whose support horn is only 3.0 thick |

The two other cases are clear. An HX-12H with its horns takes 38.0 mm in the robot model, and the maker's U-shaped bracket for it is as wide. The thin horns with eight holes, which the robot model draws on the upper and lower leg servos, take 38.1 mm. They were found in no shop.

How this is known: measured in the robot model and in the maker's 3-D models of servos and brackets, which lie in the folders of the [HX-35H](../overview/references.md#maker-hx-35h-3d-model) and the [HX-12H](../overview/references.md#maker-hx-12h-3d-model); the 39.0 mm from the [product page](../overview/references.md#maker-hx-35h-product-page). No horn has been measured.

### Which wall moves

If a leg fork becomes wider, you must know which of its walls to move, because the leg sits where the horns put it. The table gives the distance from the housing's faces with the fixing holes to the inside of the fork. The first figure is for the toothed side, the second for the other side:

| Fork | Toothed side (mm) | Other side (mm) |
|---|---|---|
| horns sold for the HX-35H | 4.0 | 4.5 |
| upright fork of the hip bracket, as drawn | 4.0 | 4.5 |
| level fork of the hip bracket, front and middle legs, as drawn | 3.0 | 3.1 |
| the same, rear legs, as drawn | 4.4 | 1.7 |
| upper leg frame, all legs, as drawn | 4.4 | 1.7 |
| lower arm yoke, as drawn | 4.0 | 4.0 |

So the upright fork fits the sold horns as it is. **At the other two leg forks move each wall outward by half of the extra width,** 1.2 mm with horns of 40.5 mm (proposal). Leave the holes in the base of the upper leg frame and the outline of all walls where they are. The upper leg cover grows by the same 1.2 mm on each side. The flat blank of each of the three parts grows by the whole 2.4 mm across the fork.

There are two reasons for equal shares. A part with equal walls still fits left and right legs, while with unequal walls you would need three of each hand. And the leg comes out straighter than the drawn one. Along the servo shafts the upper leg moves toward the toothed side, by 0.2 mm on the front and middle legs and by 1.6 mm on the rear ones. The lower leg moves a further 1.6 mm the same way. As drawn, a foot stands 1.5 to 2.9 mm behind the upright plane through the hip axis. After the change it stands within 0.3 mm of it, and the [walking program](walking-program-leg-geometry.md#how-one-foot-place-becomes-three-servo-positions) reckons with a foot exactly in that plane.

The robot description keeps its numbers, so its feet are then about 1.5 to 3 mm off sideways. No program of the robot measures that finely.

How this is known: faces, walls and foot measured in the shapes of all six legs of the robot model and set together by its joints; the sold horns from the 3-D model of the HX-35H. The equal shares are a proposal, and the new places are computed for horns of 4.0 and 4.5 mm.

## Screws into servo housings

Now to the screws. The housings are the joints where a wrong length does harm, because a screw that is too long breaks through into the gears. The table says how deep the hole of each housing is, measured from the face that the sheet lies on.

| Servo, side | Hole (mm) | Depth (mm) | Longest screw through 1.5 mm of sheet |
|---|---|---|---|
| HX-35H, support side, all four | 1.6 | 5.0 | M2 x 6 |
| HX-35H, toothed side, pair near the shaft | 1.6 | 5.0 | M2 x 6 |
| HX-35H, toothed side, pair far from the shaft | 2.2, then 1.6 for the last 5.0 | 26.5 | M2 x 28 |
| HX-12H, toothed side | 1.6 | 6.0 | M2 x 6 |
| HX-12H, support side | 1.6 | 17 | M2 x 6 is enough |

**A short screw does not hold in the far pair on the toothed side of an HX-35H.** The first 21.5 mm of that hole are 2.2 mm wide, so an M2 turns freely there. The maker's product page shows the screw that fits: a self-tapping M2 x 28 with a thread only at its end. Through a sheet of 1.5 mm it reaches the bottom of the hole to the tenth of a millimeter.

These far pairs take 38 screws M2 x 28 on one robot:

| Part | Holes in its list | How many on the robot |
|---|---|---|
| bottom plate | `C` | 12 |
| upper leg servo saddle | `C` on face 3 and `D` | 12 |
| knee servo bracket | `G` | 12 |
| shoulder foot | `E` and `H`, the two on the robot's right | 2 |

All other screws into an HX-35H are M2 x 4. A new servo may already have a screw in such a hole, because it passes through all parts of the housing (inferred). If so, take out one at a time, so that the housing stays closed.

How this is known: depths and widths measured in the maker's 3-D model of the HX-35H and in the housings of the robot model; the screws from the picture of brackets on the [product page](../overview/references.md#maker-hx-35h-product-page). That the robot has these screws is inferred.

## Screws into horns

A bracket on a horn needs a screw that fills the horn's thread but stays clear of the housing behind. "Room" in this table is the distance from the outer face of the bracket to the first thing behind the horn's holes. A screw without its head must be shorter.

| Joint | Bracket and disc of the horn (mm) | Room (mm) | Screw (proposal) |
|---|---|---|---|
| hip bracket on servo 5, 6, 11, 12, 17, 18 | 1.5 + 3.5 | 7.0 as drawn, 7.5 with a fork of 41.0 | M2 x 6 |
| hip bracket and upper leg frame on the thin leg horns | 1.5 and a disc with only 1.0 of metal around the hole | 5.8 to 6.1 | M2 x 5 |
| the same with the horns sold for the HX-35H | 1.5 + 3.5 | about 7 | M2 x 6 |
| lower arm yoke on servo 20 | 1.5 + 3.5 | 7.0 | M2 x 6 |
| upper arm yoke and wrist yoke on servos 21 and 22, toothed side | 1.5 + 3.5 | 6.2 | M2 x 5 |
| the same, support side | 1.5 + 4.5 | 7.1 | M2 x 6 |
| lower turntable disc on servo 19 | 1.5 + 3.5 | more than 6 | M2 x 6 |
| left gear link on servo 24 | 3.0 + 3.0 | 7.8 | not known; the horn's holes are 2.5 mm wide and hold no M2 |

For servo 24 an M2 screw with a nut of 1.6 mm behind the horn just fits into the 1.8 mm between horn and housing, if you cut the screw to 7.6 mm (proposal). Check that the horn still turns.

The holes of the hip bracket lie on a circle of 13.8 mm and those of the horns on 14.0 mm. A hole of 2.2 mm leaves an M2 screw 0.1 mm to each side, so this error uses all of the play. Drill 2.4 mm there if a screw binds (proposal).

How this is known: measured along the lines of the screw holes in the robot model. The figure for the sold horns is inferred from the maker's 3-D model of the servo.

## Screws from sheet to sheet

Here the metal of both parts is given, and what holds the thread is open on the original. The last column is a proposal throughout, except for the screws in bold, which the maker names. "Pressed nut" means a nut that is pressed into the sheet and stays there. It needs a larger hole than the drawn one, about 4.2 mm for M3, as the data sheet of your nut says.

**Check the distance to the edge before you order pressed nuts.** The data sheet of such a nut also names the thinnest sheet and the smallest distance from the middle of the hole to the edge. Nearer to the edge the sheet bulges. These parts leave little:

| Part | Sheet (mm) | Middle of the hole to the nearest edge (mm) |
|---|---|---|
| ears of the back wall | 1.5 | 2.9 |
| arm box cover | 1.0 | 3.0 |
| bent end of the arm tower top | 1.5 | 3.4 |
| tabs of the side panels | 1.5 | 3.5 |
| tabs of the front and rear panel | 1.5 | 3.75 |
| bottom plate, at the battery cover | 1.5 | 5.5 |

If no pressed nut fits, glue a plain M3 nut to the inside of the sheet and leave the hole at 3.2 mm (proposal). It is 5.5 mm wide across its flats, so it needs 2.75 mm if a flat side lies along the edge. It has room at all these places: the hip servos are at least 3.9 mm from the middle of every hole in a tab, and the servo in an arm box begins 5 mm above the upper hole of the cover. Hold the nut with a screw until the glue is hard, because a loose nut in the closed box is lost.

| Joint | Metal (mm) | Screw | What holds the thread |
|---|---|---|---|
| panels to bottom plate and deck | 1.5 + 1.5 | M3 x 6 | pressed nut in the tab of the panel, because the closed box is out of reach |
| battery cover to bottom plate | 1.5 + 1.5 | M3 x 6 | pressed nut in the bottom plate |
| back wall to deck | 1.5 + 1.5 | M3 x 6 | nut under the deck, before the box is closed |
| top plate to back wall and tower top | 1.5 + 1.5 | **M3 x 6** | pressed nut in the ears and the bent end |
| arm tower sides to deck | 1.5 + 1.5 | M3 x 6 | deck tapped M3 from 2.5 mm, or a nut below |
| arm tower top to its sides | 1.5 + 1.5 | M3 x 8 | nut below |
| clamp ring to arm tower top | 2.0 + 6.0 of air + 1.5 | M3 x 12 | nut below |
| turntable discs | 2.0 + 6.0 of air + 1.5 | M3 x 12 | nut below, or pressed nut in the lower disc |
| saddle to upper leg frame, knee bracket to shin | 1.5 + 1.5 | M3 x 5 | the inner part, tapped M3 from its 2.5 or 2.6 mm |
| foot saddle to shin | 1.5 + 1.5 | M3 x 5, head narrower than 5.0 mm | the saddle, tapped M3 from its 2.6 mm |
| arm to turntable | 1.5 + 2.0 | **M3 x 6** | upper disc, tapped M3 |
| forks to the arm boxes, through the 3.2 mm holes | 1.5 + 1.5 | M3 x 6 | nut inside the box |
| arm box covers | 1.5 + 1.0 | M3 x 5 | pressed nut in the cover |
| gripper plate, two middle screws | 1.5 + 1.5 + 4.0 of the wrist bracket with its boss | M3 x 10 | nut |
| gripper plate, two outer screws | 1.5 + 1.5 | M3 x 6 | nut |

**Measure the heads of the screws for the foot saddle before you buy them.** The two screws on each side of the saddle are 5.0 mm apart, so wider heads would overlap. The maker's picture of the leg ends shows small black heads with a cross, about 4.3 mm wide by the distance of the screws (inferred). Whether a nut sits inside the saddle on the original is not known.

The two bosses of the wrist bracket are rings of 8.0 mm outside, 3.2 mm inside and 2.0 mm height. They keep the bracket away from the plate. How the maker made them is not known. Two washers of that size under the plate do the same (proposal).

The push rivets of the upper leg covers are drawn in two pieces. A split sleeve of 3.0 mm with a collar of 4.0 mm goes through the metal, and a pin of 1.9 mm with a head of 6.2 mm spreads it. The rivet clamps 3.0 mm of metal. Its head stands 1.2 mm outside, and its end reaches 4 mm inside. So buy one for a hole of 3.2 mm and a grip of 3 mm, with no more than 7 mm below the head.

How this is known: thicknesses, gaps, distances to the edge and the pieces of the rivet measured in the robot model; the glued nut is a proposal and was not tried; the bold screws from the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.2.1; the leg ends looked at in the picture on page 20 of the same chapter.

## Put the turntable together on the bench

The turntable needs an order of its own. Once the lower disc sits in the tower, nuts under it are out of reach. So join everything around the bearing on the bench, and set it onto servo 19 as one piece. This is a proposal, not tried, but the parts allow it: the lower disc passes the hole of the tower top, and both discs have a hole of 9.0 mm in the middle, through which you reach the screw of the shaft.

1. Screw the horn to the underside of the lower disc with four M2 screws.
2. Lay the arm tower top on two blocks, its bearing side up, and set the lower disc into its large hole.
3. Lay the bearing on both. Put the clamp ring on the outer ring and the upper disc on the inner ring, and enter all eight M3 x 12 screws with nuts below, loose.
4. **Center the bearing.** Nothing in the drawn parts does it, because all plates around the bearing are flat. The four screws of the clamp ring leave 0.25 mm around the outer ring. Those of the discs leave 1.5 mm inside the inner ring. So measure with a caliper from the outer edge of the upper disc, 48.0 mm wide, to the edge of the inner ring, and make the distance alike all around. A ring turned to 44.9 mm outside, 6.0 mm high, with room for the four screws, does it better.
5. Tighten the discs, then the clamp ring. The discs must turn freely in the hole of the tower top, which leaves only 0.3 to 1.3 mm around the lower one.
6. With the tower sides on the deck and servo 19 at count 500, set the piece onto the shaft, two holes of the horn in line with the housing. Tighten the M3 x 6 of the shaft through the hole in the middle, then the four screws that hold the tower top on its sides.

If the bearing sits off the axis of servo 19, the shaft is bent sideways once in every turn. You see it when you turn the arm slowly by hand with the servo without power: it runs hard at one place.

How this is known: sizes and gaps worked out from the hole lists and the robot model. The order and the turned ring are proposals.

## Pins of the gripper

The seven pivots of the gripper have no servo and no bearing, so pins hold them. The robot model draws no pin, but it shows which layers each must join. They are counted here from the camera's side toward servo 24.

| Pivot | How many | Layers (mm) | Holes (mm) |
|---|---|---|---|
| right gear link on the gripper plate | 1 | link 3.0, gap 2.2, plate 1.5: together 6.7 | 3.2 and 3.2 |
| parallel link on the gripper plate | 2 | link 3.0, ring 2.0 with 0.1 of play, plate 1.5: together 6.7 | 3.0, 3.2 and 3.2 |
| gear link on its finger | 2 | link 3.0, two finger plates 6.0: together 9.0 | 3.2, 3.2 and 3.2 |
| parallel link on its finger | 2 | the same | 3.0, 3.2 and 3.2 |

The left gear link has no pin on the plate, because it sits on the horn of servo 24. All four links lie in one plane, so the teeth of the two gear links meet over their full 3.0 mm.

**Add a ring of 2.2 mm under the right gear link.** The model leaves that gap empty. Without a ring the link slides along its pin, and the teeth can slip past each other. The two drawn rings under the parallel links are 6.0 mm outside, 3.2 mm inside and 2.0 mm high.

For the pins take screws with a smooth shank of 3.0 mm and a lock nut, tightened so that the links just turn (proposal). The shank must be as long as the layers together, 6.7 or 9.0 mm, or the thread wears the holes.

How this is known: the places of the parts along the pins measured in the assembled robot model; the pins themselves are not known.

## Tolerances

The maker gives no tolerances, and the drawings hold none. A shop asks for them, so here are figures that follow from the play the parts have (proposal):

| What | Tolerance | Because |
|---|---|---|
| places of the holes for horns and housings | 0.1 mm | an M2 screw in a hole of 2.2 mm has 0.1 mm of play |
| diameter of round holes | 0 to +0.1 mm | a smaller hole stops the screw |
| angle of a bend | 0.5 degrees | a wall of 40 mm leans by 0.35 mm |
| inside width of a fork | 0 to +0.2 mm over the horns | a narrow fork does not go on; a wide one is pulled together by its screws |
| the two horn patterns of a fork on one line | 0.2 mm | otherwise the fork twists the two shafts against each other |
| outline and windows | 0.3 mm | nothing meets them |

Anodizing makes holes a few hundredths of a millimeter narrower. So let the shop drill to size after it, or add 0.05 mm.

How this is known: worked out from hole and screw sizes; not the maker's figures.

## Check your copy

These tests show whether the screws and pivots are right before the robot carries load.

| Test | Expected |
|---|---|
| Lay the bare HX-35H on the corrected bottom plate, toothed shaft down, on paper | all four holes lie over each other within 0.05 mm |
| Slide a caliper between housing and fork wall at both sides of each leg joint, horns tight | 4.0 mm on the toothed side and 4.5 on the other with the sold horns, or the two figures you measured on your own servo. The walls stand square, not pulled in |
| Push an M3 screw by hand through every hole that needs no thread | it falls through: panels, tower feet, shoulder foot and camera bracket are drilled 3.2 mm |
| Turn a joint of a leg through its whole range by hand, servo without power | no click and no scratching: a horn screw that is too long scrapes on the housing |
| Pull at the far end of each saddle and knee bracket on the toothed side | no gap opens: the M2 x 28 holds. An M2 x 4 in that hole turns without end |
| Turn the turntable by hand, servo 19 without power | the same light resistance over the whole turn |
| Push the right gear link along its pin | less than 0.2 mm of play, and the teeth stay in mesh |

How this is known: each test follows from a figure above; none was tried on a copy.

**Next:** [put the frame together](frame-and-legs.md#put-the-frame-together), or [control board circuit](control-board-circuit.md), the next piece to make.

## Open questions

The real screws, nuts and pins would replace every proposal on this page. What to look for is listed on [frame and legs](frame-and-legs.md#open-questions); only what belongs to this page alone stands here.

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **Screws into servo housings:** which screws hold a hip servo from below and a saddle on the front side, short or 28 mm long.
- TODO(teardown-measure): **Screws from sheet to sheet:** the four screws of one foot saddle: thread, length and width of the head, and whether a nut sits inside the saddle.
- TODO(teardown-photo): **Put the turntable together on the bench:** what holds the bearing in the middle, and whether the lower disc has nuts or threads.
- TODO(teardown-photo): **Pins of the gripper:** what fills the 2.2 mm between the right gear link and the plate.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): section 1.2.1
- [HX-35H product page](https://www.hiwonder.com/products/hx-35h) ([details](../overview/references.md#maker-hx-35h-product-page))
- [HX-35H 3-D model](https://drive.google.com/drive/folders/1_tpJxnGVpeM9kDzE4QAY48hutJIl4CJP#HX-35H.stp) ([details](../overview/references.md#maker-hx-35h-3d-model))
- [HX-12H 3-D model](https://drive.google.com/drive/folders/18tfe3FYh8atPqspz2GA8Oftxx52cNQA0#0_DS-LH8A_stp.stp) ([details](../overview/references.md#maker-hx-12h-3d-model))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
