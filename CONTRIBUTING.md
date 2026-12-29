# Contributing

How to correct or add a fact, for people and for AI agents. The check script enforces
most of this; run it before every commit. The folders are explained under
[What is in this repository](#what-is-in-this-repository).

```sh
pip install pyyaml
python3 tools/build.py            # rebuild the tables and llms.txt
python3 tools/build.py --check    # must print "0 problem(s)"
```

## The rules

1. **Evidence or nothing.** A fact needs something a reader can open: a capture in
   `evidence/`, a photograph in `images/`, a place in a listed source. No evidence means
   the entry is `unknown`, with how to find out. Never fill a gap with what is usual for
   such parts. `pending:` is only for evidence that exists and has not been added yet;
   name it. An AI agent writes `pending:` only for a capture that the user has shown it in the same
   conversation. A value that somebody only tells you is not measured: ask for the output.
2. **Say where the part comes from and how the fact is known.** Use the words in
   [overview/conventions.md](overview/conventions.md) and no others.
3. **One fact, one place.** Facts live in `data/`, and pages show them through generated
   tables. Page text may repeat a number where it explains something, if the same number
   stands in a table on the same page or on the page linked in that sentence. Give it with what it
   means ("about 0.2 m, so keep a meter free").
4. **Nothing private.** Nothing that identifies an owner, an owner's robot or network:
   no passwords, keys, network names, IP or hardware addresses, serial numbers, people's
   names, or pictures that show a home. No record, in any file, holds a password, key,
   token or account identifier, or says where one is stored. That includes the maker's
   shipped defaults: name the section of the maker's manual that prints one, not the value. Put your own private words in a file named
   `.private-words` (never committed); the check then refuses any file that holds one.
5. **Nothing that belongs to others.** Do not add files from the robot's storage, the
   maker's system image, manuals, schematics, firmware or data sheets. Describe and link.
   [NOTICE](NOTICE.md) says what may be copied and how. By contributing you confirm that the material is yours to
   give, and you license text, data and pictures under CC BY 4.0 and scripts and programs under MIT ([LICENSE](LICENSE.md)).
6. **Security only as [SECURITY](SECURITY.md) allows.** A finding that fits no row of its
   table is not written down here at all: not in a record, not in a note (notes are
   shown on the pages), not as a hint in a TODO line.
7. **State the robot.** A fact from another unit names its kit, computer, board revision
   and software version in `applies_to`.
8. **Plain ASCII, American spelling, one subject per page,** at most 500 lines of your own per page.

## Adding a fact

1. Find the data file. Above the table in which the fact should appear, the page's source has a line
   `<!-- BEGIN GENERATED table file=...`, which names it; the table in [AGENTS](AGENTS.md#where-to-look)
   lists the data files of every page. The `fields` block at the top of a data file says what each field
   means, its unit and the values allowed.
2. Add or change one record:

   ```yaml
   - id: servo-19                      # lowercase words, digits and hyphens; never reused
     servo_id: 19
     model: {unknown: teardown-photo, note: "read the label"}        # not known yet
     joint: {value: joint1, known_by: maker-code, evidence: "source:maker-code src/..."}
     limit_low: 20                     # plain values share the record's known_by
     origin: off-the-shelf
     known_by: measured
     evidence: ["evidence/2026-12-28-control-board/servos.txt"]
   ```

   A value that is known in a different way than the rest of its record carries its own
   `known_by` and `evidence`, as `joint` does above. `known_by: inferred` needs a
   `reason`.
3. Run `python3 tools/build.py`.

In a field definition, always put `meaning` in double quotes, and put the words yes, no,
on and off in quotes wherever they are values. Other keys of a field definition:
`required`, `values` (the closed list of allowed values), `label` (the column heading),
`must_be_known` (the value may not be unknown or `n/a`), and `ref` (the value must name
a page, written `ref: page`, or a value in another data file, written
`ref: "data/api/nodes.yaml#name"`). A field that cannot apply to a record is written
`n/a`. A data file whose list is finished says `complete: true` at its top; until then
its tables say that rows may be missing. A data file whose records people look up by name says
`index: <field>` at its top; each record is then in the [A to Z index](overview/index.md) under the
value of that field. Every data file and every record must be shown by a block on some page: a record that
no table's `where=` selects is refused.

A record's `note`, `reason`, `conflict` (what a losing source says) and `applies_to` are
printed under the first table that shows the record. Records of one table whose text is the same, word for
word, share one line. Give `notes=no` to the further
tables on one page that show the same records. A list that by its nature is never
finished (hazards, problems) says `open_ended: true` at its top.

A board's name is one word from a list that `chips.yaml`, `connectors.yaml`, `pins.yaml`
and `controls-and-lights.yaml` share; a new board is added to all four, and gets its tables on a page.

### Facts from the control board's firmware and its relatives

The control board of this robot, the program file published for it, and the maker's general-purpose boards are three
different things. Say which one a fact is about:

| Where you read it | `known_by` | `evidence` |
|---|---|---|
| The firmware file for this robot, `ROSpiderControllerM4.hex` | `maker-firmware` | `"source:maker-control-board-firmware address 0x0800F17A"`: the address in the chip's memory where the code or value stands |
| The schematic of this robot's board | `maker-schematic` | `"source:maker-schematic sheet 2, <circuit>"` |
| Documents, schematics, source projects or firmware of the general-purpose board or its Lite version (the ids that begin with `maker-rrc-`) | `inferred` | `"source:<id> <place>"`, with a `reason` that names the source and says why it should hold here |
| The examined board itself: a command answered, a light seen, a voltage metered | `measured` or `seen` | the capture or photograph |

- Write "by the maker's firmware file", never "the board does", until it was seen on a robot. Which program the examined
  board holds has not been read.
- Give an address only after you have looked at the bytes there yourself. A meaning worked out from code, such as "this
  value is the low-battery limit", says in the note what it was worked out from.
- What two readings of the same code disagree on is entered as unknown, with the test that settles it.

## Adding and citing a reference

Data sheets, manuals, standards, code and the maker's documents are listed once, in
`data/references.yaml`, and shown on [references](overview/references.md).

1. Open the document. Add one record: an `id` made of publisher, subject and kind of document,
   without the revision (`qst-qmi8658a-data-sheet`; what Hiwonder publishes begins with `maker-`; it is
   never changed), and the fields described at the
   top of the file. `date_read` is the day somebody opened the link and saw that edition; a
   link nobody has opened is not entered.
2. A value taken from it has `evidence: "source:<id> <place>"`, for example
   `"source:qst-qmi8658a-data-sheet section 5.3"`. `known_by: part-datasheet` is refused without a place.
3. Where to read more about a part goes in the `references` field of its record, a list of
   ids: `references: [qst-qmi8658a-data-sheet]`; not found yet: `{unknown: part-document}`; none
   exists: `n/a`. It proves nothing by itself. The files for chips, components, sensors, servo
   models, ROS packages, system packages and closed libraries have the field; as a table
   column it is headed Documents.
4. In page text, link to the entry and give the place after the link:
   `[QMI8658A data sheet](../overview/references.md#qst-qmi8658a-data-sheet) section 5.3`.
   A place is one of the words section, page, sheet, table, figure, chapter, line, topic or appendix with
   a number, a capital letter or a name in double quotes (`sheet A2`, `pages 3, 4 and 7`,
   `section "Power input"`), in parentheses or not. Nothing else may stand between the link and
   the place; the line may wrap there. Write every link as `[text](target)`.
   Never type the document's own web address on a page, and never link to a reference in a
   record's `note`, `reason` or `conflict`.

The "References" section at the end of every page and the "Cited by" lists follow by themselves.

## Adding evidence

- A capture goes in `evidence/<date>-<what>/`. Its first lines say the command that made
  it, the date and the state of the robot (standing, programs stopped, and so on).
- Before adding it, remove passwords, keys, tokens, account identifiers, addresses,
  serial numbers, network names, host names and names of people, and write at the top
  only "cleaned as CONTRIBUTING.md says"; do not list what was removed. Captures and upstream copies keep their own
  characters; the plain ASCII rule does not apply to them.
- A capture is never edited afterwards. A new reading is a new file.

## Photographs

- Your own photographs only. Boards straight on, with a ruler in the frame. Connectors
  from above, into the opening and from the latch side, with a millimeter ruler beside the
  pins. In a chip picture the chip fills at least a third of the frame and its text can be
  read in the published file.
- Every photograph under `images/` has a record in `data/hardware/photographs.yaml`.
- File name: `images/<page>/<part>-<view>-<subject>-<nn>.jpg`, lowercase, for example
  `images/control-board/control-board-top-imu-01.jpg`. Views: top, bottom, front, back,
  left, right, installed. An annotated copy adds `-annotated`.
- Published copies are about 2000 pixels on the long side. Originals stay out of the
  repository.
- Number the parts on an annotated board picture clockwise from the upper left, at most twelve on one copy. Put
  chips and connectors on separate copies.
- Remove location data from the file. Cover serial numbers, codes that hold them, and
  network addresses with a solid box, not a blur.
- **Cover the text on the robot's display** in every picture and video that shows the robot's front while it is on. Its
  first line is a network name made from the computer's serial number, its second a network address. To show how the
  display looks, first write other text to it
  ([how](api/using-display-and-controls.md#display)).
- Every picture on a page has alt text that says in words what it shows, and a table
  beside it that carries the facts. A picture is never the only place a fact is written.
- A numbered callout on a picture has the same number as its table row.

## Page patterns

A page starts with its page information, an HTML comment that GitHub does not show:

```
<!--
title: Walking
description: "How to make the robot walk -- the walking topic, its message, measured step length."
part: api
status: draft
order: 3
group: Use the robot
-->
# Walking
```

- `description`: a short clause of at most 80 characters, then ` -- ` and what the clause does
  not say yet. The indexes in the README and AGENTS.md print the clause, the others all of it.
- `part` is the folder; `status` is defined in [conventions](overview/conventions.md#status-of-a-page).
- `order` (optional) is the place within the part; pages without it follow by title. `group`
  (optional) is a subheading in the indexes; groups stand in the order of their lowest `order`. The README's contents should read
  like a book, so give a page the place at which a reader needs it.

The indexes are generated from this, so a new page needs no other entry anywhere. That holds for the six
folders overview, hardware, api, software, rebuild and teardown; a page in another folder is linked from that
folder's README.md. After the page information comes the title: `# ` and the same words as `title`.

The last two sections of every page are the same:

```
## Open questions

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Timing:** measure how long one step takes.

</details>

## References

<!-- BEGIN GENERATED references -->
_Nothing cited yet._

Unofficial reference, not affiliated with Hiwonder; see the [notice](NOTICE.md).
<!-- END GENERATED -->
```

Every `TODO(<how to find out>):` line of the page stands in that one list, begun with the name of the
section it belongs to; the check refuses one anywhere else. A generated `unknowns` block may
stand above the list.

### Who reads, and in which voice

Three readers use a page: a new owner who knows some Python and Linux but not ROS, an engineer who wants to change or rebuild a
part, and somebody (often an AI agent) who looks up one exact name. The first two read from the top; the third searches.
So a page has two halves: **the upper half explains and is read, the lower half, under `## Reference`, lists and is searched.** Readers
arrive from a search, not from page one.

- "The robot" is the ROSpider; "the examined robot" only for what was read on that one unit; "the maker" is Hiwonder; "the computer" is the
  Jetson Nano; "the container", "the control board"; "you" is the reader.
- The three programs that every motion passes are called the walking program (`/controller`), the servo program
  (`/controller_manager`) and the board driver (`/ros_robot_controller`), with the node name in brackets at first use on a page.
- A sentence has an actor and a verb and at most about 25 words. A paragraph has one idea and three to six sentences. Connect facts
  with because, so, but and then; do not use a bullet list where the items depend on each other, and no bold label in place of a heading.
- Explain at first use, in half a clause, every word that a Linux user may not know: node, topic, gait, rail, count, a joint name.

### The order of every page

Leave out a step that has no content, and never print an empty heading.

1. **Title and opening,** 60 to 120 words: what the thing is and does for the robot, what depends on it, where it sits among its
   neighbors, and the one consequence to remember. Its first sentence is about the thing, never about the page. No file name,
   address, date or mark of evidence.
2. **What the page rests on,** one or two sentences: where its facts come from and what was not tried. Then "Read first: ...", if the page depends on
   another.
3. **Hazards for the whole page,** at most three short lines (a `hazards` block with `form=short`), only those that can happen to a reader who does what the page says. Every other
   hazard stands directly before the command, socket or step it concerns. The full text stands on the page that the hazard's record names.
4. **A drawing,** when the thing has neighbors, an inside, steps in time or states.
5. **A section whose heading begins with "How",** 100 to 300 words: follow one command, reading, current or start from end to end, name every part it
   passes, and close with what follows from it.
6. **Using it or working on it.** For each procedure: when you want it, the state the robot must be in, the command, what you should see, how to stop
   or undo it, and, once above the command, whether it was run on the examined robot.
7. **The parts in detail,** one section per job, in the order in which the signal, current or call passes them.
8. **Limits and known problems:** one sentence that names the worst, then the generated block.
9. **`## Reference`:** every complete look-up table, the most used one open, second views of the same records folded in `<details>` with a
   summary that names content and size. Things the robot does not use come last, under a heading that says so.
10. **Next:** one line that names one or two pages and why to go there.
11. **Open questions,** one or two sentences on what the gaps mean for the reader and then the folded lists; then **References.**

Some kinds of page fill this order in their own way:

- **List page** (topics, services, parameters, packages): the opening says what the list is for, how to print it on a robot, and which few entries most
  programs need. "How" explains the groups; then one table per group.
- **Protocol page:** "How" tells one real exchange with its bytes before any layout.
- **Board or device page:** "How" follows the power and one signal through it. The identity table comes after it.
- **Procedure page:** the opening says what you will have at the end and what you need; then "Before you begin"; then numbered steps, each with one action, what
  you should see, and what to do if you do not.
- **Folder README:** the chapter told as a whole in two paragraphs, its one drawing, three to five lines "to do X, read Y", then the generated index. Its first
  sentence is printed beside the chapter's name in the README's contents, so it must stand on its own.
- **Rebuild page:** what is made and what it must work with; how far the description goes; a drawing; "How it works"; what you need, with exact versions; the
  specification, interfaces first, then behavior as numbered steps, then mathematics and constants; "Check your copy"; what a rebuild should not copy and what it
  must; then steps 10 and 11. Tables typed by hand are allowed here for constants, steps and layouts that belong to one program.

### Rules for every section

1. **Explain before you list.** At least one sentence stands between a heading and a table or block: the question it answers and how to pick a row. The
   build prints a note where it is missing. After a main table, say what follows from it for someone who wires, programs or rebuilds.
2. **Pattern first, then the exceptions.** When rows are alike, say the pattern in prose, name the rows that differ, and fold the full table.
3. **Do not print emptiness.** Leave out of an open table a column in which most cells are unknown or do not apply, or all say the same; say it once in the sentence
   above and keep the full columns in a folded table. An open table has at most five columns where the data allows, and never more than seven. A
   cell holds a few words (the step tables of the teardown plan are the exception).
4. **Statement first, proof last.** A section that states facts outside a table ends with one line that begins "How this is known:" and holds the mark, its exceptions,
   and the files, sheets and dates. Two marks stay in the text: "(not tried on the robot)" beside a command or behavior nobody ran, and "(inferred)" beside a
   value somebody could wire, set or buy by.
5. **Fact, cause, consequence.** Give a surprising fact with its cause and what to do about it, but a cause only if a record or source states it. Nothing is invented to frame
   a fact. Give the reason with every order: "Do X, because Y."
6. **One story, one place.** Tell a thing in full once; elsewhere give the result in one clause and a link.
7. **Every section hands over.** The first sentences of all sections, read in order, summarize the page.
8. **Read the notes under a generated table.** A note may speak only of columns that the table shows. Otherwise change the columns, set `notes=no`, or reword the record.
9. **Names stay findable.** An exact name or number that was on a page is still on it after a rewrite, at least in a folded table. When you reword a heading, search
   the repository for links to it.

Leave these out: a hand-typed list of contents, notes to authors, a drawing that is not made yet, and a heading that only says what is still to be written.
A section that readers will look for but that has no content yet holds one line, `_Not entered yet._`.
Warnings start with the word `HAZARD:` on the line.

## Drawings

- Flows, stacks, sequences, states and timelines are Mermaid blocks in the page, of at most about fifteen boxes, with labels on the arrows. A thick border
  marks the maker's own design, a thick arrow a supply and a thin arrow data.
- Geometry and placement (numbered servos from above, a leg with its lengths, the face of a connector, a packet as a row of bytes) are SVG files of your own under
  `images/<page-name>/<what-it-shows>.svg`: plain ASCII, a `viewBox`, a white background rectangle, dark lines and text, the font `sans-serif`, text of at least 12 px at a
  width of 900 px, a `<title>` and a `<desc>`; no scripts, no outside files, no embedded bitmaps.
- One sentence before a drawing says what to see in it. Its facts also stand in text or a table.
- Draw only what the data holds. What is not known is left out, or drawn dashed and labeled "not known".
- Never copy or trace a figure from the maker or a data sheet.
- Look at every drawing before you hand it in, on a light and on a dark page.

Photographs have [rules of their own](#photographs).

## Filling in the teardown record

- After each step, before starting the next, add its records to `data/hardware/fasteners.yaml`: one record per
  group of identical fasteners. A step that only unplugs cables gets one record with `n/a` for the fastener.
- After each layer, add one record per published photograph to `data/hardware/photographs.yaml`.
- Write meter, caliper and scale readings in a note file as [writing down measurements](teardown/teardown-photographs-and-measurements.md#writing-down-measurements) describes,
  then enter them in the data file of the page they belong to.
- Keep the servo positions of the reference pose in your private notes. The record says only whether they agreed.
- Remove a TODO line when its answer has been entered.

## What is in this repository

The pages are for reading, and everything they state comes from the folders below them in this table.

| Folder or file | What it holds |
|---|---|
| [overview/](overview/README.md), [hardware/](hardware/README.md), [api/](api/README.md), [software/](software/README.md), [rebuild/](rebuild/README.md), [teardown/](teardown/README.md) | The pages. Every page is listed in the [README](README.md#contents). |
| `data/` | The facts, as YAML records with origin, basis and evidence. The tables on the pages are made from them. |
| [evidence/](evidence/README.md) | Cleaned captures from the examined robot that facts point at. |
| [images/](images/README.md) | Photographs and drawings, one folder for each page. |
| [upstream/](upstream/README.md) | Unchanged copies of the maker's openly licensed message and service definitions, one folder for each package. |
| [examples/](examples/README.md) | Programs that were run on the examined robot. |
| `tools/` | `tools/build.py` fills and checks the pages (after a change to it, run it with `--self-test`); `tools/read-robot/` holds the scripts that read a robot and clean the output. |
| `tests/` | `tests/agent-questions.yaml`: questions that an AI agent should be able to answer from the spec. |
| [AGENTS.md](AGENTS.md), `CLAUDE.md`, [llms.txt](llms.txt) | Where AI agents start; `llms.txt` is generated and lists every page and data file. |
| [NOTICE](NOTICE.md), [SECURITY](SECURITY.md), [LICENSE](LICENSE.md) | Material that belongs to others; how to report a weakness or private data; terms of use. |

## If your robot differs

Open an issue or a pull request that names your kit, computer, board revision text and
software version, says how you found the difference, and attaches the output or
photograph. Do not send anything from someone else's robot.
