<!--
title: Conventions
description: "How to read a fact in this spec -- the words for where a part comes from and how a fact is known, evidence pointers, units, names and number formats."
part: overview
status: draft
order: 6
group: For looking things up and contributing
-->
# Conventions

Two marks tell you what you may do with a fact in this spec. **Known by** says how the fact was established, and so how far to
trust it. **Origin** says whether you could get a part without buying this robot. The marks are needed because the sources are
unequal. Some facts were read on one examined robot. Others come from the code or the manuals of the maker, Hiwonder, and the
manuals contradict the robot in places. Some facts are only reasoned. Remember one rule: never wire anything, or set a position, a
speed or a voltage, from a value marked "inferred", because nobody has checked it.

What this page rests on: the marks are this spec's own rules. Each is a closed list of words, and the check script of this repository
refuses any other word. About the robot itself the page states little: one servo as an example, some names, and the axes of the body.
The axes were read in the maker's code and not tried on the robot.

The drawing leads from a value in a table to what you may do with it. See where it begins: a mark in the value's own cell counts before the
mark of the row.

```mermaid
flowchart LR
  value["A value<br/>in a table"] --> own{"Mark in<br/>its cell?"}
  own -- "yes: take it" --> mark{"Which<br/>mark?"}
  own -- "no: take the row's<br/>Known by" --> mark
  mark -- "measured, seen,<br/>Hiwonder's code" --> use["Use it"]
  mark -- "Hiwonder's document" --> says["Use it as<br/>Hiwonder's statement"]
  mark -- "part maker's document" --> part["Use it for the part's limits,<br/>not for its set-up here"]
  mark -- "Hiwonder's schematic,<br/>Hiwonder's firmware file" --> confirm["Understand by it,<br/>confirm on the robot"]
  mark -- "inferred" --> check["Set and wire nothing by it<br/>until it is checked"]
  mark -- "unknown" --> stop["Stop and ask"]
```

## How to read one row

Suppose the left front knee fails and you want to replace its servo, one of the 24 motors that move the joints. This row describes it.
The highest position is in counts, the unit in which a [servo](../hardware/servos.md) measures its angle:

<!-- BEGIN GENERATED table file=data/hardware/servos.yaml columns=servo_id,joint,model,limit_high,origin,known_by where=servo_id:1 notes=no -->
| Servo ID | Joint | Model | Highest position | Origin | Known by |
|---|---|---|---|---|---|
| 1 | tibla_LF_joint (Hiwonder's code) | HX-35H (inferred) | 1000 | off the shelf | measured |
<!-- END GENERATED -->

Start at the right. "Known by" says "measured", so the ID and the highest position were read from the examined robot, and you may use
them. This mark covers every value in the row that has no mark of its own.

Two values do have their own, in brackets. The joint's name was read in the maker's code. The model is only "inferred". Nobody has read this
servo's label, so read it before you order a replacement. If the maker's manual alone had named the model, the cell would
read `HX-35H (Hiwonder's document)`.

"Origin" says "off the shelf", so you can buy such a servo separately, without the robot.

Next, look below the table, where a row can have a note. "Reasoning:" says why a row is inferred. "Another source says:" gives a
statement that lost against the one in the row. "Applies to:" says that the fact is about something other than the examined robot.

The proof comes last. It is an [evidence pointer](#evidence-pointers), which names the reading, file or document behind the fact.
Some tables show it in a column. For the others it stands in the data file, and
[CONTRIBUTING](../CONTRIBUTING.md#adding-a-fact) says how to find that file. The data file also gives the reasoning behind a single
inferred cell. Here it is that the maker's robot model has a housing of the HX-35H's shape at this joint.

Running text carries fewer marks. A section can end with a line that begins "How this is known:", which holds for the whole section. Inside the
text, "(not tried on the robot)" stands beside a command or behavior that nobody ran. "(inferred)" stands beside a value that could mislead
somebody who sets, wires or buys by it.

This has two consequences. A row marked "measured" can still hold a cell that is only inferred, so read the cell before you use it. And
a row that shows no proof still has one, unless it says "unknown".

## How a fact is known (Known by)

The mark that you found in the row is one of nine. The table begins with the strongest basis, a reading on the robot, and ends with
reasoning and with what is not known. Find your mark in the column "Shown as", and read the last column before you act on the value.

<!-- BEGIN GENERATED words list=known_by -->
| Word in data files | Shown as | Meaning | What you may do with the value |
| --- | --- | --- | --- |
| `measured` | measured | Measured or queried on the examined robot: a meter, a caliper, a scale, the output of a command, a recording. | Use it. |
| `seen` | seen | Read by eye off the examined robot: a marking, label or printed board text that is legible in a named photograph. | Use it. |
| `maker-code` | Hiwonder's code | Read from the maker's source code or configuration files, at a named version. | Use it. If it commands motion and was not also run on the robot, say so. |
| `maker-firmware` | Hiwonder's firmware file | Read out of the maker's published firmware file for the control board by examining its bytes; the program was not run under a debugger. The examined board probably runs another version (inferred). | Use it for understanding. Confirm on the robot before relying on it. |
| `maker-schematic` | Hiwonder's schematic | Read from the maker's schematic. The board as built can differ from the drawing. | Use it for understanding. Confirm with a meter before wiring to it. |
| `maker-document` | Hiwonder's document | Stated in the maker's manual, product page, video, or a reply by its staff. The maker's documents contradict the robot in places. | Use it, and say that it is the maker's statement. |
| `part-datasheet` | part maker's document | Stated by the maker of an off-the-shelf part about that part in general: in a data sheet, a manual, public documentation or public source code. | Use it for the part's limits, not for how this robot sets the part up. |
| `inferred` | inferred | Reasoned from other facts. The reasoning is written beside it. | Do not use it to set a position, a speed, a voltage or a register, or to wire anything, until it has been checked. |
| `unknown` | unknown | Not known. How to find out is written beside it. | Stop and ask; never guess. |
<!-- END GENERATED -->

Two rows ask for a second look before you act. A schematic shows a board as it was drawn, not as it was built, so confirm with a meter before you
wire by it. The firmware file is the program that the maker publishes for the control board, the circuit board that drives the servos. The
examined board probably runs another version (inferred), so confirm on the robot before you rely on it.

### Facts from the control board family

Documents about a related board prove even less. The maker sells two relatives of the control board: a general-purpose one, called
the "sister board" or RRC in this spec, and a smaller Lite board. It explains those in far more detail than the robot's own board
([the maker's material](maker-material.md#the-control-board-family)). But what their
documents or source code say is not a fact about the ROSpider's board:

- If the ROSpider's own schematic, firmware file or code shows the same, the fact rests on that source, not on the family's.
- If nothing of the ROSpider's shows it, the entry is marked `inferred`, and its reason names the family document.

Even a statement read out of the ROSpider's own [firmware file](references.md#maker-control-board-firmware) holds only for that published file.
The examined board gives no version to compare it with
([as examined](as-examined.md#the-control-boards-firmware-cannot-be-compared)).

## What is not known yet

Where no source gives an answer, the page says so, because nothing is left blank. An empty table does not mean that
the robot lacks the thing. It means that nobody has entered it yet. This table tells the ways of saying "not known" apart. The last column
matters only if you edit the spec:

| You read | It means | Written in the data file or page as |
|---|---|---|
| `unknown (photograph it during the teardown)` | The value is not known. The brackets say how to find out. | `{unknown: <how to find out>}` |
| `not written up yet` | The author already holds the answer and has not entered it. | `{unknown: saved-files}` |
| `not recorded` | Nobody has entered that field yet. | the field is missing |
| `does not apply` | The field cannot apply to this thing. | `n/a` |
| `Not entered yet` | The table or section has no content so far. | the same words |
| a line under "Open questions" at the end of a page | Something is missing in the page's text. It is marked there and nowhere else. | `TODO(<how to find out>): what is missing` |

If you own a ROSpider, you can close some of these gaps: [Open questions](open-questions.md) lists every one of them, grouped by how to find
out. It is the work list for the teardown and for the next session with the robot switched on. The seven ways of finding out
are [explained below](#ways-to-find-out).

## Which robot a fact applies to

Even a measured fact is known for one unit only. Every fact is about the [examined robot](as-examined.md#the-examined-robot), unless a line under its
table says "Applies to" something else. The robot is sold in several
kits and with several computers, so [compare yours](as-examined.md#compare-your-robot) before you rely on a value.

The spec sets out to describe the robot as it is sold. If a reading was taken with a different set-up, its record says so.

## When sources disagree

Two sources can also say different things about the same robot. Then the first of these that speaks about the point wins:

1. what was measured or seen on the examined robot;
2. the maker's code and its firmware file, each for what that program does;
3. the maker's schematic;
4. the maker's documents.

The losing statement is not dropped, so that you recognize it when you meet it in the maker's manual. Where it stands tells you whether
the robot has settled the point:

- **Settled:** the statement is in the record's `conflict` text. You read it under the table, after "Another source says:", and in the list
  ["What the losing source says"](known-problems.md#what-the-losing-source-says).
- **Not settled:** the disagreement is an entry of its own under ["Sources that disagree"](known-problems.md#sources-that-disagree), and never in the
  other list as well.

## Where a part comes from (Origin)

All of this was about trust. The second mark, "Origin", answers another question: if you need this part again, can you get it separately from the
robot? It is used for software as well as for hardware. In the table, "the maker" is Hiwonder, as everywhere in this spec.

<!-- BEGIN GENERATED words list=origin -->
| Word in data files | Shown as | Meaning |
| --- | --- | --- |
| `off-the-shelf` | off the shelf | A catalog product or public software that exists apart from this robot and is used unchanged. You can buy or download it separately. The Made by column says from whom; it can be the maker itself (its bus servos are sold separately). |
| `off-the-shelf-modified` | off the shelf, modified | Somebody else's product or software whose own content the maker changed: patched source, a variant built for the maker. Settings alone do not count; the entry says what was changed. |
| `maker-custom` | custom (Hiwonder) | Designed or written by the maker for this robot or its robot line, and not a product of its own. |
| `owner-added` | owner added | Not part of the robot as sold. Added by an owner, including the tools and examples in this repository. |
| `unknown` | unknown | Not established yet. |
<!-- END GENERATED -->

A part marked "custom (Hiwonder)" is the hard case for a repair or a rebuild, because it is not a product of its own. But the mark
describes the part as a whole, and what is inside can have another origin. A board has its chips, for example, and a container has its
software. Such a part is broken down on its own page, and its row says what is in it.

Origin says nothing about whether source code or design files are public. Where that matters (software, firmware, boards) a
separate column says so.

## Units, axes and number formats

Once you trust a value, you need its unit and its direction. Quantities are in SI units, written with a space: `11.1 V`, `41 mm`, `0.2 rad`. A
column or field name carries its unit (`voltage_mv`, "Stride (mm)"). Look twice in two places:

- **Servo positions** are in the servo's own counts, 0 to 1000. [Servos](../hardware/servos.md) says what a count is as an angle.
- **Messages of ROS,** the system through which the robot's programs talk to each other, are described in the units that they really carry.
  These follow the ROS convention (REP 103: meters, radians, seconds) except where a row says otherwise. Departures are listed on the page
  of the interface concerned.

### Body axes

A position on the body also needs a direction. Seen from the robot, x points forward, y to the left and z up, as in the maker's robot model. The front is the end with the lidar (the
laser scanner) and the arm. [This drawing](../images/servos/robot-from-above-with-servo-ids.svg) shows the axes on the robot from above.

Positions on the body are counted from the point `base_link`, which lies on the center line of the body. A second
point, `base_footprint`, is 0.116 m below it. Its name suggests the floor, but in the normal stance it is not at the floor.
So do not take heights above ground from it. Where it lies is on [mechanical](../hardware/mechanical.md), under
[axes and reference point](../hardware/mechanical.md#axes-and-reference-point).

How this is known: the axes and both points from [Hiwonder's code](references.md#maker-code), not tried on the robot. The places of legs and
frames are in `src/simulations/rospider_description/urdf/base.urdf.xacro`, those of lidar and arm in the two files beside it.

### Number formats

Four more habits of writing matter when you compare a value with another source:

- Dates are written `2026-12-28`.
- Hexadecimal numbers are written `0x2A`, with capital digits.
- An address on the I2C bus, a bus that joins chips, is the 7-bit address and is labeled so.
- The direction in a pin table is as seen from the board the table belongs to: an output leaves that board.

## Reference

These lists are for looking up: the names, the pointers to proof, and the words used by those who fill the gaps.

### Names

Look here when the maker's manual or a program uses a name that you do not find in this spec. The same thing often has several names, and the
table lists the ones that are known to be the same. The maker's identifiers are kept exactly as spelled, in code
type, because a program finds them only that way. That includes its misspellings, such as `tibla` for tibia.

| This spec says | Also called | What it is |
|---|---|---|
| the maker | Hiwonder | company |
| the computer | Jetson Nano, host name `jetauto` | board, host |
| the container | Docker container `rospider` | where ROS 2 runs |
| control board | `ROSpider Controller`, "STM32 controller", `/dev/rrc` | the maker's board that drives the servos; the last name is its device path on the computer |
| sister board | "RRC", "ROS Robot Controller", "ROS Robot Control Board" | another control board of the maker, not in this robot; the device path `/dev/rrc` is a leftover of its name (inferred) |
| expansion board | "JetsonAdapter" in another Hiwonder manual | the board on the computer's 40-pin header, with buttons `KEY1` and `KEY2` |
| walking program | node `/controller` | the first of the three programs that a walking command passes |
| servo program | node `/controller_manager` | the second; it takes the positions of the joints |
| board driver | node `ros_robot_controller`, listed as `/ros_robot_controller` | the third; it talks to the control board |
| position filter | node `ekf_filter_node`, topic `/odom` | the program that estimates the robot's position |
| display | "OLED", topic `/ros_robot_controller/set_oled` | the small text display that the control board drives |
| gamepad | "wireless controller", "wireless handle", "PS2 controller", topic `/ros_robot_controller/joy` | the hand controller that comes with the robot |
| legs | `LF`, `LM`, `LR`, `RF`, `RM`, `RR` (left or right; front, middle, rear) | leg names in the maker's joint names |
| leg joints | `coxa`, `femur`, `tibla` (hip turn, upper leg, lower leg) | joint names in the maker's code |
| arm | "robotic arm", joints `joint1` to `joint5` and `r_joint`, servo IDs 19 to 24 | the gripper assembly that carries the depth camera |

A node is a running program of ROS, and a topic is a named channel on which nodes send messages ([ROS 2 basics](../api/ros2-basics.md)).
Two names mislead most easily. `ros_robot_controller` is the program and not the board, and "ROS Robot Controller" is a different board. The
maker's code also numbers the leg joints in a second way, besides the servo ID, so check which number a program wants. Both numberings are
on [servos](../hardware/servos.md).

How this is known: the node names of the three motion programs were measured on 2026-12-29. The leg and joint names are from Hiwonder's code. That
`/dev/rrc` is a leftover is inferred.

### Evidence pointers

Every fact that is not `unknown` points at what it rests on. The beginning of the pointer tells you where to look, and whether you can look at all:
the last two kinds lead to something that is not public.

| Pointer | Points at |
|---|---|
| `evidence/...` | A capture kept in this repository: command output, a measurement note, a recording summary. |
| `images/...` | A photograph or drawing in this repository. |
| `upstream/...` | An unchanged copy of one of the maker's openly licensed files, at the version named in [references](references.md#maker-code). |
| `examples/...` | A program in this repository that was run on the robot. |
| `source:<id> <place>` | A document or code base outside this repository, listed in [references](references.md) under that id; the place is a file and line, a section, a sheet or a page. |
| `source:maker-control-board-firmware address 0x...` | A place in the control board's [firmware file](references.md#maker-control-board-firmware): the address in the microcontroller's memory at which the code or the text stands once the file is loaded. The file begins at 0x08000000. |
| `robot:<path>` | A file on the robot's storage as shipped that is not public. It is described here, never copied. |
| `pending: <what>` | Evidence that the owner holds and has not yet cleaned and added here. Allowed only while a page is a template or a draft. |

What begins with `pending:` exists, but you cannot check it yet. The limit of servo 1 in the example above is such a case. So are most
readings of 2026-12-28 and some of 2026-12-29. The others are in [evidence](../evidence/README.md), among them what
the walking program sent to the leg servos on 2026-12-28.

A page's text cites a document by a link to its entry in [references](references.md). The last section of every page, "References", is
generated: it lists what the text cites and what the rows and hazards shown on the page rest on.

### Ways to find out

An unknown value names one of seven ways to settle it. Two need the robot taken apart, and one needs it switched on. The others need a
document, the maker, the author's own copies or special equipment. In tables you read the words of the second column. Whoever enters a gap
writes the word of the first.

<details>
<summary>The seven words for how to find out, with their meaning</summary>

<!-- BEGIN GENERATED words list=find_by -->
| Word in data files | Shown as | Meaning |
| --- | --- | --- |
| `teardown-photo` | photograph it during the teardown | A picture taken with the robot open settles it. |
| `teardown-measure` | measure it during the teardown | With the battery out: ruler, caliper, scale or meter. |
| `robot-on` | read it from the robot while it is switched on | Read or measured while the robot runs: a command, a recording, a voltage or current. |
| `saved-files` | write it up from the author's saved copies | The author already has the answer in private copies (a backup of the robot's storage, saved command output, the maker's code and schematic) and has not written it up; other readers do not have these files. A table cell then says "not written up yet". |
| `part-document` | look it up in the part maker's documents | A data sheet or manual of the part's manufacturer. |
| `ask-maker` | ask Hiwonder | Only the maker can say. |
| `not-findable` | cannot be found without special equipment | What was tried is noted. |
<!-- END GENERATED -->

</details>

### Status of a page

A whole page has a status too, which says how far its facts have been checked. It stands at the top of the page's file, in a comment that GitHub
does not show:

| Status | Meaning |
|---|---|
| `template` | Headings and open points only. The indexes mark such a page with "(outline)". |
| `draft` | Facts entered, not all of them checked against evidence kept here. |
| `checked` | Every fact shown has its evidence in this repository and nothing on the page is open. |

No page is marked `checked` yet. So judge by the mark beside the fact, not by the page.

**Next:** the [index](index.md) leads from a name to its page, and [references](references.md) from a citation to its document. If you have
not compared your robot with the examined one yet, do that first on [as examined](as-examined.md).

## Open questions

Nobody has yet tried on the robot which way the body axes point. The directions of walking and turning that were measured fit them, but
until somebody tries it, take the axes as what the maker's code says.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Units, axes and number formats:** confirm the body axes on the robot: which way it goes for a positive x and for a positive y. Walking with direction 0 (ahead) and turning with a positive rotation (to the left) fit them; both were measured on 2026-12-28.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](references.md#maker-code))
  - src/driver/servo_controller/config/servo_controller.yaml
  - src/simulations/rospider_description/meshes/body/tibla_LF.STL
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](references.md#maker-control-board-firmware))
- [HX-35H 3-D model](https://drive.google.com/drive/folders/1_tpJxnGVpeM9kDzE4QAY48hutJIl4CJP#HX-35H.stp) ([details](references.md#maker-hx-35h-3d-model))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
