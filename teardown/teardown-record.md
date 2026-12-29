<!--
title: Teardown record
description: "The log of a teardown, read backward to refit the robot -- each step with its fasteners and unplugged cables, notes for refitting, the photographs, and the checks that show whether everything works again. Still empty."
part: teardown
status: template
order: 3
-->
# Teardown record

The teardown record leads an opened robot back to a working one. It keeps every step of taking the robot apart: which part came off, which screws held it,
and which cables were unplugged. You refit the robot by reading these steps from the last to the first, so a step that was not written down is missing when you need it. The
[teardown plan](teardown-plan.md) says what to do, and the record says what was done. What was learned about a part stands on that part's own page.
Remember one thing: the record is still empty, so it cannot guide a refit yet.

The examined robot has not been taken apart. What follows therefore rests on the plan: it shows how the record is meant to work, and nobody has tried it.
Read first: the [safety rules](teardown-plan.md#safety-rules) of the plan.

The drawing shows two loops. In the upper one the robot comes apart and the step numbers rise; in the lower one it is refitted and they fall.

```mermaid
flowchart TB
  gate["Battery out,<br/>no voltage left"] --> tag["Photograph the part,<br/>tag its cables"]
  tag --> off["Take out the screws, unplug<br/>the cables, take the part off"]
  off --> enter["Enter the step<br/>in the record"]
  enter -- "next part,<br/>next higher number" --> tag
  enter -- "all planned parts are off" --> back["Read the step with the<br/>highest number left"]
  back --> refit["Put that part back"]
  refit -- "next lower<br/>number" --> back
  refit -- "all back but the covers" --> checks["Check voltages,<br/>servos and sensors"]
  checks --> close["Fit the covers,<br/>check again"]
```

## How a step gets into the record and back out

Follow one part, the computer (a Jetson Nano). By the maker's manual [two M2.5 screws and two M2.5 standoffs](../hardware/mechanical.md#plates-bearings-and-fasteners), which are threaded
spacers, hold it on its plate. By the maker's documents [two cables](../hardware/wiring.md#all-cables) join it to the control board, the maker's board that feeds it and drives the servos. One brings the supply, the other carries the data.

You photograph the computer in its place and put a numbered tag on both halves of each plug. In one picture you mark the fasteners. Then you take them out, each kind into a tray cell of its own,
and measure one of each with the caliper, because the manual gives no length for them.

Before you touch the next part, you enter the step. It gets the next free number. Screws and standoffs are two kinds of fastener, so the step gets two entries with the same
number. Each names the part, and the kind, count, thread, length and driver of its fasteners. The step also names the tag numbers of the cables, and a note says what to watch when the computer goes back.

On the way back you meet the same step from the other side. Its number tells you when the computer's turn comes. Its entries tell you which fasteners to take from the tray, and the tag numbers tell
you which plugs belong together.

Two things follow for whoever keeps the record:

- **The order is information.** A step entered late or out of order sends you wrong when you refit.
- **The tags belong to the record.** Its cable numbers mean nothing without them, so leave the tags on until [layer 12](refitting-and-first-power-on.md#layer-12-closing-and-last-measurements), when the body closes.

How this is known: the way of working is that of the [teardown plan](teardown-plan.md#what-to-do-at-every-layer). The fasteners are from the maker's manual and were not checked on the examined robot; how each cable is known stands on [wiring](../hardware/wiring.md#all-cables).

## Fill in the record

On the way out you write the record while you work, because a detail that you miss now means opening the robot again. An entry is a record in a data file,
and the build script makes the tables of this page from it.

1. After each step, before you start the next, add its records to `data/hardware/fasteners.yaml`: one record per group of identical fasteners. A step that
   only unplugs cables gets one record with `n/a` for the fastener. The file also has fields for the shape of the head and the color, which tell similar screws apart.
2. After each layer (a stage of the plan), add one record per published photograph to `data/hardware/photographs.yaml`. [Clean the pictures](teardown-photographs-and-measurements.md#preparing-photographs-for-publishing) first, because this repository is public.
3. Write meter, caliper and scale readings in the note file described under [writing down measurements](teardown-photographs-and-measurements.md#writing-down-measurements). Then
   enter them in the data file of the page they belong to.
4. Keep the servo positions of the reference pose in your private notes, because they belong to one robot only. Here goes only whether they agreed.
5. When an answer is in, remove its line from the list at the end of this page, and run the build script as [CONTRIBUTING](../CONTRIBUTING.md) says.

## Refit the robot with the record

On the way back you read what you wrote. You start when all planned layers are done, or when you stop early and want the robot back. The battery is out and stays out during these three steps.
They are the part of layer 10 that uses the record; follow the full procedure under [refitting and first power-on](refitting-and-first-power-on.md) (not tried on the robot).

1. Find the highest number under [steps and fasteners](#steps-and-fasteners). Put that part back with the fasteners of its rows, and start every screw by hand.
2. Look up the same number under [cables unplugged](#cables-unplugged-and-refitting-notes), and read the note before you plug anything in.
3. Go on with the next lower number, down to 1. If a screw or part is left over, find out where it belongs before you go on.

In two points you do not follow the record, because the first power-on is a test. The covers over the boards stay off until layer 12, and some plugs stay out
until the voltages are proven right. [Layer 10](refitting-and-first-power-on.md#layer-10-refitting-and-first-power-on-body-still-open) names these plugs in its step 2 and says when they go in.

During the checks that follow, the battery goes in and out more than once. Two things can go wrong then:

<!-- BEGIN GENERATED hazards id=battery-side-unprotected form=short -->
- HAZARD: By the schematic battery input, charger jack and servo sockets have no fuse, and the charger jack always carries battery voltage. ([full text](../hardware/power.md#what-is-protected-and-what-is-not))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

So check the polarity before you fit the battery, because a reversed one can destroy the control board or start a fire. Support the body and the arm before you switch off.

Until the record is filled in, three other places help: the maker's [screws](../hardware/mechanical.md#plates-bearings-and-fasteners), the list of [all cables](../hardware/wiring.md#all-cables), and
the order in which the [opened body](teardown-plan.md#layer-6-the-opened-body) is expected to come apart. None of these was checked inside the examined robot.

How this is known: the order of work is the plan's own; the missing fuse is read from the maker's schematic, and that the servos go limp is inferred.

## The record

Here is the record itself, in the order of the work. Nothing has been entered under any of its headings yet, so each one says what its entry will tell you.

### The sessions

The plan groups the layers into [six sessions](teardown-plan.md#the-layers-and-the-sessions), each meant for one sitting. The record begins with the days of the work, how far it went, and which layers of the plan were skipped and why. It also names the instruments with their
accuracy, because a length in the tables is only as good as the caliper behind it.

### Before opening

What was saved beforehand decides what can be compared afterward. This entry will say whether the state of the robot was saved, how its programs were kept from starting at power-on, and how that is undone.

It will also describe the [reference pose](teardown-plan.md#the-reference-pose), a pose of all joints that can be set again exactly. Comparing the servo positions in this pose
before and after the teardown shows whether every joint went back to its place.

### Battery and power gate

Once the state is saved, the battery comes out. Apart from the cover that hides the battery, nothing may come off until [layer 2 of the plan](teardown-plan.md#layer-2-the-battery-and-power-gate) is passed: battery out, and no voltage left. This entry will say whether each
check was passed, and at which points of each board. The values themselves belong on [power](../hardware/power.md).

### Steps and fasteners

Behind the gate the parts come off one by one, and this is the table to refit them from. Each row is one group of identical fasteners, in the order of removal. Start at the bottom, and take all rows with the same step number together.

<!-- BEGIN GENERATED table file=data/hardware/fasteners.yaml columns=step,part_removed,kind,quantity,thread,length_mm,driver sort=step -->
_Not entered yet._
<!-- END GENERATED -->

### Cables unplugged and refitting notes

A part is back in place only when its cables are too. This table has the same step numbers as the one before. It adds the layer of the plan, the numbers on the tags of the
cables, and what to watch when refitting. Where each cable runs is on [wiring](../hardware/wiring.md).

<!-- BEGIN GENERATED table file=data/hardware/fasteners.yaml columns=step,plan_layer,part_removed,cables_unplugged,refit_note sort=step notes=no -->
_Not entered yet._
<!-- END GENERATED -->

### Checks after refitting

A robot that is screwed together is not yet a robot that works, so the plan [checks it twice](refitting-and-first-power-on.md#how-the-power-comes-back). In layer 10 the covers over the boards are still off, and in layer 12 they are closed. The results will stand here in the order of the checks:

1. **Before the battery goes in:** whether a fastener or part was left over, and whether any supply had a short to ground.
2. **At the first power-on:** whether voltage and polarity were right on the computer's supply cable and at a servo socket, before anything was plugged in there.
3. **Before the first movement:** whether every servo has its old position in the reference pose, answers, and has its old settings, and whether the USB devices and serial ports are the same as before.
4. **With the robot's programs running again:** whether they start at power-on as before, whether the motion sensor, the lidar and the depth camera send data, and whether every joint moves the right way.
5. **With the body closed:** whether the robot stands level and walks on the floor, and whether the battery voltage it reports agrees with the cell checker.

The order matters, because each check protects the parts that the next one puts at risk.

### Damage and surprises

The last entry is for whoever opens a robot next. It will list anything broken, worn, replaced or fitted differently than before, and everything that did not go as the plan says.

## Reference

The pictures are listed apart from the steps, because you look them up for one part and do not read them in order.

### Photographs taken

Use this table to find the picture of a plug or board as it was before the step you are undoing. Each published photograph will have one row: its file, what it shows, from which side, for which item of the plan,
on which page it is used, and the day it was taken.

<!-- BEGIN GENERATED table file=data/hardware/photographs.yaml columns=file,shows,view,plan_item,page,taken_on sort=file -->
_Not entered yet._
<!-- END GENERATED -->

**Next:** [refitting and first power-on](refitting-and-first-power-on.md), which brings the robot back; read it before you open anything, because the way back starts with what you save in [layer 1](teardown-plan.md#layer-1-switched-on-before-anything-is-opened).

## Open questions

Every line below is open for the same reason: the teardown has not begun. For you this means that the screws and the order of removal are known only
from the maker's documents and robot model, and that the way back is untried. While you work, the lines serve as a checklist of what to enter.

<!-- BEGIN GENERATED unknowns files=data/hardware/fasteners.yaml,data/hardware/photographs.yaml -->
_No records entered yet; what is missing is in the list below._
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **The sessions:** enter the dates of the work, how far the teardown went, and which layers of the plan were skipped and why.
- TODO(teardown-measure): **The sessions:** enter the instruments used (caliper, scale, meter, clamp meter, oscilloscope, logic analyzer) with their stated accuracy.
- TODO(robot-on): **Before opening:** state that the state of the robot was saved, that its programs were kept from starting at power-on, and how that is undone.
- TODO(robot-on): **Before opening:** describe the reference pose, joint by joint, and state how closely two readings of it agreed.
- TODO(teardown-photo): **Battery and power gate:** state that the pack was looked over and showed none of the stop signs.
- TODO(teardown-measure): **Battery and power gate:** state that pack and cell voltages were read and were in the allowed range.
- TODO(teardown-photo): **Battery and power gate:** state how the pack's leads end (plug, screw terminal or soldered) and how they were disconnected.
- TODO(teardown-measure): **Battery and power gate:** state that the check at the battery connection was made with the pack out and the power switch on, and list the points checked at each board before anything was unplugged from it.
- TODO(teardown-measure): **Steps and fasteners:** enter every group of fasteners, with the length measured by caliper.
- TODO(teardown-photo): **Cables unplugged and refitting notes:** enter the numbers of all cables unplugged in each step, and what to watch when refitting.
- TODO(teardown-photo): **Photographs taken:** enter every published photograph; list the plan items for which no usable photograph was made.
- TODO(teardown-photo): **Checks after refitting:** state whether any fastener or part was left over, and where it belonged.
- TODO(teardown-measure): **Checks after refitting:** state whether the resistance check found a short on any supply before the pack was fitted.
- TODO(robot-on): **Checks after refitting:** state whether voltage and polarity on the computer's supply cable and at a servo socket were right before anything was plugged in there.
- TODO(robot-on): **Checks after refitting:** state whether every servo's position in the reference pose agreed with the reading taken before the teardown, and what was corrected.
- TODO(robot-on): **Checks after refitting:** state whether every servo answers, and whether its stored settings equal those read before the teardown.
- TODO(robot-on): **Checks after refitting:** state whether the lists of USB devices and serial ports equal those saved before the teardown.
- TODO(robot-on): **Checks after refitting:** state whether the start of the robot's programs at power-on was turned back on and works.
- TODO(robot-on): **Checks after refitting:** state whether the motion sensor, the lidar and the depth camera all report data.
- TODO(robot-on): **Checks after refitting:** state whether the robot stands level and every joint moves the right way, first on the stand and then on the floor.
- TODO(robot-on): **Checks after refitting:** state whether the battery voltage reported by the robot agrees with the cell checker.
- TODO(teardown-photo): **Damage and surprises:** list anything broken, worn, replaced or fitted differently than before, and everything that did not go as the plan says.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic)): sheet 2, power input (J8, DC-IN, S1), servo sockets and 3.3 V supply (fuse F1)
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): section 1.3.1.2 (the plug behind the cover)

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
