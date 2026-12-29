<!--
title: Open questions
description: "How much is not known yet -- counted by how each point can be found out, with links to the full work lists."
part: overview
status: draft
order: 10
group: For looking things up and contributing
-->
# Open questions

An open question marks something that this documentation cannot tell you about the robot yet. It stands where the answer would
stand, so that you do not mistake a gap for a fact, and it says how the answer can be found. Most answers need the robot
itself, switched on or taken apart. The others need a document, a reply from Hiwonder (the maker), or somebody to write up what the
author already holds. If a value you need is open, do not put in what is usual for such parts: find it out first, or do without it.
If you own a ROSpider, you can close many questions without opening the robot.

The counts on this page come from the documentation itself: the build script, `tools/build.py`, which makes the tables of all pages, counts the marks each time it runs. To learn
whether one certain value is open, look at the page about that part. To choose something to find out, stay here.

## How a gap gets closed

A gap is closed by an answer that somebody finds and enters. The drawing shows the way there: the mark puts the gap on one of four
work lists, and from each list the answer comes back to the page together with its evidence.

```mermaid
flowchart TB
  gap["A gap, marked on the page<br/>about that part"]
  gap -->|"read or test it<br/>while the robot runs"| on["List for the robot<br/>switched on"]
  gap -->|"photograph or<br/>measure it inside"| inside["List for the<br/>teardown"]
  gap -->|"look it up,<br/>or ask Hiwonder"| ask["List to look up<br/>or ask"]
  gap -->|"write up what<br/>the author holds"| saved["List for the<br/>saved files"]
  on --> answer["The answer, entered<br/>with its evidence"]
  inside --> answer
  ask --> answer
  saved --> answer
  answer -->|"the pages are built again"| done["The page shows the fact,<br/>and the list has dropped the gap"]
```

Take the revision of the control board, the maker's board that drives the servos. It is printed on the board, and nobody has read
it on the examined robot yet. The maker's public schematic says V1.0, but a board as built can differ from its drawing. So the table in
[as examined](as-examined.md) shows `unknown (photograph it during the teardown)` in place of a value, and the build script
copies the gap to the list for the teardown.

Suppose you open your robot and photograph the printed text. You enter the text together with the photograph, as
[contributing](../CONTRIBUTING.md#adding-a-fact) describes, and say which robot it came from. When the build script runs again, the value
stands in the table and that line is gone from the list. The page about the
[control board](../hardware/control-board.md#open-questions) asks for the same text in a note at its end. You remove such a note by
hand, and then its line leaves the list too.

Two things follow from this. An answer closes a question only if it comes with something that a reader can open, such as a photograph, the
output of a command or a place in a document. And "unknown" in a table does not mean that the robot lacks the thing.

How this is known: a mark is either a value marked unknown in a data file or a `TODO(...)` line at the end of a page.
[Conventions](conventions.md#what-is-not-known-yet) explains both.

## How many questions are open

Because every gap carries such a mark, the open points can be counted. The table sorts them by the way to the answer. Pick the row that fits what you have at hand: a
running robot, an opened one, or only documents.

<!-- BEGIN GENERATED unknowns files=all todos=all count=yes -->
| How it can be found out | Open points |
|---|---|
| Photograph it during the teardown | 290 |
| Measure it during the teardown | 166 |
| Read it from the robot while it is switched on | 623 |
| Write it up from the author's saved copies | 51 |
| Look it up in the part maker's documents | 41 |
| Ask Hiwonder | 100 |
| Cannot be found without special equipment | 8 |
<!-- END GENERATED -->

The row for the robot switched on is the largest, so sessions with a running robot can close the most. The numbers count
marks, not separate questions: the revision of the control board alone is marked in more than one place. So one reading or one photograph often closes several.

Open points also decide how far you can trust a whole page. A page counts as "checked" only when the evidence for every fact on it is in this
repository and nothing on it is open ([status of a page](conventions.md#status-of-a-page)). This is how far the pages are:

<!-- BEGIN GENERATED progress -->
155 of the 156 pages outside the overview hold more than an outline, and none is checked against evidence kept here. [1279 open points](open-questions.md) are listed.
<!-- END GENERATED -->

So judge a fact by the mark beside it, not by the page it stands on.

## Which list to work from

To close a question, open the list that fits your occasion. Together the four lists hold every point in full, and each line names the
page or data file in which the answer belongs.

### With the robot switched on

HAZARD: Some points on the list for the robot switched on are tests that move the robot, let a joint go limp or restart the control board. Do those
last, with the body and the arm on supports and somebody at the power switch; read [hazards](hazards.md) first.

The list is [open questions for the robot switched on](open-questions-robot-on.md). Begin with the points that only read something, but read
the page about the part first, because even a request for a value can do harm. By the maker's code, one that asks for a servo's voltage or
torque state through ROS, the software that joins the robot's programs,
[ends the program through which all 24 servos are commanded](../api/servo-control.md#ask-a-servo-where-it-really-is) (not tried on the robot).

### With the robot opened

The list is [open questions for the teardown](open-questions-teardown.md). It says what to photograph and measure, but not in which order.
Work by the [teardown plan](../teardown/teardown-plan.md) instead, because it turns the list into an order of work and holds the safety rules.

### At a desk

Two lists need no robot. [Open questions to look up or ask](open-questions-other.md) is for you if you can search documents or write to
the maker. It also holds the few points that cannot be found without special equipment.

[Open questions answered by saved files](open-questions-saved-files.md) wait only for somebody to write them up. Most of them rest on private copies
that only the author has; that page names the few that you can answer from public material.

**Next:** the largest list, [open questions for the robot switched on](open-questions-robot-on.md), which also says how to order a session.
[Contributing](../CONTRIBUTING.md) says how to hand in an answer.

## References

<!-- BEGIN GENERATED references -->
_Nothing cited yet._

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
