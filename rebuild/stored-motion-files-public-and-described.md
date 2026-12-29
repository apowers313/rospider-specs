<!--
title: "Stored motion files: public copies and stairs"
description: "How to get sixteen more of the stored motions -- seven motions made exactly from the maker's openly licensed files, with the recipe, and the stair motions described by what they do."
part: rebuild
status: draft
order: 60
group: The robot programs
-->
# Stored motion files: public copies and stairs

A [stored motion](stored-motion-files.md) makes the robot dance, lunge or climb by a list of positions for all 24 servos, taken one after the
other from a file. Sixteen of the robot's 60 are told here and not on the page of the other files. Eight have public
copies in the maker's code for two of its other robots: you convert seven, and leave out the eighth. For the other eight, mostly stair
climbing, no public copy was found, so you make your own versions from a description. Remember one consequence: the maker's programs ask
for only three of the sixteen, `twist`, `attack` and `forward_flutter`, and all three can be made exactly.

This page rests on the maker's files for all three robots, opened and compared, and on the conversion below, run on a computer. Nobody
has watched these motions, so what they look like is worked out from the stored positions. The rows of the other eight are described and not
listed, because this spec does [not copy](../NOTICE.md#material-that-belongs-to-others) what exists only on the robot's storage. Read first:
[stored motion files](stored-motion-files.md), for the file format and the player.

<!-- BEGIN GENERATED hazards id=stored-motion-of-another-robot form=short -->
- HAZARD: The stored motion `wave_and_grip` sends legs and arm to positions meant for another robot. ([full text](../api/walking.md#play-a-stored-motion))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=stored-motion-stop-jumps form=short -->
- HAZARD: The name `stop` on `/controller/run_actionset` makes all legs and the arm jump to the start pose within 0.2 seconds. ([full text](../api/walking.md#play-a-stored-motion))
<!-- END GENERATED -->

- **Play a motion you made on a stand first,** with all feet free and hands clear, because nobody knows yet how it behaves on the floor.

The drawing shows where the sixteen files come from. Only the upper way ends in a file that you can prove to be the robot's own.

```mermaid
flowchart LR
  jet[("JetHexa code:<br/>7 files, legs only")] -->|"add the arm,<br/>adapt 2 files"| exact["7 exact motions,<br/>proven by the content check"]
  text["Descriptions<br/>on this page"] -->|"work out<br/>your own rows"| own["8 motions of your own,<br/>judged only on a stand"]
  spider[("SpiderPi Pro code:<br/>wave_and_grip")] -->|"fits<br/>another robot"| out["1 motion to leave out"]
```

## How a public file becomes the robot's motion

Follow `left_move`, one step to the left. The maker's code for its older six-legged robot, the JetHexa, holds a file of the same name. It has four rows,
one for each step of the motion. A row holds a time and 18 positions, one for each servo of the six legs. The ROSpider's legs
have the same servo numbers, so the 18 positions fit as they are.

The ROSpider also has an arm, so its files hold 24 positions in a row. You therefore append six more to every row, always the same six, which hold the arm in
one pose. Then you write the four rows into a new file and work out its content check, a number that depends on every time and every position. It is
the number of the robot's own file, so the two motions are equal.

This has two consequences:

- **An exact copy can be proven without a robot.** If the check is equal, the rows are the original's.
- **A motion made from a description never gives the check of the original.** It need not, because no program looks at the check.

How this is known: Hiwonder's files on both sides, opened and compared, and the conversion run on a computer.

## What you need

The conversion needs a computer with Python and two downloads. No robot and no ROS is involved until you play the result.

| What | Which one | Used for |
|---|---|---|
| [JetHexa code](../overview/references.md#maker-jethexa-source) | branch `jetson_nano`, commit a5f6dea, folder `ActionSets`; MIT license | seven motions |
| [SpiderPi Pro code](../overview/references.md#maker-spiderpi-pro-source) | branch `main`, commit 06c632e, folder `action_groups`; MIT license | only `wave_and_grip`, which you can do without |
| Python 3 with its own module `sqlite3` | 3.10 on the robot | reading and writing the files |
| The [checking program](stored-motion-files.md#check-your-copy) | on the page about stored motion files, with the table of all content checks | comparing your file with the robot's |

How this is known: Hiwonder's files; the commits are those read on 2026-12-29.

## Legs, stances and places in this text

The rest of the page speaks of legs, stances and places of the feet, so here are the words for them. They are explained in full under
[how a leg position is written](stored-motion-files.md#how-a-leg-position-is-written-here).

- **Legs:** `LF`, `LM` and `LR` are left front, left middle and left rear; `RF`, `RM` and `RR` are the right ones. Group A is LF, LR and RM; group B is LM, RF and RR.
- **Counts:** a servo is told its position as a number from 0 to 1000. One count is 0.24 degrees, and 500 is the middle.
- **H, U and K:** the counts by which hip, upper leg and lower leg stand away from 500, with signs that mean the same on both sides. A positive H swings the foot forward, a positive U
  lifts it, and a positive K swings it outward.
- **Stances:** work, low and middle are positions of all six legs with H = 0; the full page gives their U and K.
- **Usual arm pose:** 500, 720, 130, 150, 500, 500 for servos 19 to 24.

Some descriptions give the place of a foot in place of counts: its distance from the hip axis and its height against the axis of the upper leg. The drawing shows both on
one leg, in the work stance and in the two extremes of the motion `twist`.

![One leg from the side in three positions, with the distance of the foot from the hip axis and its height below the upper leg axis](../images/stored-motion-files-public-and-described/distance-and-height-of-a-foot.svg)

To turn a place into counts, search U and K with the two formulas on that [page](stored-motion-files.md#how-a-leg-position-is-written-here). Two solutions fit each place; take the one with the knee up
and outward, as in every stance there.

How this is known: worked out from Hiwonder's files with the lengths of the walking code; which way a sign moves the foot was not seen.

## Motions taken from openly licensed files

Convert each file you want in these five steps. The original motion serves as the test, so you see at once whether a step went wrong.

1. Open the public file and read its rows in order. Leave out the step number, and keep the next 19 values of each row: the time and servos 1 to 18.
2. Append 500, 720, 130, 150, 500, 500 to every row. This is the usual arm pose.
3. For `twist` and `attack`, make the change that the table names.
4. Write [a new file](stored-motion-files.md#making-a-file) with these rows.
5. Compare its [content check](stored-motion-files.md#check-your-copy) with the one listed there. They must be equal.

The table names the public file for each motion. Five of the seven need nothing but the arm.

| File | Rows | Public file | What to do beyond adding the arm |
|---|---|---|---|
| `left_move`, `right_move` | 4 each | JetHexa, same name | nothing |
| `forward_flutter`, `back_flutter` | 7 each | JetHexa, same name | nothing |
| `twist_f` | 10 | JetHexa, same name | nothing |
| `twist` | 25 | JetHexa, same name; that file has 38 rows | take only its rows 2 to 24; put a row of 500 ms with the work stance and the usual arm pose before and after them |
| `attack` | 19 | JetHexa, same name | put in the times and the two limits given under [gestures](stored-motion-files.md#gestures) |

This recipe gave the robot's motions value for value, for all seven.

**Leave out `wave_and_grip`.** Its 41 rows are the same file as in the folder `action_groups` of the SpiderPi Pro code, so you could simply copy it. But it is
[made for another robot](../api/walking.md#play-a-stored-motion), and no program of the maker's asks for it.

The JetHexa folder is also the public source, under the MIT license, of most motions that are written out on the [other page](stored-motion-files.md). It holds
the poses `0`, `01`, `body_1`, `stand_flip`, `stand_high`, `stand_low` and `stand_middle`, the walking cycles, `clap`, `kick` and `twist_l`. The pose `0` there needs 500
for all six arm servos instead of the usual arm pose. Its `wave` and `stepping` stand in another stance than the robot's, so they are [versions of the same gestures](stored-motion-files.md#wave-and-stepping) and no check.

How this is known: Hiwonder's files on both sides, opened and compared, and the conversion run on a computer.

## The same seven motions in words

If you cannot use the public files, make your own versions from this section, and try them on a stand first. The numbers are rounded, so your
files will not have the content checks of the originals. No position differs from the original's by more than 16 counts, which is 4 degrees. Use the usual arm pose in every row.

Three of the seven are asked for by programs, so make these first: `twist`, `attack` and `forward_flutter`. The lunges and `twist_f` start with H 0, U 275, K -275 on
every leg, a low stance with the feet close to the body, and `attack` with nearly the same. In the tables a leg keeps its position until a row names it again, and "same" means the value of the row before.

### `attack`

It is played on the hand sign "rock" and by a button of the phone app. The middle legs step forward to stand on (rows 2 to 4). Then the front legs, held high at the "wind-up" H 193, U 400, K -275, strike outward by the lower
leg and return. The rear legs stand still at H 0, U 278, K -278 all the time:

| Row | Legs | H, U, K | Time (ms) |
|---|---|---|---|
| 1 | all | 0, 278, -278 | 1000 |
| 2 | LM, RM | same, 352, same | 300 |
| 3 | LM, RM | 190, same, same | 400 |
| 4 | LM, RM | same, 90, -125 | 500 |
| 5 | LF, RF | the wind-up | 400 |
| 6, 8 | LF, RF | same, 84, 327 | 200 each |
| 7, 9 | LF, RF | the wind-up | 200 each |
| 10 | RF | same, same, 65 | 150 |
| 11, 13 | LF; RF | LF same, same, 100; RF the wind-up | 150 each |
| 12 | LF; RF | LF the wind-up; RF same, same, 65 | 150 |
| 14 | LF, RF | the wind-up | 150 |
| 15 | LF, RF | same, same, -86 | 250 |
| 16 | LF, RF | the wind-up | 300 |
| 17 | LM, RM | same, 278, -278 | 400 |
| 18 | LF, RF; LM, RM | front 0, 275, -278; middle 0, 350, same | 400 |
| 19 | LM, RM | same, 275, same | 300 |

### The two lunges, `forward_flutter` and `back_flutter`

An example program plays `forward_flutter` on a hand sign. The robot steps its rear and middle feet forward, then reaches out with the front legs and slaps them down. While a leg lifts, its hip stays; the hip swings in the
next row, as the foot comes down:

| Row | Legs | What they do | Time (ms) |
|---|---|---|---|
| 1 | LR, RR | lift by 75 counts | 1000 |
| 2 | LR, RR | come down at H 190 | 150 |
| 3 | LM, RM | lift by 75 counts | 100 |
| 4 | LM, RM | come down at H 190 | 150 |
| 5 | LF, RF | reach out to H 190, U 350, K -85 | 400 |
| 6 | LF, RF | slap down to U 197 | 150 |
| 7 | all | go back to the first stance | 400 |

"Lift by 75 counts" means U 350, and "come down" means U 275 again; K stays at -275 but for rows 5 and 6.

`back_flutter` is the same with front and rear exchanged and the hips going back, to H -187. The front feet step first, then the middle ones, and the rear legs slap.

### The side steps, `left_move` and `right_move`

`left_move` is one step to the left in four rows of 200 ms, from about the stance low. The feet move between about 60 and 185 mm from the hip axis.

1. In rows 1 and 2, group B lifts by 100 counts and swings to the left. The feet of group A stay on the floor and push the body to the left:
   the left ones are drawn in, the right one is pushed out.
2. In rows 3 and 4 the groups change roles.

The table gives H, U and K of every leg. Front and rear hips swing in opposite directions, so that the feet go straight to the side:

| Row | LF | LM | LR | RF | RM | RR |
|---|---|---|---|---|---|---|
| 1 | 0, 260, -190 | 0, 360, -236 | 0, 260, -190 | 0, 360, -236 | 0, 260, -190 | 0, 360, -236 |
| 2 | 97, 287, -268 | 0, 162, 8 | -97, 287, -268 | 97, 287, -268 | 0, 162, 8 | -97, 287, -268 |
| 3 | 0, 360, -236 | 0, 260, -190 | 0, 360, -236 | 0, 260, -190 | 0, 360, -236 | 0, 260, -190 |
| 4 | -54, 189, -42 | 0, 288, -316 | 54, 189, -42 | -54, 189, -42 | 0, 288, -316 | 54, 189, -42 |

`right_move` is `left_move` with its rows in the order 3, 2, 1, 4.

### The dance on the spot, `twist` and `twist_f`

`twist` is played on the spoken word "dance". It has 25 rows and lasts 13.2 s. The feet stay in place and all hips stay at H 0, so the body tilts only by
bending and stretching the legs. There are four tilts. The table gives U and K of each leg. A leg with K near -278 is bent and holds its side of the body low, at a foot height of about -50 mm; one with U near -26 is stretched, at about -130 mm:

| Tilt | LF: U, K | LM | LR | RF | RM | RR |
|---|---|---|---|---|---|---|
| nose down | 300, -277 | 123, -120 | -25, -11 | 312, -277 | 157, -170 | -26, -11 |
| nose up | -26, -11 | 123, -120 | 301, -280 | -28, -8 | 157, -170 | 316, -277 |
| left side up | -25, 6 | -81, 18 | -24, 7 | 239, -277 | 343, -276 | 239, -277 |
| right side up | 243, -279 | 349, -278 | 238, -280 | -29, 9 | -81, 21 | -27, 20 |

The 25 rows string these tilts together, first back and forth, then in a slow circle:

| Rows | Body | Time |
|---|---|---|
| 1 | work stance | 500 ms |
| 2 to 9 | nose down, nose up, nose down, nose up | each tilt is reached in 700 ms and held for 100 ms |
| 10 to 19 | left side up, right side up, left, right, left | the same |
| 20 to 24 | nose down, right side up, nose up, left side up, nose down | 1000 ms each |
| 25 | work stance | 500 ms |

`twist_f` is a short form in 10 rows. It begins in the low stance with H 0, U 275, K -275 (row 1, 500 ms), does rows 2 to 9 of `twist`, and ends in the stance low (row 10, 1000 ms).

How this is known: worked out from Hiwonder's openly licensed JetHexa files with the lengths of the walking code; the seven motions were made from these tables and compared with the robot's files. Nobody has watched them.

## Motions described only by what they do

For eight files no public copy was found: `climb_stairs`, `climb_stairs_1`, `_2`, `_4`, `_5` and `_6`, `open_LM` and `xianwei`. You can leave them all out, because no program plays
them. If you want one, make your own version from this section and try it on a stand first. Use the usual arm pose in every row here too. The original's arm stays near it, within 10 counts for most servos, but servo 21 sinks by up to 50.

Heights and distances are meant as in the drawing above. "Above the floor" counts from the feet that stand. A front or middle foot that comes down above the floor is meant to land on a step (inferred).

A lifted foot also moves outward, because a leg cannot reach high close to the body. If you keep the distance of the stance, the upper leg would need a count below 0 or above 1000. The table gives distances that work in the versions of `climb_stairs`, rounded to about
5 mm. A foot keeps its distance and height while only its hip swings:

| Foot | Distance from the hip axis (mm) |
|---|---|
| any foot in the first stance, 70 mm below the axis of the upper leg | 110 |
| front foot in the first climb, lifted and down again | 140 |
| front foot in the second climb: lifted; down again | 155; 160 |
| front foot in the last climb: lifted; down again | 190; 175 |
| middle foot: lifted by 30 mm; by 60 mm; by 120 mm | 135; 140; 180 |
| middle foot down on a step | 130 to 140 |
| rear foot lifted by 30 mm; down again | 135; 115 to 120 |

In the first stance the front hips stand about 8 degrees back, the middle ones at 0 and the rear ones about 8 degrees forward. "The hips swing back" means that the front and middle hips go to 0 and the rear ones to 8 degrees forward again.

### `climb_stairs`

The motion has 31 rows and lasts 16 s: row 2 takes 1000 ms, every other row 500 ms. Twice the front feet step up, other legs
follow, and the hips swing back to push the body forward (rows 2 to 13 and 14 to 23). Then the front and middle feet step up once more.

| Rows | Legs | What they do |
|---|---|---|
| 1 | all | stand in about the pose `init` |
| 2 to 4 | LF | goes up about 80 mm, swings about 40 degrees forward, comes down about 55 mm above the floor; one row for each |
| 5 to 7 | RF | the same |
| 8 to 10 | LR and RR | lift about 30 mm, swing about 45 degrees forward, come down |
| 11 and 12 | LM and RM | lift as high, swing about 58 degrees forward; they come down in row 13 |
| 13 | all | the hips swing back, which pushes the body forward; the front feet end about 45 mm above the others |
| 14 to 16 | LF | goes up about 200 mm, swings 40 degrees forward, comes down about 110 mm above the floor |
| 17 to 19 | RF | the same |
| 19 and 20 | LM | lifts, swings about 60 degrees forward, comes down about 50 mm above the floor |
| 21 and 22 | RM | the same |
| 23 | all | the hips swing back again, and the legs press down, which lifts the body: front feet about 130 mm out and 20 mm above the rear ones, middle feet 120 mm out and 10 mm above |
| 24 to 31 | LF, RF, LM, RM, two rows each | go up to 110 to 180 mm above the floor and come down with the hip forward, 40 degrees in front and 60 in the middle; the front feet end about 80 mm above the floor, the middle feet about 50 mm |

The hips stay forward at the end, so the last row is no standing pose. Plan how the robot gets out of it before you play your version anywhere but on the stand.

### The versions of `climb_stairs`

Three versions reuse its rows, with 1000 ms for row 2 and 500 ms for every other, and one has rows of its own. `climb_stairs_6` belongs to `open_LM`, below.

| File | Rows | How it differs |
|---|---|---|
| `climb_stairs_2` | 32 | the same 31 rows and one more, in which the front and middle legs press down, which lifts the body, and the rear legs stretch out |
| `climb_stairs_4` | 27 | the first 18 rows of `climb_stairs`; RF comes down in row 19; then the middle feet step up in the same way (LM in rows 20 to 22, RM in rows 23 and 24); the middle legs press down on the step in row 25 and the front legs in row 26, which lifts the body; row 27 draws the front feet in to about 75 mm |
| `climb_stairs_5` | 49 | `climb_stairs_4` and the 22 rows below |
| `climb_stairs_1` | 17 | rows of its own, described below; the first two take 1000 ms, the others 500 ms |

"Press down" ends at these places, given as distance from the hip axis and depth below the axis of the upper leg. In row 32 of `climb_stairs_2` the front feet are 145 mm out and 90 mm down, the middle ones 80 mm out and 85 mm down. The rear feet are
175 mm out and 110 mm down, with the left hip about 70 degrees forward and the right one about 12. In `climb_stairs_4` the middle feet end 70 mm out and the front ones 140 mm out, all about 80 mm down. LM comes down in row 22 only about 30 mm above the floor, 120 mm out.

The 22 further rows of `climb_stairs_5` bring the rest of the robot up:

1. Rows 28 to 31: the rear feet lift by about 15 mm and swing about 25 degrees forward, left before right. They stay at that height, about 50 mm below the axis of the upper leg and 125 mm out.
2. Rows 32 and 33: the front legs reach out by 100 mm and press down by 45 mm.
3. Row 34: the rear hips swing back to H 0, which pushes the body forward.
4. Rows 35 to 38: the middle legs step outward one after the other, by about 95 mm. Each foot rises by about 60 mm in the first of its two rows and comes down to 65 mm below the axis of the upper leg in the second.
5. Rows 39 to 44: all legs change place at once in row 39, with the front hips back at H 0 and the middle ones still about 60 degrees forward; the next table gives the feet. Then the front and middle legs hold the body low, and the rear legs stretch down, to about 160 mm
   below the axis of the upper leg. Their hips swing from about 25 to 50 degrees forward, left in row 42 and right in row 44.
6. Rows 45 to 47: the front and rear hips swing back, to about 0 and 20 degrees, and the front feet step forward to 40 degrees and press down once more. They pass 190 mm out at the height of the axis, and end 150 mm out and 100 mm below it.
7. Rows 48 and 49: LR is drawn up to about 85 mm below the axis and swings to about 65 degrees forward. RR begins to lift, and the motion ends there.

The change of place in rows 39 and 40 is hard to work out from words, so here are the feet, as distance from the hip axis and depth below the axis of the upper leg, both in mm and rounded:

| Row | Front feet | Middle feet | Rear feet |
|---|---|---|---|
| 39 | 140, 45 | 155, 35 | 140, 90 |
| 40 | 125, 20 | LM 145, 25; RM 130, 25 | LR 80, 175; RR 100, 170 |
| 41 to 44 | 130, 20 | as in row 40 | 110 to 130, 155 to 165 |

In `climb_stairs_1` the front feet go further out, to about 170 mm. Rows 2 to 4 are for LF, which goes up about 100 mm, swings about 45 degrees forward and comes down about 55 mm above the floor. RF follows in rows 5 and 6, which takes the last two
moves at once and ends about 40 mm above the floor. In rows 7 and 8 first the right and then the left front hip goes back to about 17 degrees forward. In rows 8 to 12 the rear and middle legs do what they do in `climb_stairs`. Three steps on both sides at once follow:

- **Rows 13 and 14:** the middle and rear hips swing back, the front feet are drawn in, and then both rise about 115 mm above the floor and swing about 35 degrees forward. They stay there to the end.
- **Rows 15 and 16:** both middle feet rise about 120 mm above the floor with the hips 60 degrees forward, and come down about 40 mm above it.
- **Row 17:** the rear hips swing 60 degrees forward with the feet near the floor.

### `open_LM` and `climb_stairs_6`

What `open_LM` is for is not known. It has 18 rows of 500 ms and starts from the pose `stand_middle`. One leg after the other steps forward, then all hips push:

- **Rows 2 to 13:** the legs move in the order LF, RF, LR, RR, LM, RM, two rows each. The first row lifts the foot by the upper leg alone, a front foot about 85 mm, the others about 40 mm. The second
  swings the hip 43 to 49 degrees forward and lowers the foot, the front feet to about 50 mm above the floor, the others to the floor. A front foot is then about 160 mm from the hip axis, a lifted middle or rear foot 150 mm.
- **Row 14:** all hips swing back with the feet at these heights, which pushes the body forward.
- **Rows 15 to 17:** a second round begins in groups of three, with shorter swings: about 24 degrees for the front hips and 35 for the others. In row 15 LF and RM lift and LR reaches outward; in row 16 the three come down, LR about 30 mm
  lower than the others stood. In row 17 RF and RR lift and swing, and LM swings along the floor.
- **Row 18:** all hips but those of the front legs are back at H 0, and all feet are where they were before the round.

`climb_stairs_6` is the first 14 rows of it.

### `xianwei`

It swings all six hips to one end of their range, to the other, and back to the middle. The name is Chinese for limit, so it probably serves to check that range (inferred). **Use it with the feet off the
floor.** It has 3 rows of 1000 ms:

| Row | All six hips, in counts | Feet |
|---|---|---|
| 1 | between 720 and 760 | 130 to 170 mm from the hip axis, about at the height of the work stance |
| 2 | between 237 and 283 | the same |
| 3 | between 456 and 545 | the right feet are drawn up, and the body leans |

These are servo counts and not H. Equal counts turn the left legs forward and the right legs backward, so the feet circle the same way round. No program needs the exact
values, so 740, 260 and 500 over the stance middle serve the purpose.

How this is known: worked out from Hiwonder's files with the lengths of the walking code; nobody has watched these motions.

## Check your copy

A converted file can be proven equal; a motion made from a description can only be judged on the stand. The checking program, the content checks and the lengths of all sixteen are under
[check your copy](stored-motion-files.md#check-your-copy).

| What you made | Expected |
|---|---|
| any of the seven converted files | rows, length and content check are the listed ones |
| `twist` | 25 rows; the first and the last are equal |
| `right_move` | the rows of your `left_move` in the order 3, 2, 1, 4 |
| one of the seven [with rounded positions](#the-same-seven-motions-in-words) | the number of rows and the length fit the listed ones; the content check is the one in the next table, not the original's |
| a motion from a description | the number of rows and the length fit the listed ones; the content check does not. Every count lies between 0 and 1000 without being cut; if one does not, the foot is too close to the body for its height |

If you typed the rounded numbers exactly as this page prints them, you get these content checks. A different one means a slip in typing or a sign turned round:

| `attack` | `forward_flutter` | `back_flutter` | `left_move` | `right_move` | `twist` | `twist_f` |
|---|---|---|---|---|---|---|
| 54b49806 | 0423de17 | 9018c1b8 | c5a63360 | fc50a2a9 | c63d3409 | f4b2fe69 |

How this is known: worked out from Hiwonder's files; the converted files and those with rounded numbers were made and checked on a computer.

## What to copy and what not

**Copy to stay compatible:** the names `twist`, `attack` and `forward_flutter`, because programs of the maker ask for these files by name.

**Do not copy:** `wave_and_grip`, which sends the servos of this robot to wrong places.

How this is known: Hiwonder's code and files.

**Next:** [making a file](stored-motion-files.md#making-a-file) and [checking it](stored-motion-files.md#check-your-copy), before a robot plays it. Then the
[manipulator kinematics program](manipulator-kinematics-program.md), which works out arm positions while the robot runs instead of taking them from a file.

## Open questions

Open is only how the eight motions without a public copy look in detail, and how all of them behave on a robot.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The same seven motions in words:** hang the robot on a stand with all feet free, play `twist` once, film it from the front and the side, and correct the description where it differs.
- TODO(ask-maker): **Motions described only by what they do:** ask Hiwonder to put the folder `ActionGroups` of the ROSpider into its public code, as it did for the JetHexa.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code)): src/driver/controller/controller/move_controller.py, function run_actionset_callback
- [JetHexa code](https://github.com/Hiwonder/JetHexa) ([details](../overview/references.md#maker-jethexa-source))
- [SpiderPi Pro code](https://github.com/Hiwonder/SpiderPi-Pro) ([details](../overview/references.md#maker-spiderpi-pro-source)): section "action_groups/wave_and_grip.d6a"

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
