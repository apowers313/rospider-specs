<!--
title: "Walking program: gaits"
description: "How to write the foot paths -- the order of the feet, the path of each sixth of a counted step, turning, and walking at a velocity, with every constant and worked results to test a copy."
part: rebuild
status: draft
order: 57
group: The robot programs
-->
# Walking program: gaits

The gait calculation decides which feet lift, when they lift, and along which path each foot moves. A gait is the order in which the feet lift. Every walk of the robot depends on this calculation. It is the part of the walking program (`/controller`) between a command such as "five steps ahead" and the leg geometry, which turns foot places into joint angles. You write two calculations, one for a counted walk and one for a walk at a velocity, because the original uses other tables, paths and timing for each. Remember that the setting `stride` is not the length of a step: the body goes 1.5 times as far, and the maker's programs count on that.

This page rests on [the maker's code](../overview/references.md#maker-code): the compiled leg library `kinematics.so`, read instruction by instruction, and the Python module `move.py`. For tripod steps ahead and tripod turns the formulas give exactly the leg commands that the examined robot sent. The ripple gait and walking at a velocity were never recorded, so for them the formulas were checked only against the library's own instructions. Read first: [leg geometry](walking-program-leg-geometry.md), for the axes, the leg numbers and the stances.

> HAZARD: Test new gait code without a robot first, with the results at the end of this page, and then on a stand with the feet clear. A wrong sign or table moves three legs at once with full force.

The drawing shows the two ways through the gait calculation. A counted walk comes from the topic `/controller/traveling` and a walk at a velocity from `/controller/cmd_vel`. Each has its own generator and its own functions, and both end in the same working loop.

```mermaid
flowchart TB
  T["/controller/traveling"] -->|"number of steps"| M["MovingGenerator<br/>(this page)"]
  S["set_step_mode<br/>(this page)"] -->|"one sixth of a step"| M
  B["cmd_vel_basic_data<br/>cmd_vel_aep_pep<br/>cmd_vel_new_point<br/>(this page)"] -->|"one pose"| C["CmdVelGenerator<br/>(this page)"]
  V["/controller/cmd_vel"] -->|"velocity"| C
  M -->|"six foot places"| L["Working loop"]
  C -->|"six foot places"| L
  L --> G["Leg geometry"]
  G -->|"18 servo positions"| P["Servo program"]
```

## How one counted step runs

Follow the left middle foot through one step of the tripod gait, in which the feet move in two groups of three. The stride is 40 mm and the height 15 mm. The step has six parts of equal time, which this page calls sixths. In the first sixth the foot rises 15 mm and moves 20 mm ahead. In the second it comes down and moves another 20 mm ahead. In the other four it stands on the floor and goes back 10 mm in each, and that carries the body ahead. At the end the foot is where it began.

The left front foot does the same three sixths later, so it first goes back 30 mm. The left middle, right rear and right front feet therefore work between 0 and 40 mm ahead of their stance, which is the place where they stand at rest. The other three work between 30 mm behind it and 10 mm ahead.

The drawing shows one step of each gait from left to right: a filled bar means that the foot is on the floor, so the ripple gait always keeps four feet down, the counted tripod gait three or six, and gait 3 for a moment only two.

![The six legs from above, and for each gait a chart that shows in which sixths of a step each foot is on the floor or in the air](../images/walking/which-feet-are-down.svg)

This has three consequences:

- **The body goes further than the stride.** A foot on the floor goes back by a quarter of the stride in each sixth. Some feet are on the floor in every sixth, so the body moves by 6/4 = 1.5 strides per step.
- **A walk has no lead-in and no way out.** The very first position already belongs to the cycle. The feet do not slide into it from the stance, nor back to the stance after the last one.
- **The tripod gait rests on all six feet for a third of the time,** in the third and in the last sixth.

A walk at a velocity works otherwise. It is not cut into sixths but runs through one cycle that has no such parts, and it begins in the middle of a swing. Compare the two tripod charts above: the counted walk ends its step with all six feet down, but a walk at a velocity never has more than three down. It has [a section of its own](#walking-at-a-velocity) below.

How this is known: Hiwonder's library and code; the tripod step is measured in the [recorded commands](../evidence/2026-12-28-walks/README.md).

## What you need and what you write

You need the [leg geometry](walking-program-leg-geometry.md) first, because a gait only gives foot places. The calculation needs neither a robot nor ROS. The versions of Python and its
packages are on [walking program](walking-program.md#what-you-need). Use 64-bit floating-point numbers, because [one choice](#where-a-walk-enters-the-cycle) hangs on the last digit.

Other programs import these names, so keep them. The table says where each one belongs and what it is for:

| Name | Module | Job |
|---|---|---|
| `set_step_mode` | `kinematics.kinematics` | gives the foot places of [one sixth of a counted step](#one-sixth-of-a-counted-step) |
| `cmd_vel_basic_data`, `cmd_vel_aep_pep`, `cmd_vel_new_point` | `kinematics.kinematics` | give the foot places at one moment of a [walk at a velocity](#walking-at-a-velocity) |
| `MovingGenerator`, `MovingParams` | `controller.move` | string the sixths together to [a whole counted walk](#a-whole-counted-walk) |
| `CmdVelGenerator`, `CmdVelParams` | `controller.move` | string the moments together to [a whole walk at a velocity](#a-whole-walk-at-a-velocity) |

A generator is a Python function that stops after each result and is resumed for the next one. The two classes whose names end in `Params` only hold the settings of a walk.

How this is known: Hiwonder's code.

## How the loop asks a generator

The [working loop](walking-program.md#the-working-loop) of the walking program takes one position from a generator about every 0.0215 s. A position is a
[pose](walking-program-leg-geometry.md): six foot places, leg 1 first. Both generators of this page are plain Python generators that are driven with `send`. (The one for
[postures](walking-program-commands.md#body-posture) is driven in the same way, but with other tuples.)

1. The program that makes a generator calls `send(None)` once. This runs to the first `yield` and gives `None`. Only then is the generator laid down as the waiting walk.
2. The loop asks for each position with `send((neutral pose, word))`, one tuple of two. The neutral pose is the one around which the robot walks. The word is `first`, `running` or `finish`; a counted walk ignores it.
3. The answer is a tuple of four, `(pose, last, params, mark)`:

| Place | What it holds |
|---|---|
| `pose` | the six foot places |
| `last` | true at the last position of a step, or of a [part of a velocity walk](#a-whole-walk-at-a-velocity); only there does the loop change to another walk |
| `params` | the object with the settings itself, not a copy |
| `mark` | `move` for a counted walk; `cmd_true` (slow) or `cmd_false` (fast) for a walk at a velocity. The loop gives a slow position 0.05 s instead of 0.02 s |

A counted walk that is over raises `StopIteration` at the next `send`. A walk at a velocity never ends by itself. Keep this form if your `controller.move` shall work with an original `step_controller.py`, or the other way round.
Both generators also take a second argument `log`, a logger that nothing uses. The original's `pose` is a list, or an array of `numpy` for a counted walk; any sequence of six sequences of three numbers does.

How this is known: Hiwonder's code (`move.py`, `step_controller.py`).

## Order of the feet

The first thing a counted step needs is the turn of each foot. Every foot goes through the phases 0, 1, 2, 3, 4, 5 in this order, one phase for each sixth. In phase 2 it rises and in phase 3 it comes down; in the others it is on the floor. A gait is therefore nothing more than six starting phases.

The table gives the phase of each foot during the first sixth. Pick the row by `gait` and `direction`, the two values of the walking command. L and R stand for left and right, and the second letter for front, middle and rear:

| `gait` | Direction | LF | LM | LR | RR | RM | RF |
|---|---|---|---|---|---|---|---|
| 1, ripple | below pi | 4 | 2 | 0 | 3 | 5 | 1 |
| 1, ripple | pi and above | 3 | 5 | 1 | 4 | 2 | 0 |
| 2, tripod | below pi | 5 | 2 | 5 | 2 | 5 | 2 |
| 2, tripod | pi and above | 2 | 5 | 2 | 5 | 2 | 5 |
| 3 | below pi | 2 | 0 | 5 | 2 | 0 | 5 |
| 3 | pi and above | 0 | 2 | 5 | 0 | 2 | 5 |
| 4 | any | 5 | 2 | 5 | 2 | 5 | 2 |
| 0, 5 and above | any | as ripple, pi and above | | | | | |

The phase of a foot in sixth `s` (0 to 5) is `(table value + s) mod 6`. In the ripple gait one foot rises while the one before comes down. The order is LM, RF, LR, RM, LF, RR below pi, and RM, LR, RF, LM, RR, LF from pi on.

**Compare `direction` as the number it is,** in rad, without turning it into a range first. So -pi/2 is below pi and 3 pi/2 is above it, although both point to the right.

**Refuse gait 0, gait 3 and every number from 5 on in yours.** The original passes all of them on. A 0 gets here only by a direct call of `StepController.set_step_mode`, because on the topic it means a stop. Gait 0 and the numbers from 5 on are worse than ripple: they use its table, but the [lift before the first sixth](#a-whole-counted-walk) is made only for `gait` 1. The left front foot is therefore pushed below the floor by the step height. Gait 3 has four feet in the air during the fourth sixth:

<!-- BEGIN GENERATED hazards id=gait-3-can-tip form=short -->
- HAZARD: The undocumented gait 3 leaves the robot on two feet for part of every step. ([full text](../api/walking.md#how-the-feet-take-turns))
<!-- END GENERATED -->

How this is known: `kinematics.so`, function at 0xA7B4 and tables at 0x48E4C; the order of the tripod gait below pi is also measured.

## One sixth of a counted step

With the phase of each foot known, `set_step_mode(subdivision, step, leg_positions, gait, amplitude, height, direction, rotation)` works out where the feet go. It gives the places of all feet during one sixth. The formulas below use these symbols for its arguments:

| Symbol | Argument | Unit | Meaning |
|---|---|---|---|
| `n` | `subdivision` | -- | positions in this sixth |
| `s` | `step` | -- | which sixth, 0 to 5 |
| `x, y, z` | `leg_positions` | mm | where the foot is **at the beginning of this sixth**, not its stance |
| `A` | `amplitude` | mm | the stride |
| `H` | `height` | mm | how high a foot rises |
| `a` | `direction` | rad | direction of travel, 0 ahead, pi/2 left |
| `w` | `rotation` | rad | turn, above 0 to the left |

Do these steps for each foot:

1. **Length of the push, `S`.**
   - `A` is not 0: `S = A`.
   - `A` is 0 and `w` is 0: `S = 0`.
   - `A` is 0 and `w` is not 0: `S = |x| - |y| tan( atan2(|x|, |y|) - |w| )`. This is near the way along a circle about the body center, but [too long for the corner feet](#how-far-the-robot-goes).
2. **Way in this sixth, `L`.** Phase 2 or 3: `L = S/2`. Any other phase: `L = -S/4`.
3. **Change of height, `Z`.** Phase 2: `Z = H`. Phase 3: `Z = -H`. Any other: 0.
4. **Heading of the turn, `g`.** With `k = w` if `A` is not 0, and `k` = the sign of `w` (-1, 0 or 1) if `A` is 0: `g = |k| atan2(k x, -k y)`. The second part of
   the product is the direction that is square to the line from the body center to the foot.
5. **Way ahead and sideways.**
   - `g` is exactly 0: `dx = L cos a`, `dy = L sin a`.
   - `g` is not 0: `dx = L cos a cos g`, `dy = L cos a sin g`. The sideways part of `a` is lost.
   - Let -0.0 stay -0.0 in the products of step 4; see [the sign of zero](#the-sign-of-zero-in-a-turn).
6. **Positions** `j = 1` to `n`, with `b = (j / n) (pi / 2)`: `(x + dx h, y + dy h, z + Z v)`, where `h` and `v` come from the next table. For `j = n` both are 1, so the
   sixth ends exactly at the end of its way.

The next table says how far along its way a foot is, from 0 to 1. Pick the row by the phase of the foot:

| Phase | Foot | `h`, along the floor | `v`, up and down |
|---|---|---|---|
| 0 | on the floor | 1 - cos b | -- |
| 1 | on the floor | sin b | -- |
| 2 | rises | 1 - cos b | sin b |
| 3 | comes down | sin b | 1 - cos b |
| 4 | on the floor | 1 - cos b | -- |
| 5 | on the floor | sin b | -- |

The function returns one list of `6 n` places: first the `n` places of leg 1, then those of leg 2, and so on.

A foot in the air so draws half an ellipse, with its top at the middle of its way, where it is also fastest. On the floor it does not move evenly either: it speeds up in phases 4 and 0 and slows down in 5 and 1. In the third and the last sixth of a tripod step all feet stand, but one group slows down while the other speeds up. The two groups then pull against each other a little, and the body moves in soft jerks. On the examined robot the motion sensor showed 1.15 to 1.31 m/s2 ahead and back from peak to peak, strongest about four times in each step in five of six walks. Part of it is gravity, because the body also nods ([specifications](../hardware/specifications.md#how-the-body-moves-while-it-walks)).

### The sign of zero in a turn

The middle feet stand exactly at x = 0, and there `atan2` in step 4 can jump between +pi and -pi. Which of the two comes out depends on the sign of a zero. The original uses ordinary 64-bit arithmetic, in which a negative number times 0.0 gives -0.0, and `atan2(-0.0, negative)` gives -pi. So with `rotation` below 0 the right middle foot (leg 5) gets `g = -pi |k|`, and with `rotation` above 0 the left middle foot (leg 2) gets `g = +pi |k|`. The other middle foot gets 0 each time.

So the way of leg 5 in a turn to the right is the mirror image of the way of leg 2 in a turn to the left. Python and `numpy` do this by themselves if you write the formula as it stands. Do not remove the minus of a zero, for example by adding 0.0 or by replacing every zero: with a stride, that sends leg 5 to the wrong side. The [tests](#one-sixth) have a line for it.

How this is known: `kinematics.so`, function at 0xA7B4 and tables at 0x48E50 and 0x48E56, read completely. For 1,200 random inputs with all gaits the formulas and the library's own instructions agreed to 0.00000000000003 mm. For 500 more, half of them with the middle feet at x = 0 and with turns to both sides, they agreed to 0.00000000000006 mm.

## A whole counted walk

`MovingGenerator(params, log=None)` puts the sixths together to steps and the steps to a walk. The loop [asks it](#how-the-loop-asks-a-generator) for one position after the other. Its settings are an object `MovingParams`, made
with named arguments that replace these defaults. Arguments by place raise a TypeError, and a name that is not in the table is kept as one more attribute without an error. The same holds for `CmdVelParams` and `PoseTransformerParams`.

| Field | Default | Unit | Meaning |
|---|---|---|---|
| `gait` | 1 | -- | row of the [order of the feet](#order-of-the-feet) |
| `stride`, `height` | 0, 0 | mm | as `A` and `H` above; `height` is a percentage if `relative_h` is true |
| `direction`, `rotation` | 0, 0 | rad | as `a` and `w` above |
| `period` | 1 | s | time for one step |
| `repeat` | 1 | steps | steps still to go; the generator counts `params.repeat` down while it runs |
| `forever` | false | -- | true: walk without end |
| `relative_h` | false | -- | true: `height` is a share of the body height |
| `linear_factor`, `rotate_factor` | 1.0, 1.0 | -- | multiply the stride and the turn; both are always 1 |
| `interrupt` | true | -- | nothing reads it |
| `velocity_x`, `velocity_y` | 0, 0 | -- | no step below uses them |

The generator works in this order:

1. **Positions per sixth:** `n = ceil( round( max(period / 6 / 0.02, 1), 3 ) )`. The rounding to three places keeps a period such as 0.6, which has 32 bits
   in the message, from becoming one position longer. A step has `6 n` positions:

   | `period` (s) | 0 to 0.12 | 0.3 | 0.6 | 0.7 | 1.0 | 1.2 | 2.0 |
   |---|---|---|---|---|---|---|---|
   | positions | 6 | 18 | 30 | 36 | 54 | 60 | 102 |

2. Multiply the stride by `linear_factor` and the turn by `rotate_factor`.
3. **Prepare the paths.** Take the neutral pose, which the loop hands over with each request. If `relative_h` is true, the height becomes `|z of leg 1| x (height / 100)`, with
   the z of this pose.
4. **Ripple only** (`gait` exactly 1): lift one foot of the pose by the height before the first sixth, RR for a direction below pi, LF from pi on. It is the foot whose first phase is "comes
   down". Without this it would be pushed into the floor.
5. Work out the six sixths one after the other, each from the last positions of the one before.
6. Hand out the positions one by one. Together with the last position of the sixth sixth, count one step as done: `params.repeat`, which goes out with the answer, is already one lower there, and never goes below 0. Then begin again **with the same positions**.
7. When `repeat` is 0 and `forever` false, end at the next request. A walk that is made with these two values ends at its first request, without a position.

If the neutral pose changes while the robot walks (the object is another one than last time), do steps 3 to 5 again from the new pose. The walk goes on at the place in the cycle that it has reached, so the change shows in the very next position.

### What the first and the last position do

A walk has no gentle start, and whether that matters depends on the gait. In the tripod gait nothing jumps: with stride 40 and height 15 the first position lies 2.6 mm above and a few millimeters beside the stance. A ripple walk moves its first foot up by almost the full height in one position, because of the lift in step 4.

A tripod walk without a turn ends with all feet in the stance. **A ripple walk ends with one foot in the air,** RR (or LF), at the full height above its stance. It stays there until the next command.

A turn leaves the feet beside their stance, because each sixth is a straight line. After one step with `rotation` 0.2 the left front foot is 8 mm away from its stance. The next step uses the same positions again, so the foot moves back by that much in one position. Copy this if you want the same commands.

How this is known: Hiwonder's code (`move.py`). One step ahead and one turning step are measured, position by position ([leg-commands.csv](../evidence/2026-12-28-walks/README.md)). The ripple gait was not seen.

## How far the robot goes

These paths fix how far the body goes for a command, if no foot slips and the leg is as the calculation believes. The first two result columns were worked out in that way. The last one gives what the
examined robot did ([walking](../api/walking.md#how-far-a-step-really-goes)):

| Command, one step | Body moves | Body turns to the left | Measured |
|---|---|---|---|
| stride 40, tripod or ripple | 60 mm | 0 | 56 to 57 mm (tripod) |
| stride 0, `rotation` 0.0768, tripod | -- | 8.5 degrees | -- |
| stride 0, `rotation` 0.1, tripod | -- | 10.9 degrees | -- |
| stride 0, `rotation` 0.2, tripod | -- | 20.6 degrees | 18 to 20 degrees |
| stride 0, `rotation` 0.2, ripple | -- | 20.8 to 21.1 degrees | -- |
| stride 40, `rotation` 0.2, tripod | 56 mm | 3.5 degrees | -- |
| stride 40, `rotation` 1.0, tripod | almost 0 | 16.6 degrees | -- |

**A turn on the spot goes almost twice as far as `rotation` says:** 0.2 rad is 11.5 degrees, but the body turns by about 20. There are two reasons. The factor 1.5 holds for turns too. And the tangent in step 1 of
[the calculation](#one-sixth-of-a-counted-step) makes the push of the corner feet 54.3 mm, where the circle would need 43.2 mm. The middle feet push only 37.2 mm. The feet so do not agree with each other, and some of them must slip.

**Together with a stride, `rotation` is no angle at all.** It is a share, from -1 to 1, of a mixture: 0 walks straight, 1 turns on the spot, 0.2 walks with a slight turn. That fits the help text of the library, which names -1 to 1.

**A turn also spoils the direction,** because step 5 of the same calculation drops `sin a` as soon as there is one. A walk to the left (`direction` pi/2) with any `rotation` other than 0 goes nowhere; the feet only rise and fall. A turn on the spot is likewise multiplied by `cos a`, so with `direction` pi the robot turns the other way.

**A longest stride exists.** From `DEFAULT_POSE`, the normal stance, straight ahead with height 15, the leg geometry first refuses a position at stride 145 in the tripod gait and 193 in the ripple gait. Legs may touch long before.

How this is known: worked out from the paths (inferred); measured where the table says so.

## Walking at a velocity

A counted walk is cut into sixths. A walk at a velocity instead has a phase that runs from 0 to 2 pi in one cycle. Each foot swings forward during its share of the cycle and pushes back on the
floor for the rest, in both cases along a straight line and at even speed. Three functions of the library work it out, one after the other: first the shift and turn for half a cycle, then the two ends of each foot's way, then the pose at one phase.

**`cmd_vel_basic_data(vx, vy, w, P)`** takes the velocities ahead and to the left in mm/s, the turning speed in rad/s, and the time `P` of one cycle in s. With `e = w P / 2` it returns four numbers:

- `ox = (vx P / 2) cos e + (vy P / 2) sin e`
- `oy = (vx P / 2) sin e + (vy P / 2) cos e`
- `sin e`, `cos e`

Both sums have a plus. A correct turn of a vector would have a minus in `ox`, so a curve with a sideways speed comes out slightly wrong. Copy it for equal commands.

**`cmd_vel_aep_pep(pose, ox, oy, sin e, cos e)`** gives the two ends of each foot's way, first the front ends (aep), then the rear ends (pep). For a foot at (x, y, z) in the neutral pose:

- front end: `(x cos e - y sin e + ox, x sin e + y cos e + oy, z)`
- rear end: `(x cos e + y sin e - ox, y cos e - x sin e - oy, z)`

**`cmd_vel_new_point(table, H, phase, aep, pep)`** gives the pose at one phase, where `H` is the step height in mm. Its first argument picks a row of the next table. **These numbers are not those of `gait`:** here 1 is tripod and 2 is ripple.

| `table` | Name | Share of the cycle in the air, `U` | Start `f` of LF, LM, LR, RR, RM, RF in thirds of pi |
|---|---|---|---|
| 1 | tripod | 1/2 | 3, 0, 3, 0, 3, 0 |
| 2 | ripple | 1/3 | 3, 5, 1, 4, 2, 0 |
| 3 | one foot at a time | 1/6 | 3, 4, 5, 2, 1, 0 |

Table 3 is never used. Any other table number raises the original library's internal error, a `PanicException`, which `except Exception` does not catch. `CmdVelGenerator` only ever asks for 1 or 2, so a `ValueError` does in yours.

For each foot, with `u = ((f pi/3 + phase) mod 2 pi) / (2 pi)`:

1. If `u < U`, the foot is in the air. With `t = u / U` it is at `pep + t (aep - pep)` along the floor. It is higher than the z of the front end by `4 H t (1 - t)`.
   If the two ends are the same point, by `2 H min(t, 1 - t)`.
2. Otherwise it is on the floor. With `t = (u - U) / (1 - U)` it is at `aep + t (pep - aep)`, at the z of the front end.

**The body moves faster than commanded,** because a foot on the floor covers the way of a whole cycle in only a part of it. The speed is `v / (1 - U)`: twice the commanded velocity with tripod and 1.5 times with ripple (inferred, never measured).
The same holds for turning. Slip and the [longer pause](walking-program.md#the-working-loop) between positions are not counted in this.

How this is known: `kinematics.so`, functions at 0xAFB4, 0xB270 and 0xB734 and tables at 0x48ED0 and 0x48F60. They were read completely and compared like the function for one sixth (300 random
inputs, largest difference 0.0000000000005 mm).

## A whole walk at a velocity

`CmdVelGenerator(params, log=None)` strings the poses of one cycle together and repeats them. Two things make it harder than a counted walk. It begins in the middle of a swing, not at the start of the cycle. And when one walk follows another,
they are joined where their feet are nearest. Its settings are an object `CmdVelParams` with these defaults:

| Field | Default | Unit | Meaning |
|---|---|---|---|
| `gait` | 1 | -- | 1 ripple, every other number tripod |
| `velocity_x`, `velocity_y` | 0, 0 | mm/s | speed ahead and to the left |
| `angular_z` | 0 | rad/s | turning speed |
| `height` | 10.0 | mm | step height |
| `relative_h` | false | -- | true: `height` is a percentage as in a counted walk; the walking program always gives false |
| `period` | 1 | s | time `P` of one cycle |
| `linear_factor`, `rotate_factor` | 1.0, 1.0 | -- | no effect here |

The cycle is handed out in parts. The loop says with its word which part it wants: `first` from the place of entry to the end of the cycle, `running` for whole cycles, and `finish` from the start of the cycle to the place of entry. For the joining, one value is shared by all generators of the
program: the last pose of a walk that was brought to its end. This page and [walking program](walking-program.md#what-a-stance-leaves-behind) call it the stored pose, to keep it apart from `last` in the answer. It is empty at the start.

1. Take the table: `gait` 1 means table 2 (ripple), every other number table 1 (tripod).
2. Number of positions in a cycle: `N = ceil( round( P x 1000 / 20, 1 ) )`, so 50 for 1.0 s. Position `i` has the phase `2 pi i / N`.
3. With the first neutral pose, work out all `N` poses.
4. Choose the place `q` where this walk is entered:
   - The stored pose is empty: among the first half of the positions (`i < N // 2`), the one in which the left middle foot has the smallest `|x|`; the first one if several are equal. Compare the numbers as they come, [without rounding](#where-a-walk-enters-the-cycle).
   - The stored pose is not empty: among all positions, the one whose six feet have the smallest sum of squared distances to it, in x, y and z; the first one if several are equal. Two positions can be equally near if the stored pose is the start of a cycle, and then again the last digit decides, so a good copy may choose the other one.
   - If `q` is 0, take 1 instead and note "entered at the start".
5. Then at each request hand out, by the word that comes with it:

   | Word | Positions handed out | Last one of the part |
   |---|---|---|
   | `first` | `q` to `N - 1` | `N - 1` |
   | `running` | 0 to `N - 1`, again and again | `N - 1` |
   | `finish` | 0 to `q - 1` | `q - 1`; each of them is also kept as the stored pose |

   The loop can change its word in the middle of a part, for example when a refused position or a stance has dropped a walk and [another one takes its place](walking-program.md#when-a-position-is-refused). Then the new word counts at once and the counter `k` of step 7 goes on.

6. The first position of a part `first` with a stored pose is slow in two cases: a foot is more than 7 mm (in x, y and z together) from its place in the stored pose, or "entered at the start" was noted. Mark it `cmd_true` then. All other positions are marked `cmd_false`. The first position of a part `first` always empties the stored pose, slow or not.

   One rare case differs in the original, because it keeps the mark in a value that all generators share and changes only in a part `first`. If that part has a single position (`q` = `N - 1`) and it is slow, the mark stays `cmd_true` up to the first position of the next part `first`. The loop then gives two more positions 0.05 s: the last one of the part `finish`, and that first one, however near it is. The single position itself goes out with 0.02 s, because the word `R` is `running` again when it is sent. This came up in 6 of 6,000 random changes of velocity; a copy with equal messages needs it, any other can leave it out.
7. If the neutral pose changes (another object), do steps 3 and 4 again, with the stored pose as it is now, and use the new `q` from then on. Keep the counter `k`, which says how many positions of the **present part** were handed out. The next position is then `q + k` in a part `first` and `k` in the other two, and the part ends where the table says for the new `q`. A position past the end of the part raises an `IndexError`. What follows from this, and why yours should keep `q`, is told [below](#two-faults-to-leave-out).

Nothing tests for a velocity of zero. All ends of the ways are then the same, and the feet are lifted in place without end. So a velocity of zero [does not stop the robot](../api/walking.md#walk-at-a-velocity).

### Where a walk enters the cycle

The place `q` decides how many positions the first part has, so it can be seen from outside. For a walk ahead with the usual `P` = 1.0 s, `q` is 17 with ripple, whatever the speed, and 12 with tripod at almost every speed. For a walk straight to the side or a velocity of zero, `q` is 1.

**Do not round before you compare in step 4.** In the tripod gait the positions 12 and 13 lie equally far before and behind the middle of the swing, so the last binary digit of the arithmetic decides. The library takes 12, except 13 at 63 mm/s, ahead or back, and at a turn of 0.36 rad/s, left or right. These are the only cases among all whole speeds up to 120 mm/s and all turns in steps of 0.01 rad/s. A copy that rounds always takes 12. The formulas of this page give the library's place in all of these cases and for 250 random velocities, if you work them out in the order in which they are written and with 64-bit numbers.

During a posture change the ripple gait can meet such a tie as well. In one of 200 random sequences with postures, two copies with these same formulas chose 10 and 1, because the positions 10 and 0 lay equally near to 14 decimal places. So one other choice in such a sequence is no sign of a fault.

This is what a tripod walk of 1.0 s looks like from outside. The robot stands, and it is the first velocity walk since the program was started. Later walks enter where they are nearest to the stored pose, which survives a stop and a stance.

- Ahead: 38 positions (12 to 49), then cycles of 50. The very first position already has three feet 20 mm in the air, so they are pulled up in one 0.02 s move.
- To the side: 49 positions, then cycles of 50. The first position shifts all feet by nearly the full half way, 13.8 mm at 0.03 m/s.
- A new velocity takes over at the end of a cycle: 12 more positions of the old walk, then the new one from where it is nearest.

### Two faults to leave out

The first concerns a very short period. A period of 0.02 s or less leaves nothing to choose from in step 4. The original logs an error, and the walk does not start.

The second concerns a posture change during a walk, because step 7 then chooses `q` anew. The loop hands over a new object with each part of a posture change and once more after the last part, so this happens in each of these rounds. What follows depends on the part that is being played:

| Part | What the original does |
|---|---|
| `running` | nothing at once, but the new `q` stays, so every later part `finish` has another length |
| `first` | jumps to position `q + k` for the new `q`. The part gets shorter or longer, and breaks off if `q + k` is past the end |
| `finish` | breaks off at the next request, unless not one position of this part was handed out yet. The stored pose is the position sent last, so the new `q` is not larger than `k` |

For a tripod walk at 0.03 m/s ahead, `q` is 12 in the normal stance. A change of the height alone or a shift to the side leaves it at 12. A shift of the body 20 mm ahead makes it 24 and one of 10 mm back makes it 4; pitch 0.1 makes it 18.

A walk that breaks off leaves a line `GENERATE ERROR:` in the log and does not come back. The rest of the posture is then sent as for a standing robot, which puts all feet on the floor in one move. Only if the break comes in the round after the last part do the feet stay in the air until the next command.

After a break in the part `finish` the words `J` and `R` of the [working loop](walking-program.md#change-of-walks) stay at `finish`. So a newer walk that is waiting starts in the next round with the word `finish`, and the next part of the same posture breaks it off as well. If no walk was waiting, the next velocity walk begins with its part `finish`.

In yours, keep `q` when only the pose changes; then no walk breaks off. Your messages differ from the original's in a part `first` or `finish` during which the pose changes, in every later part `finish` of that walk if the original's `q` has moved, and so in the place where the next walk enters. For a copy with equal messages do step 7 as it stands.

How this is known: for the whole section, Hiwonder's code (`move.py`), carried out in simulated time with the library's own instructions; not seen on a robot.

## Constants

These are the fixed numbers of both walks in one place, for a check that none is missing. The formulas above say where each is used:

| Constant | Value | Unit | What it does |
|---|---|---|---|
| time of one position | 0.02 | s | fixes how many positions a step or cycle has |
| parts of a counted step | 6 | -- | one for each phase of a foot |
| least number of positions in a sixth | 1 | -- | so a step has at least 6 |
| rounding before the number of positions is raised to a whole one | 3 and 1 | decimal places | counted walk and velocity walk |
| way of a foot in one sixth | 1/2 and -1/4 | of the push | in the air and on the floor |
| share of a velocity cycle in the air | 1/2 and 1/3 | -- | tripod and ripple |
| distance above which a first position is slow | 7 | mm | for the foot that is furthest from the stored pose |
| lowest place of entry `q` | 1 | -- | 0 is replaced by it |

The starting phases stand in the tables of the [counted](#order-of-the-feet) and the [velocity walk](#walking-at-a-velocity). The defaults stand with the settings of each generator.

How this is known: Hiwonder's library and code, as in the sections above.

## Check your copy

These tests need no robot. They go from one function to whole walks, so the first one that fails shows where to look. Start every test from `DEFAULT_POSE`. Servo positions are given in counts, 0 to 1000 with 500 at angle zero, for servo 1 to 18 in that order.
All results come from the formulas above; those marked "measured" were also sent by the examined robot. A count may differ by one where your arithmetic
rounds in another order.

### One sixth

This tests `set_step_mode`. The table gives the feet of leg 1, 2 and 4 at the last position of the sixth (x, y, z in mm):

| `n`, `s`, gait, A, H, a, w | Leg 1 | Leg 2 | Leg 4 |
|---|---|---|---|
| 2, 0, 2, 40, 15, 0, 0 | 153.6, 140.81, -70 | 20.0, 183.53, -55 | -143.6, -140.81, -55 |
| 2, 3, 2, 40, 15, 0, 0 | 183.6, 140.81, -55 | -10.0, 183.53, -70 | -173.6, -140.81, -70 |
| 1, 0, 2, 0, 15, 0, 0.2 | 172.45, 130.52, -70 | -18.60, 183.53, -55 | -145.89, -161.38, -55 |
| 1, 0, 2, 40, 15, 0.5, 0.2 | 155.72, 136.94, -70 | 14.20, 193.85, -55 | -146.31, -143.81, -55 |

In the first line the first of the two positions of leg 2 is (5.86, 183.53, -59.39).

One more line tests [the sign of zero](#the-sign-of-zero-in-a-turn). Set `n` 1, `s` 0, gait 2, A 40, H 15, a 0 and w -0.2, and look at legs 2 and 5. Leg 2 must be at (20.0, 183.53, -55) and leg 5 at (-8.09, -177.66, -70). A copy that has lost the minus of a zero puts leg 5 at y = -189.41.

### Whole counted steps

This tests the leg geometry, the paths, the order of the feet and the cutting to counts at once. Each walk is one step with time 1.0 and height 15, so it has 54 positions:

| Walk | Position | Servo 1 to 18 |
|---|---|---|
| tripod, stride 40, ahead (measured) | 1 | 657 339 319 690 468 528 669 336 307 681 500 503 652 338 320 690 525 470 |
| | 9 | 667 347 317 726 453 499 692 336 256 681 542 521 640 287 322 751 513 434 |
| | 27 | 687 392 316 667 413 486 655 344 319 680 563 563 607 312 332 683 486 413 |
| | 54 | 655 344 319 680 471 528 664 335 318 681 500 500 655 344 319 680 528 471 |
| tripod, stride 0, rotation 0.2 (measured) | 1 | 656 338 319 690 476 527 669 336 307 681 499 503 654 339 319 690 533 470 |
| | 27 | 661 345 318 680 562 444 656 340 319 681 440 559 629 376 325 672 603 395 |
| | 54 | 639 360 323 676 463 537 658 341 319 680 499 500 643 355 322 677 533 467 |
| ripple, stride 40, ahead | 1 | 655 342 319 680 470 531 669 336 307 681 500 503 654 308 319 742 528 465 |
| | 27 | 687 392 316 667 413 486 655 344 319 680 563 563 686 344 258 680 528 471 |
| | 54 | 655 344 319 680 471 528 664 335 318 681 500 500 655 313 319 741 528 471 |
| ripple, stride 40, direction 3.1416 | 1 | 691 345 257 680 465 528 663 330 318 692 503 500 657 344 319 680 531 470 |
| tripod, stride 40, rotation 0.2 | 9 | 673 340 317 729 461 494 664 336 267 681 531 521 634 294 324 748 520 431 |
| tripod, stride 40, rotation -0.2 | 9 | 664 360 318 720 452 513 692 324 256 683 542 518 643 272 322 755 511 449 |
| | 27 | 678 410 316 660 409 506 655 353 319 678 563 549 616 294 329 680 480 435 |

The full tripod step and the full turning step, 54 lines each, are in `evidence/2026-12-28-walks/leg-commands.csv`. **Compare yours with all of them,** because they come from the robot itself.

As a simpler check, count the feet on the floor. In a counted tripod step three feet are on the floor in sixths 1, 2, 4 and 5, and six at the ends of sixths 2, 3, 5 and 6. In a ripple step always four.

### The functions for a velocity

`cmd_vel_basic_data(60, 20, 0.2, 1.0)` gives 30.8485, 12.9450, 0.0998334, 0.9950042. With `DEFAULT_POSE` the ends of leg 1 are then (179.574, 169.379) and (145.991, 110.824). At phase 1.0 and height 20 the three tables give these places in mm:

| Table | Leg 1 | Leg 2 | Leg 6 |
|---|---|---|---|
| 1 | 168.884, 150.741, -70 | -4.552, 177.914, -52.641 | 146.465, -150.741, -52.641 |
| 2 | 163.161, 140.761, -70 | -12.243, 169.965, -70 | 160.759, -141.421, -50.041 |
| 3 | 159.727, 134.774, -70 | -7.290, 175.084, -70 | 203.640, -113.463, -66.557 |

### A walk at a velocity

This tests the place of entry and the joining of the parts, for 0.03 m/s ahead, height 20 and period 1.0, from standing:

| Gait | Position | Servo 1 to 18 |
|---|---|---|
| 2, tripod | 1 | 654 303 319 763 472 529 706 335 232 681 498 498 655 305 319 762 529 472 |
| | 38, last of the first part | 641 328 313 682 492 553 662 330 318 693 470 470 679 365 304 675 553 492 |
| | 39, first of the first full cycle | 633 326 324 682 493 555 661 338 318 681 467 467 673 366 317 675 555 493 |
| 1, ripple | 1 | 665 366 318 675 457 506 706 335 232 681 501 500 664 362 318 681 541 493 |
| | 33, last of the first part | 643 327 322 682 484 553 663 327 318 699 485 471 692 343 239 680 525 469 |

### The form of the generators

The last test asks the generators as the loop does.

- **Counted.** Make `g = MovingGenerator(MovingParams(gait=2, stride=40, height=15, period=1.0))`. `g.send(None)` gives `None`. The next 54 calls `g.send((DEFAULT_POSE, 'first'))` each give a tuple of four, whose second place is true only the 54th time and whose fourth is always `move`. The 55th raises
  `StopIteration`.
- **Velocity.** Make a `CmdVelGenerator` with `velocity_x` 30, `gait` 2, `height` 20 and `period` 1.0 in a fresh process. The word `first` gives 38 positions up to the first true, `running` 50, `finish` 12.
- **A new pose.** Do the same in another fresh process, but from the 10th request for `running` on hand over the six places of `DEFAULT_POSE` with x smaller by 20. The original then gives 24 positions for `finish`; a copy that keeps `q` gives 12.
- **The last digit.** With `velocity_x` 63 the first number is 37 and the last 13. A copy that gives 38 and 12 there rounds before it compares.

How this is known: worked out with the formulas of this page; the lines marked "measured" are also in the [recorded commands](../evidence/2026-12-28-walks/README.md).

## What a rebuild should not copy, and what it must

A copy that passes these tests also has the original's faults. Some of them you must keep, because other programs were written around them.

- **Must copy, for equal commands:** the soft jerks of the feet on the floor, the push length with the tangent, the plus sign in `ox`, and the poses that repeat without going back to the stance.
- **Must copy, because programs count on it:** 1.5 strides per step, almost twice the turn that `rotation` names, and twice the commanded velocity in the tripod gait. The maker's gamepad program halves its speed for that reason.
  Correct it, and every maker program moves the robot by the wrong amount.
- **Should not copy:** gait 3 and the unknown numbers, the foot that stays in the air after a ripple walk, the loss of `direction` while turning, the jump at the start of a velocity walk, and the endless stepping at velocity zero. A
  copy may refuse, set down, mix correctly, enter slowly and stop. Leave out also the [two faults](#two-faults-to-leave-out) of the velocity walk. Write down what you changed, because these can be seen from outside.

Three of these are [known problems](../overview/known-problems.md) of the robot, told in full on the page about walking:
[one step carries the robot further than the stride](../api/walking.md#one-step-carries-the-robot-further-than-the-stride),
[turning while walking does not follow the numbers](../api/walking.md#turning-while-walking-does-not-follow-the-numbers), and
[a counted ripple walk ends with one foot in the air](../api/walking.md#a-counted-ripple-walk-ends-with-one-foot-in-the-air).

How this is known: Hiwonder's code.

**Next:** [commands](walking-program-commands.md), the messages that make these generators and hand them to the working loop.

## Open questions

The commands that the original sends are settled. Open is what the real robot does with those that were never sent: the ripple gait, a walk at a velocity, and a walk with a turn in it.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **A whole counted walk:** on a stand, record `/servo_controller` during `gait` 1, stride 40, height 15, time 1.0, 2 steps, and compare with the ripple lines under "Check your copy". It confirms the ripple gait.
- TODO(robot-on): **A whole walk at a velocity:** on a stand, record `/servo_controller` for 0.03 m/s ahead, then 0.06 m/s, then the stop, and compare the number of messages: 38, cycles of 50, and 12 before each change.
- TODO(robot-on): **How far the robot goes:** on the floor, walk one step with stride 40 and `rotation` 0.2 and one with `direction` pi/2 and `rotation` 0.2. By the code the first turns by about 3.5 degrees and the second does not move the robot.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/kinematics/kinematics/kinematics.so, gait tables at 0x48E4C
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
