# Overview

The whole robot comes first here: what it is made of, how to take the first steps with it, and what can go wrong. The ROSpider
senses with a lidar and a depth camera, decides on a small computer, and moves 24 servos through a control board. The
drawing shows this loop. Notice what is missing in it: no arrow leads back from the legs and the arm. The robot's programs
report the joint positions that they commanded, not the ones that the servos reached
([known problems](known-problems.md#joint-and-servo-state-topics-report-commands-not-measurements)).

```mermaid
flowchart TB
  senses[Lidar and depth camera] -- distances and pictures --> computer[Computer with the robot's programs]
  computer -- joint positions --> board[Control board]
  board -- "battery voltage, turning rate" --> computer
  board -- "commands and power" --> servos[Legs and arm]
```

That gap explains much of this part. No program on the robot judges whether a command is dangerous or checks that a step
went well, so the hazards stand near the front, directly after the first walk. All of it was written from one examined robot, so the next page tells
which robot that was, and the one after it what did not work there as expected. These five pages are meant to be read in order. The last group is
for looking things up: it explains the marks beside each fact and lists names, documents and [open questions](open-questions.md).

- To walk the robot today, read the [quick start](quick-start.md), which shows the hazards of its steps.
- To understand what you own, read the [system overview](system-overview.md).
- To judge whether a value holds for your robot, read [as examined](as-examined.md) and [conventions](conventions.md).
- To find out why something behaves oddly, look in [known problems](known-problems.md).
- To find a name, use the [index from A to Z](index.md); for the maker's manuals and downloads, [the maker's material](maker-material.md).

<!-- BEGIN GENERATED index part=overview -->
- [System overview](system-overview.md) -- The whole robot on one page -- which parts there are, what talks to what, and which parts are off the shelf and which are the maker's own.
- [Quick start](quick-start.md) -- From switching the robot on to five steps across the floor -- what to check first, the way into its programs, the stop, the walk, and how to switch it off without dropping it.
- [Hazards](hazards.md) -- Every known way to hurt someone or damage the robot -- also those that leave it moving out of control, each with what to do instead and how to recover.
- [As examined](as-examined.md) -- Which robot this spec describes -- kit, computer, board revisions and software versions of the one examined unit -- and how to tell whether yours is the same.
- [Known problems](known-problems.md) -- What is broken, surprising or wrongly documented -- defects, behavior that surprises a programmer, errors in the maker's documents and points on which sources disagree, each with its cause and what to do.

## For looking things up and contributing

- [Conventions](conventions.md) -- How to read a fact in this spec -- the words for where a part comes from and how a fact is known, evidence pointers, units, names and number formats.
- [Index](index.md) -- Look up a name from A to Z -- parts, chips, topics, services, nodes, packages, settings and scripts, each with a link to where it is described.
- [References](references.md) -- Data sheets, manuals, the maker's material and source code -- the edition read, its terms, and which pages cite it.
- [The maker's material](maker-material.md) -- Where the maker's manuals, downloads and code are -- what each place holds, what this spec took from it, what is broken or misleading there, and what the maker does not publish.
- [Open questions](open-questions.md) -- How much is not known yet -- counted by how each point can be found out, with links to the full work lists.
- [Open questions for the robot switched on](open-questions-robot-on.md) -- What to read from the robot while it runs -- for the next session with it switched on.
- [Open questions for the teardown](open-questions-teardown.md) -- What can only be found by opening the robot -- what to photograph and what to measure.
- [Open questions answered by saved files](open-questions-saved-files.md) -- What is known from saved files but not written up -- from captures, the backup image, the maker's code and its schematic.
- [Open questions to look up or ask](open-questions-other.md) -- What to look up in documents or ask the maker -- also what cannot be found without special equipment.
<!-- END GENERATED -->
