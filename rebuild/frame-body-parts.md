<!--
title: "Frame: body parts"
description: "Drawings and hole lists of every plate of the body -- bottom plate, deck, panels, arm tower, turntable with its bearing, back wall and top plate, each with outline, bends and what screws into what."
part: rebuild
status: draft
order: 7
group: Hardware
-->
# Frame: body parts

The body holds the robot together: the six legs, the arm, the lidar, the battery and the circuit boards are all fixed to it. It is a flat box of two aluminum plates. The upper one, called the deck here, carries a tower for the arm in front and an open frame for the boards behind. You cut and bend the plates yourself and buy the bearing under the arm.

Take most care with the holes for the hip servos (the servos that swing the legs forward and back), because they set the place of every leg. And do not copy the drawings blindly: at [five places](#what-a-rebuild-should-not-copy) a part made exactly as drawn does not fit, or differs from the real robot.

The drawings and hole lists rest on the maker's published robot model, in which every plate is a body of its own. They were measured there with a program. No plate of a real robot has been measured and nobody has built these, so threads, nuts and the exact version of each plate are open. Two plates are missing from the model and are known from pictures only.

Read first: [how to read the drawings](frame-and-legs.md#read-the-drawings), on the main page of the frame.

The drawing shows where each part sits. Below is the box with the hip servos and the battery; on it stand the arm tower on the right and the room for the boards on the left.

![The body from the side: bottom plate, deck, panels, arm tower with turntable, back wall and top plate](../images/frame-body-parts/body-from-the-side.svg)

## How the body carries arm, boards and legs

Follow the weight of the arm on its way down to the legs. The arm stands on the upper disc of the turntable. This disc and a lower one clamp the inner ring of a thin ball bearing between them. The bearing's outer ring is clamped to the arm tower top. So the weight goes through the bearing into the tower, and servo 19 inside the tower only has to turn the lower disc.

Two tower sides take the load down to the deck, which also carries the lidar and, on standoffs (posts that keep one board above another), the boards. From the deck the load enters the housings of the six hip servos. Each housing is screwed to the deck above and to the bottom plate below, and from it the load goes on into the leg. Six bent panels join the two plates as well and close the box around its edge. The battery sits between the plates, in a bay that a cover closes from below.

This has three consequences:

- **The servo holes place the legs.** The plates hold the hip servos directly, so an error in their holes moves a whole leg.
- **The height of servo 19 matters.** If it stands too high, its horn (the disc on its shaft) lifts the inner ring and strains the bearing.
- **The box closes over some screws and plugs.** [Four things must be in](commissioning.md#6-assemble-the-robot) before deck and bottom plate are joined, among them the lidar and the display.

How this is known: worked out from the shapes in the maker's robot model ([Hiwonder's code](../overview/references.md#maker-code), folder
`src/simulations/rospider_description/meshes`, files `body/base_link.STL`).

## What you need

For the body you need sheet metal, one bearing and a few small parts; the [main page](frame-and-legs.md#what-you-need) gives the amounts for the whole frame. The screws are under [what is screwed to what](frame-and-legs.md#what-is-screwed-to-what).

| What | For |
|---|---|
| aluminum sheet, 1.5 mm | all plates, panels, tower parts and the lower disc |
| plate, 2 mm | the clamp ring |
| clear plate, 2 mm, most likely plastic (inferred) | the display window |
| thin ball bearing, 45 x 55 x 6 mm | the turntable |
| four posts, about 19.6 mm high (worked out, not tried) | servo 19, see [turntable](#turntable) |
| standoffs, cut to suit | the boards, see [two plates that the model lacks](#two-plates-that-the-model-lacks) |

## The parts of the body

This is what you make, with the finished size of each part and its weight in aluminum, so that you can cut the sheet and weigh the result. All plates and panels are 1.5 mm thick; the clamp ring and the display window are 2 mm. The right side panels have no row of their own, because they are the left ones turned over. The two arm tower sides are different parts.

<!-- BEGIN GENERATED table file=data/hardware/frame-parts.yaml columns=part,quantity,size_mm,mass_as_aluminum_g,use where=group:body -->
| Part | How many | Size (mm) | Mass if of aluminum (g) | What it does |
|---|---|---|---|---|
| Bottom plate | 1 | 219.3 x 134.2 x 1.5 | 58.0 | closes the body below; holds the six hip servos from below and carries the battery cover |
| Deck | 1 | 219.3 x 134.2 x 1.5 | 61.5 | the upper plate of the body; holds the hip servos from above, servo 19, the lidar, the control board and the computer |
| Battery cover | 1 | 99.2 x 64.1 x 7.5 | 21.5 | closes the battery bay; two flaps hold the pack |
| Front panel | 1 | 10.0 x 83.4 x 32.0 | 9.5 | front of the body, with the window of the display |
| Rear panel | 1 | 10.0 x 83.4 x 32.0 | 10.7 | rear end of the body |
| Rear side panel | 2 | 57.9 x 20.2 x 32.0 | 8.1 | side of the body between middle and rear hip; the right one is the same part turned over |
| Front side panel | 2 | 49.2 x 20.2 x 32.0 | 7.0 | side of the body between front and middle hip; the right one is the same part turned over |
| Arm tower side, left | 1 | 93.3 x 13.7 x 40.1 | 12.7 | carries the arm tower top above the deck |
| Arm tower side, right | 1 | 93.3 x 13.7 x 40.1 | 12.7 | mirror image of the left one, a part of its own |
| Arm tower top | 1 | 107.6 x 59.0 x 17.6 | 16.9 | carries the bearing of the turntable; its bent rear end carries the top plate |
| Back wall | 1 | 14.1 x 84.1 x 58.2 | 20.3 | closes the space of the electronics behind and carries the top plate |
| Top plate as the robot model draws it | 1 | 116.9 x 97.7 x 1.5 | 36.9 | covers the electronics and carries the voice device; the plate on the robot has a window that this drawing lacks |
| Display window | 1 | 2.0 x 37.7 x 21.2 | does not apply | clear or colored cover behind the window of the front panel |
| Lower turntable disc | 1 | 49.0 x 48.0 x 1.5 | 5.5 | sits on the horn of servo 19 and holds the inner ring of the bearing from below |
| Clamp ring of the turntable bearing | 1 | 65.0 x 65.0 x 2.0 | 6.3 | clamps the outer ring of the bearing on the arm tower top |
| Turntable bearing | 1 | 54.9 x 55.0 x 6.0 | does not apply | bought: thin ball bearing 45 x 55 x 6 |

- **Top plate as the robot model draws it:** The maker's assembly pictures show another top plate, with one large window in the middle (manual, chapter 1, pages 9 and 26). All sixteen holes of this drawing are in those pictures too, within 1 mm; one version has four more for a voice box.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

Together these parts weigh about 300 g in aluminum. Bending radii and the size of each flat blank are on [faces, bends and flat blanks](frame-faces-and-blanks.md#faces-bends-and-blanks).

### Read the hole lists

Each part below has a drawing and, if it has holes, a list of them. The letters in the list are the red letters in the drawing. All places are in millimeters in `base_link`, the coordinate frame of the body: x points ahead, y to the left and z up. Its zero height is the underside of the bottom plate.

Take row `A` of the bottom plate as an example. The entry `-92.57, +/-37.71; 114.73, +/-37.71` means four holes. Two lie 92.57 mm behind the origin and two 114.73 mm ahead of it, and each pair lies 37.71 mm to the left and to the right.

"Lines up with" names the part whose hole lies on the same line. "HX-35H housing" there means a hip servo. A part with several bent faces has a column with the number of the face; a flat part has only face 1. Cut every opening that is not round from the drawing, because the list gives only the middle of the smallest rectangle around it. Of the two sizes of an opening the smaller one comes first, whichever way the opening lies; the drawing shows the direction. The openings `J`, `K` and `L` of the deck, for example, all measure 16 mm along x.

How this is known: sizes, holes and volumes worked out from the robot model; the weights are the volumes times the density of aluminum.

## Plates

The two plates and the battery cover close the box above and below, with 32 mm between the plates. Bottom plate and deck have the same outer outline, mirrored about the x axis. Six notches in each take the ends of the hip servos: two at 45 degrees in front, two square ones in the middle and two at 45 degrees behind.

### Holes for the hip servos

**Do not drill these holes as drawn.** They do not match a servo exactly, in the model itself. Seen along the leg, the servo housing has its holes 10.25 mm to each side of the hip axis; only the far pair on its lower side, where the toothed shaft is, stands at 10.0 mm. Both plates have the pair near the shaft at 10.0 and 10.5 mm, and the far pair at 9.75 and 10.25 mm. So the whole pattern sits 0.25 mm to one side, and the deck's far pair is 0.5 mm too narrow.

A copy fits better with the servo's own figures (a proposal). The pairs lie 8.3 and 32.75 mm from the hip axis toward the middle of the body. Put them 10.25 mm to each side, the far pair of the bottom plate 10.0 mm, and drill all of them 2.4 mm. [The places in numbers](frame-screws-and-fits.md#holes-for-the-hip-servos-in-numbers) are worked out for every leg.

In the bottom plate these are the holes `B` and `C`. In the deck they are `D` and twelve of the sixteen holes `A`; the other four holes `A` are for the lidar.

### Bottom plate

The bottom plate closes the body from below. It is flat, without bends. Its large opening `E` is the battery bay, and the two holes `D` on the middle line take the screws of the battery cover.

![Bottom plate: flat faces and cross-sections with lettered holes](../images/frame-and-legs/bottom-plate.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,hole,count,places,meets where=drawing:bottom-plate notes=no -->
| Letter | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|
| A | round, 2.6 | 4 | -92.57, +/-37.71; 114.73, +/-37.71 | front panel, rear panel |
| B | round, 2.0 | 12 | -83.69, +/-37.69; -69.19, +/-52.18; 0.83, +/-65.24; 21.33, +/-65.24; 91.34, +/-52.18; 105.84, +/-37.69 | HX-35H housing |
| C | round, 2.2 | 12 | -66.22, +/-20.57; -52.08, +/-34.71; 1.08, +/-40.78; 21.08, +/-40.78; 74.23, +/-34.71; 88.37, +/-20.57 | HX-35H housing |
| D | round, 3.2 | 6 | -52.41, +/-45.69; -9.45, 0; -6.06, +/-52.69; 77.89, 0 | battery cover, rear side panel |
| E | opening, 63.1 x 76.3 | 1 | 34.22, 0 | does not apply |
| F | round, 3.0 | 4 | 28.21, +/-42.86; 65.79, +/-35.86 | front side panel |
<!-- END GENERATED -->

### Deck

The deck repeats the bottom plate without the battery bay and adds the holes for everything that stands on it. Four groups need a word before you cut: the openings, two sets of standoffs and the lidar.

![Deck: flat faces and cross-sections with lettered holes](../images/frame-and-legs/deck.svg)

#### Openings of the deck

Servo 19 hangs in the cross-shaped opening `H`. Its ears lie 19.9 mm above the deck on four posts that stand on the holes `E`; make the posts [0.3 mm shorter](#turntable) than that. Behind the servo are three windows for cables, `J`, `K` and `L`. Four smaller cable openings, `F`, `G`, `P` and `Q`, lie beside the corner hips. The eight long slots `O` lie over a [box that hangs under the rear half](../hardware/mechanical.md#size-and-mounting-of-boards-and-parts) in the model, most likely a loudspeaker of the Ultimate kit (inferred).

#### Standoffs of the black plate

The [black plate](#two-plates-that-the-model-lacks) carries the computer above the control board. The holes `M` form a rectangle of 86.0 x 58.0 mm twice, once 4.6 mm to the left of the middle line and once 4.6 mm to the right of it. That is the hole pattern of the Jetson Nano developer kit's board.

**The four long standoffs of the black plate stand on the left rectangle,** the rows y = -24.37 and y = 33.62 (inferred). The other rectangle would drive the two front standoffs into the control board. That board has a hole of 7.3 mm and a round cut-out for them, and these lie at y -24.4 and 33.3 when the board stands in the middle.

#### Standoffs of the control board

The control board stands on four short standoffs over the rear half of the deck, its narrow part ahead and its battery terminal to the robot's right. **The model draws no holes for them.** Drill four holes of 3.2 mm for M3 standoffs at x -6 and -43, y -45.75 and 45.75 (inferred: the place from one picture, within 1 mm; size and spacing, 37.0 x 91.5 mm, from the [board's own holes](control-board-circuit.md#holes)), and check them against your board first.

**Under the deck the two front holes are tight.** The tab of the rear side panel lies against the deck there, and its edge at y 48.7 is only 3.0 mm from the middle of the hole. The rear pair is free, with 3.9 mm to the upper edge of the panel. An M3 nut, 5.5 mm across its flats, fits in front if a flat side lies along the tab. The round head of an M3 screw may not, so try yours, or cut 1 mm off that edge of the two tabs (proposal). Nothing else touches the edge.

**The front edge of the board passes close behind servo 19.** The two rear posts of that servo, on the holes `E` at x 30.26, stand inside the cut of the board's front edge and at the same height as the board. With the four holes above, the floor of the cut lies at x 26.8 and its flanks beside the posts. From the middle of each post to the edge of the board remain 3.3 to 3.5 mm (worked out; the places are good to about 1 mm). So these posts may be 6 mm wide at most, with a flat side toward the board. A usual six-sided M4 post is 7 mm wide and touches it. Try board, deck and posts together before you drill the four holes.

#### Holes for the lidar

The lidar stands over the four holes `A` at x 87.41 and 115.61. Only two of them take a screw, as [fasten the lidar](lidar-and-camera-integration.md#fasten-the-lidar) explains.

#### All holes of the deck

The list holds every hole and opening of the deck, by the letters of the drawing.

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,hole,count,places,meets where=drawing:deck notes=no -->
| Letter | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|
| A | round, 2.0 | 16 | -83.69, +/-37.69; -69.19, +/-52.18; 0.83, +/-65.24; 21.33, +/-65.24; 87.41, +/-14.1; 91.34, +/-52.18; 105.84, +/-37.69; 115.61, +/-14.1 | HX-35H housing, lidar housing |
| B | round, 2.3 | 8 | -38.8, +/-44.3; -14.29, +/-44.3; 40.97, +/-27.96; 115.28, +/-27.96 | arm tower side, left, arm tower side, right, box under the deck |
| C | round, 2.6 | 4 | -92.57, +/-37.71; 114.73, +/-37.71 | front panel, rear panel |
| D | round, 2.2 | 12 | -66.22, +/-20.57; -52.08, +/-34.71; 1.08, +/-40.78; 21.08, +/-40.78; 74.23, +/-34.71; 88.37, +/-20.57 | HX-35H housing |
| E | round, 4.3 | 4 | 30.26, +/-4.99; 79.76, +/-4.99 | four posts, 19.6 high (0.3 less than the drawn gap), that carry the ears of servo 19 |
| F | opening, 7.0 x 14.0 | 1 | 73.63, 19.97 | does not apply |
| G | opening, 7.0 x 14.0 | 1 | 73.63, -19.97 | does not apply |
| H | opening, 33.2 x 41.9 | 1 | 55.01, 0 | opening for servo 19 |
| I | round, 3.0 | 4 | 28.21, +/-42.86; 65.79, +/-35.86 | front side panel |
| J | opening, 10.0 x 16.0 | 1 | 11.08, 28.43 | does not apply |
| K | opening, 16.0 x 34.8 | 1 | 11.08, 0 | does not apply |
| L | opening, 10.0 x 16.0 | 1 | 11.08, -28.42 | does not apply |
| M | round, 2.7 | 8 | -86.37, +/-33.62; -86.37, +/-24.37; -0.37, +/-33.62; -0.37, +/-24.37 | standoffs of the black plate, on the rows y -24.37 and 33.62; the rows -33.62 and 24.37 stay empty (inferred, see the text) |
| N | round, 3.2 | 6 | -93.57, +/-30.27; -52.41, +/-45.69; -6.06, +/-52.69 | back wall, rear side panel |
| O | slot, 1.9 wide, 62.0 long, upright in the drawing | 8 | -42.3, 0; -37.8, 0; -33.3, 0; -28.8, 0; -24.3, 0; -19.8, 0; -15.3, 0; -10.8, 0 | does not apply |
| P | opening, 7.0 x 13.6 | 1 | -51.6, 19.84 | does not apply |
| Q | opening, 7.0 x 13.6 | 1 | -51.6, -19.84 | does not apply |
<!-- END GENERATED -->

### Battery cover

The cover lies against the bottom plate from below and closes the bay. Two flaps, bent up by 90 degrees with an inside radius of 0.75 mm, stand 71.0 mm apart and keep the pack from sliding forward and back. Behind each flap is an opening for a finger, `B`. The four slots `C` show the label of the pack.

Two screws through the holes `A` hold the cover on the bottom plate, one in front and one behind. The holes of 3.2 mm in both plates suit M3 (the maker does not name the size).

![Battery cover: flat faces and cross-sections with lettered holes](../images/frame-and-legs/battery-cover.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,hole,count,places where=drawing:battery-cover notes=no -->
| Letter | Hole (mm) | How many | Middle, right and up (mm) |
|---|---|---|---|
| A | round, 3.2 | 2 | -9.45, 0; 77.89, 0 |
| B | opening, 10.0 x 32.3 | 2 | 0.06, 0; 68.38, 0 |
| C | slot, 4.2 wide, 20.2 long, upright in the drawing | 4 | 18.22, +/-15.99; 50.22, +/-15.99 |
<!-- END GENERATED -->

How this is known: worked out from the robot model. The standoffs and the place of the control board come from pictures, named under [two plates that the model lacks](#two-plates-that-the-model-lacks). The four holes for the control board and the choice of the left rectangle are inferred.

## Panels around the body

Six panels close the box between the plates: one in front, one behind and two on each side. Each has tabs, bent by 90 degrees, that lie against the inside of both plates and are screwed to them. Notches of about 1 mm beside each tab keep the bend from tearing the panel.

### Front panel

The front panel shows the [display](small-devices-integration.md#place-and-fixing) through its window `A`. The two holes `B` hold the display and the window plate behind it. Four tabs, inside radius 0.75 mm, point to the rear. The curved cut-outs at both ends leave room for the hip servos.

![Front panel: flat faces and cross-sections with lettered holes](../images/frame-and-legs/front-panel.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:front-panel notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | opening, 11.5 x 34.5 | 1 | 0, 21.04 | window of the display |
| B | 1 | round, 4.1 | 2 | -8, 11.59; 8, 11.59 | display module, display spacer, display window, nut of the display |
| C | 2 | round, 3.2 | 1 | 114.73, 37.72 | deck |
| D | 3 | round, 3.2 | 1 | 114.73, -37.71 | bottom plate |
| E | 4 | round, 3.2 | 1 | 114.73, 37.72 | bottom plate |
| F | 5 | round, 3.2 | 1 | 114.73, -37.71 | deck |
<!-- END GENERATED -->

### Display window

The display window is a plate of 2 mm behind the window of the front panel, held by the same two screws as the display. Most likely it is clear plastic (inferred from its place). On each screw follows a spacer of the same thickness, 7 mm in diameter, and then the
[display](small-devices-integration.md#place-and-fixing).

![Display window: flat faces and cross-sections with lettered holes](../images/frame-and-legs/display-window.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,hole,count,places,meets where=drawing:display-window notes=no -->
| Letter | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|
| A | round, 4.1 | 2 | -8, 11.59; 8, 11.59 | display module, display spacer, front panel, nut of the display |
<!-- END GENERATED -->

### Rear panel

The rear panel has the shape of the front panel, turned the other way. Its tabs have holes of 2.6 instead of 3.2 mm, and its openings are six round holes and an upright slot, through which cables could leave. Nothing is fixed to them in the model.

![Rear panel: flat faces and cross-sections with lettered holes](../images/frame-and-legs/rear-panel.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:rear-panel notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | round, 4.0 | 6 | -16, 9.52; -16, 17.52; -16, 25.52; 16, 9.52; 16, 17.52; 16, 25.52 | nothing in the robot model |
| B | 1 | slot, 4.0 wide, 16.0 long, upright in the drawing | 1 | 0, 17.52 | nothing in the robot model |
| C | 2 | round, 2.6 | 1 | -92.57, -37.71 | deck |
| D | 3 | round, 2.6 | 1 | -92.57, 37.72 | bottom plate |
| E | 4 | round, 2.6 | 1 | -92.57, 37.72 | deck |
| F | 5 | round, 2.6 | 1 | -92.57, -37.71 | bottom plate |
<!-- END GENERATED -->

### Rear side panel

The rear side panel runs from the rear hip to the middle one. It is bent once by 45 degrees along an upright line, inside radius 0.5 mm, so that it follows the edge of the plates. The four tabs have an inside radius of 0.5 mm. Make two alike: turned over, the part is the right panel. The list gives the places of the left one.

![Rear side panel: flat faces and cross-sections with lettered holes](../images/frame-and-legs/side-panel-rear-left.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:side-panel-rear-left notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 3 | round, 3.2 | 1 | -6.06, 52.7 | deck |
| B | 4 | round, 3.2 | 1 | -6.06, 52.7 | bottom plate |
| C | 5 | round, 3.2 | 1 | -52.41, 45.7 | bottom plate |
| D | 6 | round, 3.2 | 1 | -52.41, 45.7 | deck |
<!-- END GENERATED -->

### Front side panel

The front side panel closes the side between the front and the middle hip. It is made like the rear side panel, but it is shorter and has the 45 degree bend at the other end. Turned over, it is the right panel, so make two alike here too.

![Front side panel: flat faces and cross-sections with lettered holes](../images/frame-and-legs/side-panel-front-left.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:side-panel-front-left notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 3 | round, 3.2 | 1 | 28.21, 42.86 | deck |
| B | 4 | round, 3.2 | 1 | 65.79, 35.86 | bottom plate |
| C | 5 | round, 3.2 | 1 | 28.21, 42.86 | bottom plate |
| D | 6 | round, 3.2 | 1 | 65.79, 35.86 | deck |
<!-- END GENERATED -->

How this is known: worked out from the robot model. That the display window is clear plastic is inferred.

## Arm tower

On the closed box stands the arm tower. It lifts the turntable 41.6 mm above the deck, so that the arm swings over the lidar. It is two side plates and a top plate, and servo 19 stands inside it.

### Arm tower side, left

Each side stands on the deck with two feet, bent inward by 90 degrees (inside radius 1.5 mm). Above the upright wall the plate leans inward by 29 degrees from the vertical. Then a strip 7 mm wide lies level under the tower top. These two bends have an inside radius of 0.75 mm.

The front half is cut open so that the lidar sees to the side. The arc and the two bays in the level strip leave room for the outer ring of the bearing and its nuts.

![Arm tower side, left: flat faces and cross-sections with lettered holes](../images/frame-and-legs/arm-tower-side-left.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:arm-tower-side-left notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | opening, 3.5 x 14.9 | 1 | 101.88, 48.38 | does not apply |
| B | 1 | opening, 5.6 x 12.4 | 1 | 84.45, 51.11 | does not apply |
| C | 1 | opening, 9.6 x 15.5 | 1 | 72.45, 58.68 | does not apply |
| D | 3 | round, 3.2 | 2 | 32.93, 25.23; 118.27, 25.23 | arm tower top |
| E | 4 | round, 3.0 | 1 | 40.97, 27.96 | deck |
| F | 5 | round, 3.0 | 1 | 115.28, 27.96 | deck |
<!-- END GENERATED -->

### Arm tower side, right

The right side is the mirror image of the left one. It has to be bent the other way, so it is a part of its own. Its holes are those of the left side with y negative in the rows `D`, `E` and `F`.

<details>
<summary>Drawing and hole list of the right arm tower side, 6 rows</summary>

![Arm tower side, right: flat faces and cross-sections with lettered holes](../images/frame-and-legs/arm-tower-side-right.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:arm-tower-side-right notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | opening, 3.5 x 14.9 | 1 | 101.88, 48.38 | does not apply |
| B | 1 | opening, 5.6 x 12.4 | 1 | 84.45, 51.11 | does not apply |
| C | 1 | opening, 9.6 x 15.5 | 1 | 72.45, 58.68 | does not apply |
| D | 3 | round, 3.2 | 2 | 32.93, -25.22; 118.27, -25.22 | arm tower top |
| E | 4 | round, 3.0 | 1 | 40.97, -27.96 | deck |
| F | 5 | round, 3.0 | 1 | 115.28, -27.96 | deck |
<!-- END GENERATED -->

</details>

### Arm tower top

The arm tower top is a level plate that carries the bearing. The lower disc of the turntable sits in its hole `D` of 50.6 mm. The rear end is bent up by 72 degrees and then level again, 16.15 mm higher, where it carries the front edge of the top plate (inside radius of both bends 0.75 mm). The slot and the small triangle in front show the direction straight ahead.

**Move the rear pair of holes `A`, at x = 32.93.** It misses the holes of the two sides by 1.0 mm in the model itself: 24.22 mm from the middle line here, 25.23 mm in the sides. An M3 screw does not pass. Drill this pair at y = 25.23 and -25.23, like the front pair (a proposal; which part the maker corrected is not known).

![Arm tower top: flat faces and cross-sections with lettered holes](../images/frame-and-legs/arm-tower-top.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:arm-tower-top notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | round, 3.2 | 8 | 32.93, +/-24.22; 41.05, +/-16.77; 88.97, +/-16.77; 118.27, +/-25.22 | arm tower side, left, arm tower side, right (the pair at 32.93 misses their holes by 1.0, see the text), clamp ring of the turntable bearing |
| B | 1 | triangle, 3.2 x 3.4, a mark that shows a direction | 1 | 117.17, 0.27 | does not apply |
| C | 1 | slot, 1.9 wide, 16.4 long, across in the drawing | 1 | 104.76, -0.06 | does not apply |
| D | 1 | round, 50.6, with two small notches | 1 | 65.52, 0.05 | does not apply |
| E | 2 | opening, 10.3 x 43.9 | 1 | 0, 71.66 | does not apply |
| F | 3 | round, 3.2 | 2 | 18.62, +/-25.5 | top plate as the robot model draws it |
<!-- END GENERATED -->

How this is known: worked out from the robot model. The new place of the rear pair of holes in the tower top is a proposal.

## Turntable

The arm turns on the tower top, carried by the ball bearing. Servo 19 stands upright below it. The drawing shows which parts turn (blue) and which stand still (gray), with the bearing between them.

![The turntable cut through its axis: horn, two discs, bearing, clamp ring and arm tower top](../images/frame-body-parts/turntable-cut-through-the-axis.svg)

The inner ring turns with the two discs and the arm. The outer ring stands still between tower top and clamp ring. The table lists the same parts from below to above, with their heights as drawn; all lie around the axis x = 65.01, y = 0.

| Part | z in `base_link` (mm) | What it does |
|---|---|---|
| horn of servo 19 | 69.9 to 75.4 | holds the lower disc, with four screws on a circle of 14 mm |
| lower disc | 75.1 to 76.6 | holds the inner ring of the bearing from below |
| arm tower top | 75.1 to 76.6 | holds the outer ring of the bearing from below |
| bearing, 45 x 55 x 6 mm | 76.6 to 82.6 | carries the arm and lets it turn |
| clamp ring | 82.6 to 84.6 | holds the outer ring from above, four M3 screws into the tower top |
| [upper disc](frame-arm-parts.md#upper-turntable-disc) of the arm | 82.6 to 84.6 | holds the inner ring from above, four screws through both discs |

**Do not take the first two rows as they are.** In the model the horn of servo 19 reaches 0.3 mm into the lower disc, which no real part can do. If the horn stood that high, it would lift the inner ring and strain the bearing. So the servo must sit 0.3 mm lower than drawn. Use posts of 19.6 mm in place of 19.9 mm, or 19.5 mm with a thin washer (worked out, not tried). Measure your horn on its servo first.

HAZARD: Turn the arm by hand only while servo 19 has no power, because a servo that holds its position resists your hand with full force.

When all is screwed together, turn the arm by hand. If it runs hard, the servo is too high, or the bearing sits off the axis: no drawn part centers it. [Put the turntable together on the bench](frame-screws-and-fits.md#put-the-turntable-together-on-the-bench) tells how to center it and why the order matters.

The maker's pictures show the upper side: four black screws with round heads in the clamp ring, and four like them that hold the two discs together.

### Lower turntable disc

The lower disc joins the horn to the inner ring. It is nearly round, 48 to 49 mm across, and it must pass through the 50.6 mm hole of the tower top. The four small holes `C` fit the horn of servo 19. The four holes `A` at x 47.27 and 82.74 take the screws from the [upper disc](frame-arm-parts.md#upper-turntable-disc). Cables could pass through the two curved openings `B`.

![Lower turntable disc: flat faces and cross-sections with lettered holes](../images/frame-and-legs/turntable-disc-lower.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,hole,count,places where=drawing:turntable-disc-lower notes=no -->
| Letter | Hole (mm) | How many | Middle, right and up (mm) |
|---|---|---|---|
| A | round, 3.2 | 8 | 47.27, +/-8.19; 60.06, +/-4.95; 69.96, +/-4.95; 82.74, +/-8.19 |
| B | opening, 9.8 x 22.5 | 2 | 65.01, +/-16.18 |
| C | round, 2.3 | 4 | 58.01, 0; 65.01, +/-7; 72.01, 0 |
| D | round, 9.0 | 1 | 65.01, 0 |
<!-- END GENERATED -->

### Clamp ring of the turntable bearing

The clamp ring keeps the outer ring of the bearing down on the tower top. It is flat, 65.0 mm outside and 52.0 mm inside. The bearing is 55 mm wide outside, so the ring covers its outer 1.5 mm all around.

![Clamp ring of the turntable bearing: flat faces and cross-sections with lettered holes](../images/frame-and-legs/bearing-ring.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,hole,count,places,meets where=drawing:bearing-ring notes=no -->
| Letter | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|
| A | round, 52.0 | 1 | 65.01, 0 | does not apply |
| B | round, 3.2 | 4 | 41.05, +/-16.77; 88.97, +/-16.77 | arm tower top |
<!-- END GENERATED -->

### Turntable bearing

The bearing carries the whole arm. Buy it. The model draws it as one ring without holes, 45.0 mm inside, 55.0 mm outside and 6.0 mm high. A replacement must keep all three sizes. They are a common size, sold under the number 6709 (inferred from the size; the number on the real bearing has not been read).

![Turntable bearing: flat faces and cross-sections with lettered holes](../images/frame-and-legs/bearing.svg)

How this is known: heights and sizes worked out from the robot model; the screws seen in the maker's pictures, listed under [what is screwed to what](frame-and-legs.md#what-is-screwed-to-what). The lower place of servo 19 is worked out and was not tried on the robot.

## Rear frame and top plate

Behind the tower the boards stand in the open space between deck and top plate. It is 57.7 mm high and open to the left and right, where all sockets are. A back wall and the bent end of the tower top carry the top plate. Two more plates stand between the boards.

### Back wall

The back wall closes the space behind and holds up the rear edge of the top plate. Its foot is bent forward by 90 degrees and lies on the deck. The upright part is 84.1 mm wide. Its outer face lies at x = -100.57, 2.0 mm behind the rear edge of the deck, and reaches from z 37.3 to 77.9. The lower corners are cut off at about 45 degrees, because the foot is only 66.5 mm wide. Above z 77.9 the wall leans forward by 18 degrees. Two ears at the top lie level under the top plate. The inside radius of all bends is 0.75 mm. The six slots let air through.

![Back wall: flat faces and cross-sections with lettered holes](../images/frame-and-legs/back-wall.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,face,hole,count,places,meets where=drawing:back-wall notes=no -->
| Letter | Face | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|---|
| A | 1 | slot, 4.1 wide, 20.1 long, across in the drawing | 2 | -15.95, 57.53; 15.95, 57.53 | does not apply |
| B | 1 | slot, 4.1 wide, 20.0 long, across in the drawing | 4 | -15.95, 49.53; -15.95, 65.53; 15.95, 49.53; 15.95, 65.53 | does not apply |
| C | 3 | round, 3.2 | 2 | -93.57, +/-30.27 | deck |
| D | 4 | round, 3.2 | 1 | -89.44, -39.04 | top plate as the robot model draws it |
| E | 5 | round, 3.2 | 1 | -89.44, 39.04 | top plate as the robot model draws it |
<!-- END GENERATED -->

### Top plate as the robot model draws it

The top plate covers the boards. It is flat and lies on the two ears of the back wall and the bent end of the arm tower, held at the holes `A`.

**The real one looks different in the middle.** The maker's pictures show one large rounded window over the heat sink of the computer, where this drawing has the two slots `D`. Cut the window, because the heat of the computer leaves through it. The pictures show two versions. Both have all sixteen round holes of this drawing at the same places, and they differ in the window:

| Version | Window in `base_link` (mm) | Four more holes |
|---|---|---|
| for the WonderEcho Pro (a voice device), the kit of the examined robot | x -57 to -22, y -29 to 29, corners rounded with about 8 | M4 at x -54 and -22, y -32 and 32 |
| in the pictures without a voice device | x -73 to -7, y -23 to 23 | none |

These figures are good to about 1 mm. The box of the WonderEcho Pro is fixed on the four further holes with M4 x 10 screws from above, so the holes hold a thread, cut or in a pressed nut (inferred). For a copy drill them 3.3 mm and cut the M4 thread into the plate, or drill 4.5 mm and put a nut below (proposal). In 1.5 mm of sheet the thread has only two turns, so tighten it gently.

The holes `B` take a six-microphone array, the voice device of the Ultimate kit, with M4 x 16 screws. They are drawn 3.4 mm wide, which is about the size drilled for an M4 thread (inferred). Nothing is seen in the holes `C`.

![Top plate as the robot model draws it: flat faces and cross-sections with lettered holes](../images/frame-and-legs/top-plate.svg)

<!-- BEGIN GENERATED table file=data/hardware/frame-holes.yaml columns=letter,hole,count,places,meets where=drawing:top-plate notes=no -->
| Letter | Hole (mm) | How many | Middle, right and up (mm) | Lines up with |
|---|---|---|---|---|
| A | round, 3.2 | 4 | -89.44, +/-39.04; 18.62, +/-25.5 | arm tower top, back wall |
| B | round, 3.4 | 4 | -89.69, +/-24; 10.29, +/-24.06 | six-microphone array |
| C | round, 2.3 | 8 | -81.94, +/-23.08; -81.94, +/-7.08; -1.94, +/-23.08; -1.94, +/-7.08 | nothing in the robot model |
| D | slot, 9.1 wide, 46.3 long, upright in the drawing | 2 | -69.17, 0; -9.51, 0 | does not apply |
<!-- END GENERATED -->

### Room under the arm

The arm can lean back over the top plate, so what stands on the plate must stay below it. The table gives the free height over the bare plate, whose upper side is at z 94.2:

| Pose of the arm, turntable straight ahead | Free height (mm) | Lowest part over the plate |
|---|---|---|
| the pose after a start: servos 20, 21 and 22 at 720, 130 and 150 | 45.6 | first arm box, over the front edge |
| straight and level to the rear: 875, 500 and 500 | 17.2 | both arm boxes, over the whole length |

A little beyond level the straight arm [meets the plate itself](frame-and-legs.md#move-every-joint-by-hand). The housing of the six-microphone array is 22.8 mm high, so the arm meets it before it is level.

How this is known: worked out from the shapes and joints of the robot model, within about 1 mm; not measured on a robot. The pose after a start is from the [stored motions](../api/stored-motions.md).

### Two plates that the model lacks

The maker's pictures show two more plates between deck and top plate, both black. One carries the computer, the other the antennas of the radio card.

**The black plate under the computer** keeps the computer clear of the plugs on the control board. It is about 94 x 76 mm, with rounded corners and two windows of about 30 x 48 mm, one behind the other. It can be drawn again from the pictures within about 2 mm. Its thickness is not known.

The plate has two rectangles of holes, each 86.0 x 58.0 mm, 9.25 mm apart across the robot. One is for the four long standoffs that rise from the deck. The other is for the four short ones that carry the computer. So the computer stands 9.25 mm farther to the left than the long standoffs, not over the second rectangle of the deck. The places are in `base_link`:

| What | x (mm) | y (mm) |
|---|---|---|
| Outline | -91 to 3 | -29 to 47 |
| Four holes over the long standoffs, screws from above | -86.4 and -0.4 | -24.4 and 33.6 |
| Four short standoffs for the computer, each held from below by a nut | -86.4 and -0.4 | -15.1 and 42.9 |
| Front window | -38.5 to -8 | -15 to 33 |
| Rear window | -79 to -49 | -15 to 33 |
| Four small holes for a Raspberry Pi in place of the Nano | -68 and -19 | -20 and 38 |

The upper side of the plate lies about 21 mm above the deck. The long standoffs are about 18 mm and the short ones about 8 mm long (worked out from one picture, within 3 mm). Cut them to suit: under the plate stand the plugs of the control board, and above it 36.7 mm remain below the top plate for short standoffs, computer and heat sink.

**The antenna plate** is a narrow strip across the rear end of the computer. It has two holes for M2.5, 58.0 mm apart, and stands on the two standoffs that hold the rear edge of the computer. The pictures do not show it well enough to draw it again, so make it to fit your boards, and keep metal away from the antennas.

How this is known: back wall and the drawn top plate from the robot model. The large window of the top plate, the standoffs and the place of the control board were read off pictures in the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) pages 9, 10 and 26 and
the [installation guide](../overview/references.md#maker-control-board-installation-guide) pages 3 and 5. The view of each picture was computed from holes whose places the model gives, and the other places were read off with it.
That the long standoffs stand on the left rectangle follows from this: with the right one the screws in the picture would lie at the height of the deck, not on the plate.

## Limits of these drawings

Three things about the real parts cannot be read from the drawings.

- **They come from one computer model, not from a part.** The model is flat triangles, so every place is good to about 0.05 mm, but a real plate may be another version. [What the pictures of the real robot confirm](frame-and-legs.md#how-far-the-model-can-be-trusted) is listed on the main page.
- **Tapped, pressed or plain?** A hole is drawn as a plain cylinder. Whether its thread is cut into the sheet or sits in a pressed nut cannot be seen.
- **Bends are drawn sharp** in the parts whose cross-section shows a short slanted step instead of an arc. Use the inside radius in the [table of faces and bends](frame-faces-and-blanks.md#faces-bends-and-blanks), which also tells on which side of each face the metal lies.

## Check your copy

Do the first three tests before you drill or bend, with the parts laid over each other on paper or in your drawing program. The other three need the assembled frame. The main page has [all tests of the frame](frame-and-legs.md#check-your-copy); these concern the body:

| Test | Expected |
|---|---|
| Lay panels, battery cover, back wall, tower sides and top plate on their neighbors | all common holes lie over each other within 0.05 mm |
| Lay the arm tower top on its sides | the rear pair fits once it is drilled at 25.23 mm |
| Lay the outline of your control board on the deck, its corner holes on the four new ones, and draw the posts of servo 19 and the two front long standoffs at their full width | [no post touches the board](#standoffs-of-the-control-board), and at least 0.3 mm stay free |
| Hip axis to hip axis across the body: front, middle, rear | 101.3, 147.1 and 102.0 mm |
| Underside of the battery cover to the upper side of the deck | 36.5 mm |
| Turn the arm by hand, servo 19 without power | it turns with little force and has no play up and down |

How this is known: the measures are worked out from the robot model; nobody has made these tests on a copy.

## What a rebuild should not copy

If you follow the drawings and lists to the letter, you copy five faults or differences of the model. Each is explained at its part:

- **The holes for the hip servos** do not match the servo. Use [the servo's own pattern](#holes-for-the-hip-servos).
- **The holes for front, rear and front side panels and for the tower feet** are 2.6 or 3.0 mm wide, and no M3 screw passes. [Drill them wider](frame-screws-and-fits.md#what-to-change-before-you-cut).
- **The rear pair of holes in the arm tower top** misses the tower sides. Drill it [1.0 mm farther out](#arm-tower-top).
- **The posts of servo 19** are 0.3 mm too high for the [turntable](#turntable).
- **The middle of the top plate** has two slots where the real one has [a window](#top-plate-as-the-robot-model-draws-it).

The model also lacks things that you must add: the holes for the [standoffs of the control board](#standoffs-of-the-control-board) and [two plates](#two-plates-that-the-model-lacks) between the boards.

What it must copy to work with the bought parts and the programs: the places of the hip axes, the place and forward direction of the lidar, all three sizes of the bearing, and both hole patterns of the black plate. Leave room under that plate for the plugs of the control board.

**Next:** [leg parts](frame-leg-parts.md), which go onto the hip servos, or back to [how everything goes together](frame-and-legs.md#put-the-frame-together).

## Open questions

These gaps change screws, finish and the places of the boards, not the shape of the parts drawn in the model.

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-measure): **Plates:** lay the deck and the bottom plate on paper, draw round them, and measure the spacing of the holes `M`, which of them are used, and of the four standoffs of the control board from the edges.
- TODO(teardown-measure): **Rear frame and top plate:** size and place of the window in the top plate and of the eight M4 holes, inner and outer.
- TODO(teardown-photo): **Turntable:** the number on the bearing, and whether clamp ring and tower top hold threads or nuts.
- TODO(teardown-photo): **Plates:** the underside of the deck: is there a box with four ears behind the battery, and what is it.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code)): src/simulations/rospider_description/meshes/body/base_link.STL
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): pages 9, 10 and 26
- [Hiwonder's computer installation guide](https://drive.google.com/drive/folders/1HM3E9xxl7PZJHqrnvMKtVOu6GwA3-yYU#ROSpider%20Controller%20Installation%20Guide.pdf) ([details](../overview/references.md#maker-control-board-installation-guide)): pages 3 and 5

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
