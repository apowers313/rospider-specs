<!--
title: "Lidar driver: packets, turns and scans"
description: "How to write the lidar's driver again -- from bytes to packets, from packets to a turn, the cleaning, the scan message with every rounding, what happens on errors, and tests with expected results that need no lidar."
part: rebuild
status: draft
order: 15
group: Hardware
-->
# Lidar driver: packets, turns and scans

The lidar driver turns the bytes that the [lidar](../hardware/lidar.md) sends into scans: one message for each turn of the lidar's head, with a distance for every direction.
The range filter reads these scans, and through it mapping, navigation and the lidar modes do too. The driver comes ready-made and free to use from the lidar's manufacturer, LDROBOT,
so **take it as it is and you do not need this page.** Read on if you write another driver, for another computer or language, or want to know why a reading is missing.
Remember one thing: a rewrite must give the same number of readings, in the same order, with the same gaps.

This page rests on the manufacturer's source, which is the robot's, and on that source compiled and fed with made-up packets on another computer. One packet of the examined
lidar [is published](../api/lidar-serial-protocol.md#one-captured-packet), but the compiled original was not fed with its real bytes. Read first: [lidar serial protocol](../api/lidar-serial-protocol.md#packet-layout), for the layout and the checksum of a packet.

The drawing shows the driver's two loops. The first one collects points until a turn is complete, and the second one fetches the newest turn and publishes it.

```mermaid
flowchart TB
  lidar["Lidar"]
  pack["Reading loop:<br/>check each packet"]
  list["Reading loop:<br/>add its points to a list"]
  clean["Reading loop:<br/>set weak near points to 0"]
  build["Publishing loop:<br/>blank the rear,<br/>reverse the order,<br/>write the time"]
  filter["Range filter"]
  lidar -->|"bytes on /dev/lidar"| pack
  pack -->|"12 points each"| list
  list -->|"one turn, when the angle passes the front"| clean
  clean -->|"newest turn"| build
  build -->|"scan on /scan_raw"| filter
```

## How a turn becomes a scan

Follow one point: the last one of a packet, measured 6.92 degrees to the right of the front, 1110 mm away. The reading loop takes its packet from the serial port and tests
the checksum. Only the first and the last angle of a packet are sent, so the loop works out the angles between them. Then it puts the 12 points at the end of a list.

The list grows until the angle jumps from just before the front to just behind it. That completes a turn, and the loop cuts the turn off the list. Next it cleans the turn: it gathers near points
into groups and sets groups that returned too little light to 0. Our point stays if its group is bright or large enough. The loop then lays the turn ready.

The publishing loop looks ten times a second whether a new turn lies there. It turns millimeters into meters, so the point becomes 1.11 m. The lidar counts its angles clockwise but a scan
counts them to the left, so the loop also reverses the order, and our point lands near the end of the list. Finally it writes the time and publishes the scan.

This has three consequences:

- **The number of readings changes from turn to turn,** because the list is cut where the lidar's own angle passes 0.
- **The time in the message is late.** It is the time of the publishing loop, up to 0.1 s after the turn was complete.
- **A missing reading can have been measured.** Three rules take readings away: a check of each packet, the cleaning, and the blind sector behind the robot.

## What goes in and what comes out

To the rest of the robot the driver is one serial port on one side and one topic (a named channel for messages) on the other. A copy has to keep these names and types, because the programs around it look for them.

| Interface | Value |
|---|---|
| Input | `/dev/lidar`, 230400 bit/s; the driver only reads |
| Output | topic `/scan_raw`, type `sensor_msgs/msg/LaserScan` |
| Delivery | reliable, not kept for late listeners, a queue of 10 messages |
| Node (running program) | `/LD19` |
| Frame in every message | `lidar_frame` |
| On a fault at the start | ends with exit code 1 |

The driver's own code publishes on `scan`, and the launch file (which starts it) renames that to `/scan_raw`. A driver of yours that is started by the same launch file has to take the same settings; all of them are on
[lidar and depth camera integration](lidar-and-camera-integration.md#start-the-lidar). The range filter publishes `/scan` with the same delivery. What reliable means is on
[ROS 2 basics](../api/ros2-basics.md#delivery-settings).

The driver answers no question about its parameters: `ros2 param dump /LD19` stays empty, because the program never lets ROS 2 handle such requests. Its node calls itself `ldlidar_published` unless the launch file gives it a name, as the maker's does.

You need no lidar to write and test a driver, because the [tests](#check-your-copy) bring their own packets. The original to compare with is the package `ldlidar_stl_ros2`, commit bf668a8, under the MIT license.

How this is known: names, type, delivery and the empty answer about parameters were measured on the examined robot; speed and settings are the maker's code; the queue, the exit code, the inner name of the node and the license are from the
[LDROBOT lidar driver](../overview/references.md#ldrobot-ldlidar-ros2-source).

## From packets to a turn

Inside, the reading loop comes first. It does its work in four stages: open the port, make points out of bytes, cut off a turn, and clean it.

### Open the port

The driver sets the port to 8 data bits, no parity, 1 stop bit and raw input, without XON/XOFF. It ignores the modem lines (`CLOCAL` set), and its reads return at once with what is there (`VMIN` and `VTIME` 0).
It opens the port for reading and writing, but it never writes. Then it throws away the bytes that are already waiting.

The switch for hardware flow control stays as the driver finds it, and in which state that is on the robot was not read. It does not matter for a copy: switch it off, because the lidar only sends and has no line for it.

It does not lock the port against other programs, and two programs that read one port take bytes from each other. So the original must not run beside a driver of your own on the robot. Before you end it, read the
[warning about opening the port](../api/lidar-serial-protocol.md#link-settings): the robot has to be supported, because the legs and the arm move when its programs start again.

A thread of its own then waits up to 0.1 s for bytes and reads whatever has come, up to 4096 bytes at a time. After each read that brought at least one byte it runs the steps of the next sections, also when no packet became complete. So a second end that is already in the list is found at the next read.

### From bytes to points

These steps run for every byte of the read and turn each good packet into 12 points. The drawing shows a made-up test packet, the first one under [Check your copy](#check-your-copy), not one captured from the robot:
only the first and the last angle are sent, each of the 12 points takes three bytes, and the checksum covers all 46 bytes before it, the header included.

![One lidar packet of 47 bytes: header, ver_len, speed, start angle, twelve points, end angle, time and checksum, with a bracket over the bytes that the checksum covers](../images/lidar-serial-protocol/packet-bytes.svg)

In the formulas, `//` divides without remainder.

1. Look for byte 0x54, then 0x2C. If another byte follows 0x54, throw both away and begin again.
2. Collect 47 bytes and test the checksum. On a mismatch throw away all 47 without a message.
3. Let `v` be the speed field in degrees a second and `s`, `e` the start and end angle in hundredths of a degree. Drop the packet if `(e // 100 - s // 100) mod 360 > v x 12 / 4500 x 1.5`.
   Its two angles then lie too far apart for the speed of the head.
4. Use the first packet that gets this far only to set the clock. Its points are lost.
5. Work out the step between two points, `step = (((e - s) mod 36000) // 11) / 100` degrees.
6. Give point i, from 0 to 11, the angle `s / 100 + i x step`, less 360 if that is 360 or more. Append its angle, distance and intensity (the strength of the returned light) to the list. The angles run clockwise.

**Work out the angles in 32-bit floating point.** Round `step`, `s / 100`, the angle and the difference each to 32 bit. This is not a detail of the last digit: at ten turns a second an LD19 measures every 0.8 degrees, and two such steps
are exactly the 1.6 degrees by which the [cleaning](#clean-the-turn) tells neighbors. With 64-bit angles other groups come out, and other readings vanish.

**Do not round the product `i x step` by itself.** The computer of the robot has a 64-bit ARM processor, and its compiler joins product and sum into one step that rounds only the sum (inferred). In a language without that step, work out `s / 100 + i x step` in 64 bit from the two rounded
numbers and round the result once. A build for an ordinary PC rounds twice. In 65 random turns of an LD19 that changed 4 of 29250 readings, and in turns of about 500 points none. [Test 5](#test-5-one-rounding-or-two) tells the two apart.

The 4500 in step 3 is the number of points that an LD19 measures in a second. A driver that is set to `LD19` always counts with it, also when the lidar really gives 5000. The examined one gives [about 5000](../api/lidar-serial-protocol.md#timing).
At `v` = 0 step 3 lets a packet pass only if its two angles have the same whole degrees. Step 5 drops a remainder, so the last point can lie up to 0.1 degrees before the end angle of the packet.

### From points to one turn

When all packets of the read are in the list, the loop looks for the end of a turn. From here on, `v` is the speed of the newest packet whose points went into the list, not a speed of the turn's own.

1. Go through the list **once** from its beginning. The turn ends before the first point with an angle below 20 whose predecessor was above 340.
2. Take out the points before that end and keep the rest. One read ends at most one turn; a second end in the list waits for the next read.
3. If the turn has more than `4500 x 1.4 / (v / 360)` points, throw it away. At ten turns a second that is 630 points.
4. If more than `4500 x 2 / (v / 360)` points come before an end, throw away that many and one, keep the rest, and wait for the next read. At ten turns a second the limit is 900, so 901 points go.
5. Clean the turn as the next section tells, and lay it ready for the publishing loop.
6. Never hand on the first turn that gets as far as step 5, because it began in the middle. A turn thrown away in step 3 does not count as the first.
7. In the original the cleaning can leave no point at all ([the lost ring](#the-lost-ring)). Then nothing is handed on or cut off, and the same pass goes on behind that end, up to the next end or the limit of step 4. In a copy without that fault this does not happen.

Do not divide by the speed, because it can be 0. The original multiplies: it compares the number of points times `v / 360` with 4500 x 1.4 and 4500 x 2. So at speed 0 neither limit exists.

The driver writes the time of receipt to each point and sorts the finished turn by it. That gives back the order in which the points came, which the cleaning has disturbed. If your cleaning keeps the order, leave the sorting out. The last point of a packet and the first of the next get the same time, so in the original these two sometimes change places. That moves no reading, because their angles decide where they go.

### Clean the turn

The cleaning removes small groups of near points that returned little light. This is why a thin or dark object, such as a chair leg, [can be missing from the scan](../hardware/lidar.md#the-lidar-driver-can-drop-thin-or-dark-objects-nearer-than-5-m).
It looks only at points nearer than 5000 mm, and points without a distance are among them.

1. Sort these points by angle.
2. Put two neighbors into one group if their angles differ by no more than `v / 4500 x 2` degrees (1.6 at 3600) **and** their distances by no more than 3 percent of the distance of the one before.
   Take the difference of the two 32-bit angles in 32 bit, but both limits in 64 bit.
3. If there are at least two groups, let the last and the first join across the front by the same two limits. Here the differences must be less than the limits, and the 3 percent are of the distance of the last point.
   The difference of the angles is (first + 360) - last; round it to 32 bit after the sum and again after the difference.
   With a single group the original goes wrong, see [below](#what-a-rebuild-should-not-copy).
4. Leave a group of more than 15 points as it is.
5. In a group of one or two points, set all to distance 0 and intensity 0 if the mean intensity, rounded down, is below 220.
6. In every other group do the same if the mean intensity, **not** rounded, is 15 or less. A mean of 15.3 keeps the group.

How this is known: read in the [manufacturer's driver](../overview/references.md#ldrobot-ldlidar-ros2-source), files `lipkg.cpp`, `tofbf.cpp` and `serial_interface_linux.cpp`, which are the robot's. A program that follows these steps agrees with
the driver's own code in every range and intensity of 239 random turns, and in the turns of the tests below. For this the code was built twice, once with two roundings and once with one. That the robot's build rounds once is inferred
from its processor and compiler. That a real object vanishes was not seen (inferred).

## From a turn to a scan message

The cleaned turn now waits for the publishing loop. This loop runs ten times a second and takes the newest turn, if there is one; an older one that was not fetched is lost.

**Let the loop keep a schedule.** Its passes begin 0.1 s after one another, whatever the work in between takes, so do not simply sleep 0.1 s after the work. After a late pass the next one comes at its planned time. In the recordings the times of the scans
stay on one grid of 0.1 s for 150 s. The examined lidar turns a little slower than the loop, about 9.9 times a second. So hardly any turn is overwritten (inferred), but about one pass in 70 finds nothing new, and the next scan then comes 0.2 s after the last.

Two cases give no message:

- The first turn that the loop gets, because the loop has no earlier time to count from.
- Any turn while the speed of the newest packet is 0. Such a turn leaves the time for `scan_time` as it was.

### The fields

Every other turn fills one message as follows. Here n is the number of points in the turn, and NaN ("not a number") stands for "no reading".

| Field | Value |
|---|---|
| `header.stamp` | the time now, when the turn is published |
| `header.frame_id` | `lidar_frame` |
| `angle_min`, `angle_max` | 0 and 2 pi |
| `angle_increment` | 2 pi / (n - 1) |
| `scan_time` | time since the last published scan, in seconds |
| `time_increment` | `scan_time` / (n - 1) |
| `range_min`, `range_max` | 0.02 and 25.0, fixed |
| `ranges`, `intensities` | n values each, all NaN at first, then filled by the steps below |

So `angle_increment` changes with n. A scan holds 501 to 506 readings on the examined robot, and never the same number for long.

A turn of a single point needs care, because n - 1 is then 0. The original writes infinity as `angle_increment` and 0 as `time_increment`, and the one reading stands at place 0. Such a turn comes only from [the lost ring](#the-lost-ring), so a good copy hardly meets it.

### The two lists

The lists `ranges` and `intensities` are filled point by point, in the order of measuring:

1. The range is distance / 1000 in meters, and the strength is the intensity as it is.
2. If distance **and** intensity are 0, both become NaN. This is how the lidar itself [marks a missing reading](../api/lidar-serial-protocol.md#packet-layout). A point with distance 0 and some intensity stays 0.0; this gave the three 0.0 readings in 4443 recorded scans.
3. If the point's angle, clockwise, lies from 120.0 to 240.0 degrees, both ends included, both become NaN. This is the blind sector behind the robot.
4. The place counted clockwise is `k = ceil(angle in radians / angle_increment)`, where `ceil` rounds up. Skip the point if k is n or more. Its place in the list is `n - 1 - k`.
5. If that place holds NaN, write the range; otherwise write it only if it is smaller. Write the intensity in every case.

Work in 32-bit floating point. Round 2 pi to 32 bit first and then its quotient with n - 1; only so `angle_increment` comes out bit for bit. Round the angle in radians and its quotient with `angle_increment` too, before `ceil`. The two angles of the blind sector are 64-bit numbers.

Turn degrees into radians with `angle x 3141.59 / 180000`, not with the full value of pi. The slightly short factor keeps an angle that falls exactly on a step from being rounded up
to the next one. With the full value, one to thirty readings in ten thousand land one place off.

Rounding up and reversing also shift the picture a little. On the left side a reading stands up to one step, 0.7 degrees, nearer to the front than it was measured.

How this is known: read in the same driver, file `demo.cpp`; the numbers of readings, the formulas, the zeros and the times of the scans were checked in the recordings of 2026-12-28.

## When something fails

Both loops assume that bytes keep coming. What the driver does when they do not depends on whether it is still starting.

**At the start it ends** with an error (exit code 1) in three cases: the product name in its settings is not one of [the three it knows](lidar-and-camera-integration.md#settings-of-the-lidars-driver), the port does not open (or its name is empty, or its speed 0), or no packet with a right checksum comes within 3 seconds.
It looks for that packet once a millisecond and creates its topic only after it, so without a lidar `/scan_raw` has no publisher.

**Later it goes on.** The publishing loop looks how long ago it last fetched a turn, or, before the first turn, how long ago the first good packet came. While that is more than 1.5 seconds, each pass of the loop prints an error.
The driver does not open the port again, so a port that was lost stays lost until you start the driver again.

How this is known: read in the driver, file `demo.cpp`; none of it was provoked on the robot.

## All constants in one place

The steps above use these numbers where they apply; this table gathers them so that you can compare your copy with one look. Only the blind sector is a setting of the driver; the others are fixed in its code.

| Constant | Value | Unit | What it does |
|---|---|---|---|
| Longest wait for bytes | 0.1 | s | ends one wait of the reading thread |
| Largest read | 4096 | bytes | limits how much is taken from the port at a time |
| Points in a second, for an LD19 | 4500 | 1/s | enters the check of a packet, the two limits of a turn and the grouping |
| Slack for the span of a packet | 1.5 | none | times the angle that the head turns in 12 points; a packet with more is dropped |
| Window at the front | 340 and 20 | degrees | a point below 20 after one above 340 begins a new turn |
| Longest turn that is kept | 1.4 | none | times the points of a turn at 4500 a second; 630 points at ten turns a second |
| Longest list without an end | 2 | none | times the same number; 900 points at ten turns a second |
| Near limit | 5000 | mm | only nearer points are cleaned |
| Neighbors by angle | 2 | none | times the step between two points, `v` / 4500 |
| Neighbors by distance | 3 | percent | largest difference within a group |
| Large group | more than 15 | points | is kept whatever its intensity |
| Light of one or two points | 220 | none | a lower mean, rounded down, removes them |
| Light of 3 to 15 points | 15 | none | a mean of 15 or less removes them |
| Publishing loop | 10 | 1/s | how often a new turn is looked for, on a fixed schedule |
| Blind sector | 120.0 to 240.0 | degrees | becomes NaN |
| Degrees to radians | 3141.59 / 180000 | none | the short factor for the place in the list |
| `range_min`, `range_max` | 0.02, 25.0 | m | are written into every message; they limit nothing in the driver |
| Wait for the first good packet | 3 | s | after that the driver ends |
| Silence before an error | 1.5 | s | after that each pass prints an error |
| Queue | 10 | messages | is set on the publisher of `/scan_raw` |

How this is known: the same source files as in the sections above; the blind sector is set in the maker's launch file.

## Check your copy

With the steps written, five tests show whether your driver gives what the original gives. They need no lidar. Feed your decoder packet by packet, 47 bytes at a time, because one read ends at most one turn.

### Test 1: single packets

This test tries the decoder alone. Feed each packet **twice**, because the first one only sets the clock. All checksums are right, so a packet that is dropped is dropped for its angles.
Read the 12 points from the list before the search for the end of a turn runs. After it the two points of packet A before the front are gone, because they were cut off as the first turn.

Packet A crosses the front; it is the one in the [drawing](#from-bytes-to-points):

```text
54 2C 10 0E 3C 8C E8 03 C8 F2 03 C9 FC 03 CA 06 04 CB 10 04 CC 1A 04 CD 24 04 CE 2E 04 CF 38 04 D0 42 04 D1 4C 04 D2 56 04 D3 B4 02 D2 04 EE
```

Packet B has a span that 11 does not divide evenly:

```text
54 2C 10 0E E8 03 E8 03 64 E8 03 64 E8 03 64 E8 03 64 E8 03 64 E8 03 64 E8 03 64 E8 03 64 E8 03 64 E8 03 64 E8 03 64 E8 03 64 08 07 00 00 3B
```

Packet C has angles too far apart for its speed:

```text
54 2C 70 08 00 7D DC 05 C8 E6 05 C8 F0 05 C8 FA 05 C8 04 06 C8 0E 06 C8 18 06 C8 22 06 C8 2C 06 C8 36 06 C8 40 06 C8 4A 06 C8 1A 81 00 00 03
```

| Packet | Expected |
|---|---|
| The [captured packet](../api/lidar-serial-protocol.md#one-captured-packet) | taken: 12 points from 127.42 to 135.23 degrees, not to the 135.28 of the packet; distances 33 to 45 mm; intensities 125 to 67 (inferred) |
| A | angles 359.00, 359.72, 0.44, 1.16 and on by 0.72 to 6.92; distances 1000, 1010 to 1110 mm; intensities 200 to 211. At the second packet the points from 0.44 on open a new turn |
| B | 12 points from 10.00 to 17.92 degrees, not to the 18.00 of the packet |
| B with end angle 24.99 or 25.00 degrees and a new checksum | taken at 24.99, dropped at 25.00 |
| C | dropped: from 320.00 to 330.50 are 10 whole degrees, and at 2160 degrees a second 8.64 are allowed |

Do not test with the example packet of the [LD19 development manual](../overview/references.md#ldrobot-ld19-development-manual) section 3.3. The driver drops it for the same reason as packet C.

### Test 2: a whole turn

This test tries the cleaning and the scan message together. Make 200 packets with speed 3600 and point m of the stream at `0.72 x m` degrees, so 500 points a turn. All points have distance 6000 and intensity 5 except those in the table, which go
by their number within the turn.

The driver must hand over three turns of 500 points. Make the scan of the second one. Its `angle_increment` must be 0.0125916, and 178 of its values must be NaN. Each row of the table tries one rule; the last three try the blind sector.

| Points | Distance, intensity | Place in the list | Expected range |
|---|---|---|---|
| 0, 1, 499 | 3000, 150 | 499, 498, 0 | 3.0: one group of three across the front |
| 20, 21 | 1000, 150 | 479, 478 | NaN: two points below 220 |
| 30, 31 | 1000, 220 | 469, 468 | 1.0 |
| 40 to 42 | 1000, 16 | 459 to 457 | 1.0 |
| 50 to 52 | 1000, 15 | 449 to 447 | NaN |
| 60 | 0, 0 | 439 | NaN |
| 70, 71 | 0, 9 and 0, 230 | 429, 428 | NaN: mean 119 |
| 100, 101 | 1000 and 1031, 150 | 399, 398 | NaN: more than 3 percent apart, so two single points |
| 110, 111 | 1000, 250 and 1030, 190 | 389, 388 | 1.0 and 1.03: one group, mean 220 |
| 400 to 415 | 1000, 3 | 99 to 84 | 1.0: sixteen points |
| 450 | 5000, 1 | 49 | 5.0: not nearer than 5000 mm |
| 455 | 4999, 1 | 44 | NaN |
| 166, 167 | 6000, 5 | 333, 332 | 6.0 at 119.52 degrees, NaN at 120.24 |
| 300 | 1000, 250 | 199 | NaN: blind sector |
| 333, 334 | 6000, 5 | 166, 165 | NaN at 239.76 degrees, 6.0 at 240.48 |

### Test 3: the rules at the edges

This test tries single rules at their limits: the size of a read, the mean of a group, the first turn and the rounding. Start again from the 200 packets with all points at 6000, 5, and change one thing at a time:

| Change | Expected |
|---|---|
| feed them in pieces of 4096 bytes | two turns |
| feed them all at once | no turn |
| points 50 to 52 at 1000 mm with intensities 15, 15, 16 | all three stay 1.0: the mean of 15.33 is not rounded |
| 59 packets before them with 0.51 degrees between the points, from angle 0 on | still three turns of 500. A copy that gives four counts the thrown-away turn of 694 points as the first |
| only the scan step: a turn of 501 points, point m at `0.72 x m` degrees | k = m for every m from 0 to 499. With the full value of pi 32 of them get m + 1 |

### Test 4: the rounding of the angles

This test finds a copy that works out the angles in 64 bit. Make 200 packets with speed 3600 and point m of the stream at `0.8 x m` degrees, so 450 points a turn, as an LD19 gives them. Points whose number within the turn ends in 0, 2 or 4 have
distance 1000 and intensity 150, all others 6000 and 5. The near points stand two steps apart, so on the limit of 1.6 degrees.

The driver must hand over four turns of 450 points. In the scan of the second one 222 values must be NaN, and exactly 18 must be 1.0. The 18 stem from the points 70, 72, 74, 80, 82, 84, 90, 92, 94, 120, 122, 124, 130, 132, 134, 140, 142 and 144;
point m stands at place 449 - m. An exact calculation would keep all near points outside the blind sector, and one in 64 bit keeps another choice.

### Test 5: one rounding or two

Test 4 comes out the same whether the product `i x step` is rounded by itself or not, so a last test is needed for that. Take the packets of test 4, but let only the points 20, 21 and 23 of each turn have distance 1000 and intensity 150, all others 6000 and 5.
Points 21 and 23 are neighbors only if their angles differ by no more than 1.6 degrees, and in the second turn the rounding decides that.

| Your copy | Points 20, 21 and 23 in the second scan, places 429, 428 and 426 | NaN in that scan |
|---|---|---|
| rounds the sum only, as the robot's build does (inferred) | 1.0 | 151 |
| rounds product and sum, as a build for a PC does | NaN | 154 |

In the first and the third scan all three points are NaN either way.

When all five pass, go on with the [tests on the robot](lidar-and-camera-integration.md#check-your-copy).

How this is known: the results were worked out with the manufacturer's own code, on another computer. Only the row of the captured packet in test 1 was worked out from the steps on this page (inferred).

## What a rebuild should not copy

A copy that passes every test above still has three weak points of the original. The first can cost you whole scans, so repair it; the other two concern the times in the message.

- **A smooth wall all round.** If the near points of a turn form one single group that closes across the front, for example in a round pen, the original loses that group. What comes out is told [below](#the-lost-ring). To avoid it, join nothing when there is only one group.
- **`time_increment`.** It is positive although the list runs against the order of measuring. Do not use it to correct for the robot's motion.
- **The time at the end of the turn.** For a robot that moves, the time of the first point would be better. A program that expects the original's time then sees scans about 0.1 to 0.2 s older.

### The lost ring

The first fault needs a few more words, because its result depends on the lidar. The original joins the last group to the first and then deletes the last. When both are the same group, it is gone. Two cases follow:

- **Some points are 5 m away or more.** Only they are left, and the turn is handed over with these alone. A ring with a single far point gives scans with one reading.
- **No point is left.** Then the turn is neither handed over nor cut off the list. Each later read finds the same end and loses the group again, until the list passes the [second limit](#from-points-to-one-turn): 901 points are thrown away. The points
  from there to the next end are a piece of a turn. They do not close across the front, so they are kept and handed over.

At ten turns a second, 500 points a turn give such pieces of 99 points in every other turn, and 504 points give 107. With the 450 points of an LD19 nothing comes out at all, because the second end lies exactly at 900 points and goes by the first limit.

To see it, feed the packets of test 2, but 300 of them and all points at 3000, 200. The original gives three pieces of 99 points, where a good copy gives six turns of 500. On the robot its own parts break the ring, and the fault did not
happen in 4443 recorded scans. It is also listed under the [known problems of the lidar](../hardware/lidar.md#inside-a-smooth-closed-wall-the-lidar-driver-can-lose-whole-scans).

How this is known: the first by running the manufacturer's code, the other two read in it.

## What it must copy to stay compatible

While those faults can go, the programs behind the driver work with what it publishes. So keep these points:

- Angle 0 ahead, counting counterclockwise, NaN in the blind sector, and a full circle in every message. Programs that take slices of the list expect the full circle.
- A number of readings that may change from scan to scan, with a matching `angle_increment`.
- The topic `/scan_raw`, the frame `lidar_frame` and the node name `/LD19`.

**Next:** back to [lidar and depth camera integration](lidar-and-camera-integration.md#check-your-copy), for the tests on the robot, or on to [servo set-up](servo-setup.md), the next parts to prepare.

## Open questions

Real bytes of the examined lidar fit the packets described here. What is missing is a comparison of a copy with the original on the same bytes, which would test the whole page at once.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **From bytes to points:** look in the robot's compiled lidar driver for the instruction `fmadd`, which multiplies and adds with one rounding. It settles which row of test 5 is the robot's, and it moves nothing.
- TODO(robot-on): **Check your copy:** end the lidar's driver, store two seconds of raw bytes from `/dev/lidar` at 230400 bit/s, start the driver again, and run them through the steps above and through the original compiled on another computer. Equal scans from both prove the copy. It moves nothing.

</details>

## References

<!-- BEGIN GENERATED references -->
- [LD19 development manual](https://elecrow.com/download/product/SLD06360F/LD19_Development%20Manual_V2.3.pdf) ([details](../overview/references.md#ldrobot-ld19-development-manual)): section 3.3
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](../overview/references.md#ldrobot-ldlidar-ros2-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
