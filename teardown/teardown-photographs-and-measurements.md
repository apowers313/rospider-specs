<!--
title: Teardown photographs and measurements
description: "How to photograph, measure and publish what a teardown shows -- light and views for a board, how to write down lengths, plugs, markings and continuity, and how to clean pictures of private data before publishing."
part: teardown
status: draft
order: 2
-->
# Teardown photographs and measurements

Photographs and meter readings carry what a teardown finds into this documentation. The [teardown plan](teardown-plan.md) says which part to look at and when;
this page says how to take the picture or the reading so that others can use it. The pages on [hardware](../hardware/README.md) and the plans for a rebuild
depend on both, because the robot is closed again when somebody has a question. Check two things for every picture. While the part still lies in front of you,
can its text be read? And before the picture goes into the repository, where it can never be fully taken back, is everything private covered?

The methods here are general practice and this repository's own rules. They have not been used on the robot yet, because the examined robot has not been opened.

Read first: [layer 2 of the plan](teardown-plan.md#layer-2-the-battery-and-power-gate). Except where an item of the plan asks for the robot switched on, everything here is done with the battery out and no voltage left.

## How a marking becomes a fact

Follow one marking, the last letter on the motion sensor chip `U3` of the control board, the maker's own board. (`U3` is its name in the maker's drawing.) The letter decides which data sheet holds for the chip.

You lay the bare board on the grounded mat and take two pictures of the chip: one in diffused light, and one with a low lamp from the side, which brings out
laser-marked text. On your own computer beside the bench you check that the letter can be read. Only then does the board go into its bag. In the note file you copy the marking as it is
printed, and you write separately which part you believe it is.

Later, at the desk, you work on a copy of the picture. You cover what is private and leave the marking readable. Then you make the published size and remove what the camera stored in the file.
The picture goes into `images/`, and a record in `data/hardware/photographs.yaml` says what it shows. The marking itself goes into the data file of the part, and
the tables on the pages change with it.

The drawing shows the same way. Look at the two checks: the first can send you back to the camera, the second back to the covering.

```mermaid
flowchart TB
  part["Part on the mat"] -->|two kinds of light| original["Original picture"]
  original --> sharp{"Can the text be read<br/>at full size?"}
  sharp -- no --> part
  sharp -- yes --> bag["Part into its bag"]
  sharp -- yes --> cover["Copy, private things covered"]
  cover -->|smaller, camera data removed| check{"Anything private left?"}
  check -- yes --> cover
  check -- no --> published["images/ and its record"]
  part -->|marking or reading| notes["Note file of the day"]
  notes --> data["Data file of the part"]
```

This has two consequences. The first check belongs at the bench, because a picture that is missing later means opening the robot again. And the originals stay outside the
repository folder at all times, so that none is published by mistake.

How this is known: the way is this repository's own rule ([CONTRIBUTING](../CONTRIBUTING.md#photographs)); that the letter decides is on [IMU](../hardware/imu.md).

## How to take a board photograph

The pictures of the boards answer the most questions, so they get the most care. You want this procedure whenever a board lies bare on the bench. Lamps, mats, rulers
and the camera's settings are in the plan under [What to prepare](teardown-plan.md#what-to-prepare).

1. Wear the strap. Lay the board on the grounded photograph mat with its printed text upright, with no paper or cloth under it. Keep the same edge at the top for every picture of that side.
2. Lay rulers along two edges, level with the board's surface. Point the camera straight down so that the board fills the frame.
3. **General view:** diffused light from both sides. Take one picture of the whole side, then four overlapping quarters.
4. **Chips:** one chip fills at least a third of the frame, and its text is at least 20 pixels high in the published file. Take two pictures of each: one in diffused light, one with only the low side lamp, which brings out laser-marked text. Put `side-light` in the second file's name.
5. **Connectors:** from above, into the opening, and from the latch side, with the pin 1 mark in view and a millimeter ruler beside the pins. Say in the photograph's record from which side it is seen.
6. Turn the board over about its left or right edge, always the same way, and write in the photograph's record how it was turned. Repeat for the second side.
7. Leave heatsinks, shields and stickers in place, unless one hides the only name of a part and comes off without force.
8. Name the files as [CONTRIBUTING](../CONTRIBUTING.md#photographs) says. As soon as the pictures are checked, put the board in its own antistatic bag and label the bag.

A numbered or annotated copy is made later, at the desk, from a copy, and the clean picture is kept. At most twelve numbers go on one
picture. Each is the number of a row in the table beside it. Numbers start at the upper left and run clockwise.

## Writing down measurements

What a picture cannot show, such as a length, a weight or which pin joins which, goes into a note file. Keep one plain text file for each day of measuring.
It becomes `evidence/<date>-teardown/measurements.txt`. Its first lines name the instruments, the date and the state of the robot (battery out, parts removed).
Then comes one line per reading: the item number from the plan, what was measured between which two points, the value with its unit, and anything odd.

Each kind of reading has a rule that guards against its usual mistake:

- **Lengths:** take each three times and write all three. For the distance between two round holes or axes of the same size, measure outer edge to outer edge and inner edge to inner edge; the distance between centers is half the sum.
- **Plugs and sockets:** for each kind, note the number of pins, the pitch (first pin to last, divided by the number of pins minus one), the latch and the shape of the housing. Name a connector series only when all of these agree with it; otherwise write "series not established".
- **Markings:** copy them line by line exactly as printed, with `?` for a character that cannot be read. Write what part you believe it is separately.
- **Continuity and resistance:** only on a cable or board that lies alone, with nothing plugged in and power proven gone. The meter sends a small current into what it touches, so never put a probe on the computer module or its carrier board, the lidar, the depth camera or a USB socket of a device. Write "joined" or "not joined" for each pair, never "probably".

Leave serial numbers, network names and network addresses out of the note file, because it is published too.

Sizes, weights, mounting holes and the place of each board are then entered in `data/hardware/part-dimensions.yaml`, which is shown on [mechanical](../hardware/mechanical.md#size-and-mounting-of-boards-and-parts).

## Preparing photographs for publishing

The pictures need one more pass than the notes, because they show things that nobody meant to take. A file that was once committed stays in the
history even after it is deleted, so clean every picture before it enters the repository folder.

1. Copy the originals to a folder outside the repository and never change them. Work on a second copy in a folder named `covered`, with the files already named as they will be published.
2. Look at each picture at full size and cover with solid boxes, drawn into the picture itself: serial numbers, QR and bar codes, network and Bluetooth addresses, network names, passwords, names and addresses of people, faces, and reflections. Crop off or cover any part of the room behind the robot. Use no blur, and no box that can be moved off again.
3. **Displays:** cover the upper two lines of the robot's own display in every picture and film, also where it is small, in the background or mirrored. A display that is dark needs no box.
4. Leave readable: part numbers, chip markings, date and lot codes, board names and revisions, and approval marks. They are why the picture was taken.
5. Make the published size with the pixels upright, remove everything the camera stored except color information, and list what is left (in new versions of ImageMagick write `magick` instead of `convert`):

   ```sh
   mkdir -p published
   for f in covered/*.jpg; do
     convert "$f" -auto-orient -resize '2000x2000>' -quality 90 "published/$(basename "$f")"
   done
   exiftool -overwrite_original -ext jpg -all= --icc_profile:all -tagsfromfile @ -colorspacetags published/
   exiftool -a -G1 -s published/
   ```

6. Read the whole output of the last command: no place, time, camera or owner may be left.
7. If text that was readable in the original is lost at the published size, publish a closer crop as a file of its own.
8. Look at every published file once more for the things named in step 2. Then move the files to `images/`, add their records to `data/hardware/photographs.yaml`, and run the build script as [CONTRIBUTING](../CONTRIBUTING.md) says.

**Next:** the [teardown record](teardown-record.md), where the pictures are listed and every step is written down. With both read, start at [layer 1 of the plan](teardown-plan.md#layer-1-switched-on-before-anything-is-opened).

## Open questions

Nothing is known to be missing on this page. What still has to be photographed and measured is on [open questions for the teardown](../overview/open-questions-teardown.md).

## References

<!-- BEGIN GENERATED references -->
_Nothing cited yet._

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
