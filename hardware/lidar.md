<!--
title: Lidar
description: "The scanner that measures distances all around the robot in one plane -- its model, position and scan direction, plug and supply, specified and measured performance, and the filters the robot applies."
part: hardware
status: draft
order: 14
group: Sensors
-->
# Lidar

The lidar measures how far away things are, all around the robot, with a turning head and an invisible laser. It sees one flat, level slice of the
room, low above the floor. Mapping, navigation and the maker's lidar modes all work from its readings. It sits at the front of the
body, under the arm. Its data goes through the expansion board to the computer. There two programs clean each turn and publish it as a scan, one message
that holds all distances of the turn. Remember its blind side: the maker's settings throw away the third of the circle behind the robot, so the lidar cannot
warn you when the robot walks backward.

This page rests on recordings of the examined robot: three walks, a reading at rest, and later readings of the lidar's own bytes by [another system than the maker's](../overview/as-examined.md#readings-under-another-system). The other sources are the data sheets of the two models that the maker names, the source
of both programs and the maker's robot model. On the lidar's label only the maker's name, LDROBOT, could be read in a photograph (2026-12-27, not published yet); the blurred model line looks like `STL-19P` (inferred). Its position and supply have not been measured, and no setting was
changed to try it.

The drawing shows the robot from above: angle 0 points straight ahead, the angle grows to the left, and the gray third behind the robot never holds a
reading; the bars below it compare the distances that the data sheets, the filter and the message give.

![The robot from above with the angles of the lidar, the blanked sector from 120 to 240 degrees behind it, and bars that compare the distance ranges](../images/lidar/lidar-angles-from-above.svg)

## How a turn of the lidar becomes a scan

What reaches your program is no longer what the lidar measured. The next drawing follows the readings of one turn, from the turning head at the top to your program
at the bottom, through the two programs that change them on the way.

```mermaid
flowchart TB
  head["Lidar: head turns 10 times a second"]
  subgraph driver ["Lidar driver, node /LD19"]
    weak["drops small groups of weak readings nearer than 5 m"]
    blank["blanks 120 to 240 degrees"]
    turn["reverses the order, writes the time"]
    weak --> blank --> turn
  end
  filter["Range filter, node /scan_to_scan_filter_chain"]
  own["Your program"]
  maker["Mapping, navigation, lidar modes"]
  head -- "distances, over the serial line /dev/lidar" --> driver
  driver -- "topic /scan_raw" --> filter
  driver -- "topic /scan_raw" --> own
  filter -- "topic /scan" --> maker
  filter -- "topic /scan" --> own
```

Follow one reading. The head sends out infrared light, and a surface returns some of it. The lidar turns that into a distance in whole millimeters and a strength from 0 to 255.
It sends both, without being asked, over one wire through the [expansion board](expansion-board.md) to a serial port of the computer that has the
name `/dev/lidar`.

There the lidar driver, a program of the lidar's manufacturer, collects the readings of a full turn. It runs as the node `/LD19`; a node is a running program of
[ROS 2](../api/ros2-basics.md), the software that joins the robot's programs. The driver drops small groups of weak readings nearer than 5 m, and it blanks the sector from 120 to 240 degrees.
In both cases it writes `NaN` ("not a number") in place of distance and strength. The lidar counts its angles clockwise but a scan counts them to the left, so the driver also reverses the order. Then it
writes the time into the message and publishes the distances in meters on `/scan_raw`, a topic (a named channel for messages).

A second, ready-made program, the range filter (node `/scan_to_scan_filter_chain`), takes that message. It replaces every distance below 0.2 m by minus infinity and every one of 15 m or more by plus
infinity, and publishes the result on `/scan`.

This has three consequences:

- **An empty direction does not mean a free direction.** `NaN` can mean that nothing came back, that the driver dropped a thin or dark object, or that the
  direction is blanked.
- **The time in a scan is that of the end,** not of the first reading. The first reading is [0.1 to 0.2 seconds older](../rebuild/lidar-and-camera-lidar-driver.md#what-a-rebuild-should-not-copy) than the message says, which matters while the robot moves.
- **Do not correct for the robot's own motion with `time_increment`** as it stands. This field of the message gives the time from one reading to the next. It is positive although the list was
  reversed, so it runs against the order in which the readings were taken (inferred).

How this is known: the order of the steps from the source of the [LDROBOT lidar driver](../overview/references.md#ldrobot-ldlidar-ros2-source), whose files are identical on the examined robot, and of the public package
[laser_filters](../overview/references.md#ros-laser-filters-source); the topics, the blank sector and the rate were measured. That the driver drops thin objects was read, not seen. The bytes on the wire are on
[lidar serial protocol](../api/lidar-serial-protocol.md), and every rule of the driver is on [lidar driver](../rebuild/lidar-and-camera-lidar-driver.md).

## Which lidar it is

The path of a reading is the same whichever model is fitted. But you need the model when you order a new lidar or want to know how exact a distance is, and **it is not settled.**
The maker's own sources name two models, both products of LDROBOT. The table sets what speaks for the one beside what speaks for the other.

| | Speaks for the LD19 | Speaks for the STL-19P |
|---|---|---|
| Hiwonder's statements | [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.8.2.4; the product name set for the driver | [product page](../overview/references.md#maker-product-page) |
| The examined lidar | nothing: that the driver for the LD19 reads it proves little, because it works with both | about 5000 readings a second, the fixed figure of its data sheet; the LD19's states 4500 |

So the measurement speaks for the STL-19P, and only the label can settle it. What that means until then depends on what you do:

- **To write a program you need not know the model,** as long as you count the readings of each scan instead of assuming a number.
- **To fit a new lidar, look at the housing first.** With ears for screws, both models have the same outline, the same holes, the same socket and the same height of the laser below the top. But the maker's
  robot model draws a housing without ears, of the shape of a third product, the LD06. It stands on a deck (the plate that carries it) with four holes, which fit only such a housing. So read
  [which lidar to order](../rebuild/lidar-and-camera-integration.md#which-lidar-to-order) before you buy.
- **To judge a distance, take the worse figure of the two models;** they stand [below](#how-far-and-how-exactly-it-measures).

The maker's setting `LIDAR_TYPE` does not tell you the model either: none of the robot's ROS programs reads it ([configuration](../software/configuration.md)).

How this is known: the names are Hiwonder's statements; the number of readings a second was counted in the lidar's own bytes on 2026-12-30 ([counts.csv](../evidence/2026-12-30-lidar-raw-bytes/counts.csv)); the outlines come from the [LD19 data sheet](../overview/references.md#ldrobot-ld19-data-sheet) and the
[STL-19P data sheet](../overview/references.md#ldrobot-stl-19p-data-sheet). The shape without ears was read in the maker's robot model, not seen on the robot.

## What a scan holds

Whichever model it is, a program gets the same kind of message, `sensor_msgs/msg/LaserScan`, about ten times a second. Its list `ranges` holds the distances in meters, and its list `intensities` holds the strength
of the returned light for each of them. The first reading looks straight ahead, and each one after it looks 0.72 degrees farther to the left. A turn has about 504 readings, but the number
changes from turn to turn (501 to 506 were seen in scans, 499 to 510 in a much longer count without the maker's driver).

Not every entry is a distance. This table tells what the others mean, so that your program can sort them out.

| Entry in `ranges` | On which topic | What it means |
|---|---|---|
| `NaN` | both | no reading: a blanked direction, nothing measured, or dropped by the driver |
| `0.0` | `/scan_raw` | not a distance either; only a few were seen |
| minus infinity | `/scan` | 0.2 m or nearer |
| plus infinity | `/scan` | 15 m or farther |

Test every entry with a function such as `isfinite`, and on `/scan_raw` ask for more than 0 as well, because `0.0` passes that test. Expect many gaps. A third of the circle is
always blank, and in the other directions about a quarter of the readings had no distance either. So only about half of a raw scan holds distances. Of all readings
12 to 13 percent lay nearer than 0.2 m, and `/scan` takes those out too. Most of these are [the robot itself](#which-directions-the-robot-hides-from-itself) (inferred).

**Most gaps outside the blank third are probably not the lidar's** (inferred). In its own bytes only 3.7 percent of the readings had no distance, in 10 seconds at rest in one place. So if your program needs the thin or dark things that the driver
[drops](#the-lidar-driver-can-drop-thin-or-dark-objects-nearer-than-5-m), read the [bytes](../api/lidar-serial-protocol.md) instead of the scans.

Do not take the limits from the message. Its fields `range_min` and `range_max` always say 0.02 and 25 m, for every lidar the driver knows. How to read a scan from a program is on
[sensor interfaces](../api/sensor-interfaces.md#lidar).

How this is known: measured, in 4443 scans of 2026-12-28, recorded in a home and mostly while walking; the figure of one half is worked out from them. What each entry means comes from the source of both programs. The 3.7 percent were counted on 2026-12-30
in [counts.csv](../evidence/2026-12-30-lidar-raw-bytes/counts.csv), the 499 to 510 readings in [turns.csv](../evidence/2026-12-31-lidar-turns-and-own-body/turns.csv).

## Mounting and scan direction

To place a distance in the room you need to know where the lidar looks from. Seen from above, 0 degrees is straight ahead of the robot, 90 degrees is left, 180 is behind and 270 is right, on `/scan_raw` and on `/scan`.
An arrow on the lidar's top marks its front. The messages name the frame `lidar_frame` (a frame is a point with three axes from which positions are measured). In the maker's robot model it lies on the robot's center
line, 101.6 mm ahead of and 35.2 mm above `base_link`, the reference point of the body.

**The lidar itself counts the other way, clockwise,** so in its [own bytes](../api/lidar-serial-protocol.md) 90 degrees is right. A program that reads the bytes has to turn the sign round, as the maker's driver does. If it forgets, the picture of the room is mirrored: a turn to the
left looks like one to the right. On the examined robot, turns of the lidar were laid one on another while it walked, with the angles read as clockwise from ahead. A turn to the left then came out as 69.4 degrees to the left, where the motion sensor gave 69.1. Walks ahead, backward, to the left and to the right came
out in the ordered direction, nearly all within 3 degrees. So angle 0 points ahead to within a few degrees. How exactly, only an object at a known angle can tell.

**The lidar sees at a height of about 140 mm above the floor** in the normal stance (inferred). It does not see anything lower or higher than that, so a door sill or a cable on the floor needs the
[depth camera](depth-camera.md). Far from the robot the height is less sure, because both data sheets allow the plane to be tilted by up to 2 degrees. At a distance of 5 m that alone moves it up or down by as much as 17 cm.

**The frame is lower than the scan plane,** because the model puts `lidar_frame` at the underside of the housing. The laser is 7.8 mm below the top. That is 27 mm above the underside of a housing with ears
and about 26 mm without. So the scan plane lies 61 to 62 mm above `base_link` (inferred), and a program that needs the height has to add the 26 or 27 mm to that of the frame.

How this is known: the direction was confirmed in the recordings, where the distance ahead changed as the robot walked forward. The lidar's own counting was read in the driver's source and measured in 16 walks and turns on 2026-12-31, with another system than the maker's on the computer
([walks-by-lidar-and-motion-sensor.csv](../evidence/2026-12-31-lidar-turns-and-own-body/walks-by-lidar-and-motion-sensor.csv)). The arrow and the height of the laser come from the
[LD19 data sheet](../overview/references.md#ldrobot-ld19-data-sheet) page 7, the position from the maker's robot model. The heights and the 17 cm are worked out and were not measured on the robot. Size and mass of the lidar are on
[mechanical](mechanical.md#size-and-mounting-of-boards-and-parts), the hole pattern on [lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md#fasten-the-lidar).

## Which directions the robot hides from itself

The lidar sits low at the front, so the legs, the arm's base and the body stand in its view. Your program must not take them for obstacles, and it must know where it can see nothing behind them. The table gives how many of the readings in a
direction were the robot itself, which means nearer than 0.2 m. The sides are alike, so each row holds for left and right, counted from straight ahead.

| Direction, to each side | Standing | Walking | Lying, legs folded | How far away |
|---|---|---|---|---|
| 0 to 50 degrees | none | hardly any | none | |
| 50 to 60 | 14 to 44 percent | 30 to 50 | 54 to 59 | 110 to 125 mm; lying 50 to 80 |
| 60 to 70 | 84 to 99 | 94 to 98 | 99 to 100 | the same |
| 70 to 80 | 51 to 87 | 61 to 70 | 99 to 100 | the same |
| 80 to 90 | 0 to 16 | 1 to 5 | 98 to 99 | the same |
| 90 to 100 | none | none | 4 to 24 | lying 70 to 85 mm |
| 100 to 110 | 0 to 3 | 1 to 3 | none | mostly 25 to 180 mm |
| 110 to 120 | 64 to 85 | 62 to 84 | 41 to 79 | mostly 25 to 45 mm |

**Ahead the view is free,** from 50 degrees left to 50 degrees right. At 60 to 80 degrees legs stand in the way (most likely the front ones, inferred) and hide what comes from there, so do not read silence in that direction as free floor. When the robot walks they move to and fro, and a direction
that was hidden in one turn can be open in the next. At 110 to 120 degrees a part close to the lidar shows in every posture.

**To take the legs out, work out where they are.** A fixed limit such as the range filter's 0.2 m also hides a real thing that stands close. If your program knows the joint angles, draw a straight line from joint to joint and on to the tip of the foot, and drop each reading that lies near such a line. Allow
**85 mm**: hits on the robot's own legs lay up to 84 mm from the line.

**The rule has its price.** Something that touches a leg is dropped too. Nor does it catch everything: in one sitting, in which the arm moved, 3 percent of the turns kept near readings that nobody explained.
The maker's joint topics give [commands, not measured angles](../api/servo-control.md), which adds an error of its own (not tried on the robot).

**From 120 to 240 degrees only the robot showed, in the one posture that was looked at.** In the lidar's own bytes, where nothing is blanked, 94 percent of the readings in that third were 20 to 227 mm away. The other 6 percent had no distance. Not one came from the room behind.
The servos were without power then, and nobody wrote down how the legs lay, most likely folded as when lying (inferred). Standing and walking were not looked at with nothing blanked. The sector that the maker's
settings take out most likely holds nothing you could use when the robot stands either, and that is most likely why they do it (inferred). To see behind the robot, turn it or fit another sensor.

How this is known: measured on the examined robot while another system than the maker's ran on its computer. The table was worked out from 7590 turns of 2026-12-31 on tiles and on carpet, in the stance and gait of that system and with the arm folded
([own-body-by-direction.csv](../evidence/2026-12-31-lidar-turns-and-own-body/own-body-by-direction.csv)); the maker's stance may shift the legs a little. The third behind is from 10 seconds at rest on 2026-12-30, servos without power by the owner's report, posture not recorded ([near-readings-by-direction.csv](../evidence/2026-12-30-lidar-raw-bytes/near-readings-by-direction.csv)). That the near readings are the robot follows from their distance.
The 84 mm come from 16049 turns of five sittings of 2026-12-30 and 2026-12-31, the robot standing or walking, on a box or on the floor ([own-legs-distance-from-middle-line.csv](../evidence/2026-12-31-lidar-turns-and-own-body/own-legs-distance-from-middle-line.csv)).

## How far and how exactly it measures

With direction and height known, the next question is how much to trust a distance. This table sets the figures of both data sheets beside what the examined lidar showed.

| Quantity | LD19 | STL-19P | Examined lidar |
|---|---|---|---|
| Farthest distance, light surface | 12 m | 12 m | 10.5 m was the farthest in scans, 15.96 m in the raw bytes (not checked) |
| Nearest distance | 0.02 m | 0.03 m | 0.020 m was the nearest seen |
| Error of the average distance | up to 45 mm | up to 30 mm | not measured |
| Scatter of single readings, standard deviation | 10 mm | 15 mm; less below 2 m | 2 to 27 mm, see below |
| Readings in a second | 4500 | 5000 | 4995 |
| Angle between two readings | 0.8 degrees | 0.72 degrees | 0.716 degrees |
| Ambient light it tolerates | 30 klx | 60 klx | not tried |

Until the label is read, reckon with an error of 45 mm. That is the error of an average; single readings scatter around it with a standard deviation of 10 mm (LD19) or 15 mm (STL-19P). Three limits deserve attention:

- **A dark surface shortens the range.** For the STL-19P the data sheet gives 8 m on black in place of 12 m on white.
- **Nearer than 300 mm the LD19 promises nothing.** It still gives readings that follow the distance, but its data sheet states no accuracy for them.
- **The lidar also sends weak readings beyond the 12 m of both data sheets.** In 10 seconds 320 of 49920 raw readings lay between 14.7 and 15.96 m, in each of 99 turns, all in one narrow direction 7 to 10 degrees to the right of ahead. Their strength was 6 to 27 of 255, half of them 10 or less.
  Whether a surface stood there or they were false echoes was not checked. So drop what lies beyond 12 m, and do not take it for a wall. 175 of them reached the 15 m of the range filter. So plus infinity can appear on `/scan` (inferred), and your program must be ready for it.

**At rest the examined lidar scattered little nearby and more farther away.** The standard deviation of the distance in one direction was 1.6 mm below 0.3 m, about 5 mm from 0.3 to 1 m, 12 mm from 1 to 2 m and 27 mm from 2 to 4 m. From 4 to 8 m
it was 6 mm, but only 15 directions lay there. These are upper limits, because each direction moves a little from turn to turn and a slanted surface then gives another distance. So take the middle of several turns where a centimeter counts. That does not
remove the error of the average, which has never been compared with a tape measure.

How this is known: the data sheets' figures are the part maker's; the last column was measured, the raw bytes and the scatter in 10 seconds at rest on 2026-12-30, with another system than the maker's on the computer ([counts.csv](../evidence/2026-12-30-lidar-raw-bytes/counts.csv), [far-readings.csv](../evidence/2026-12-30-lidar-raw-bytes/far-readings.csv), [scatter-at-rest.csv](../evidence/2026-12-30-lidar-raw-bytes/scatter-at-rest.csv)). All figures, with the conditions under which they hold, are in the [reference](#specified-performance) below.

## Connector and cable

When you replace the lidar or make a cable for it, you need to know what each contact of its socket carries. There is only one socket, for supply, data and speed control together. It has four contacts, 1.5 mm apart. Contact 1 is at the left end when you look into
the socket with the lidar upright. In this table a direction is seen from the lidar.

<!-- BEGIN GENERATED table file=data/hardware/pins.yaml columns=pin,signal,direction,voltage_mv where=board:lidar notes=no -->
| Pin | Signal | Direction | Voltage (mV) |
|---|---|---|---|
| 1 | Tx, data from the lidar | out | 3300 |
| 2 | PWM, speed control of the motor | in | not recorded |
| 3 | ground | ground | not recorded |
| 4 | P5V, supply | power-in | 5000 |
<!-- END GENERATED -->

**Connect by name, never contact to contact.** The contacts stand in another order at the expansion board, so a straight cable would put 5 V on a signal contact. Which contact goes where is on
[lidar and depth camera integration](../rebuild/lidar-and-camera-integration.md#wire-the-lidar).

`PWM` sets the speed of the motor. Join it to ground when nothing drives it, because the lidar then holds 10 turns a second by itself. Whether the maker's cable does so has not been checked. A signal on this contact, of at most 3.3 V, is the only
way to change the speed, because the lidar takes no commands over its serial line. The examined lidar turned 9.91 to 9.92 times a second, and very evenly: no turn was more than 2 percent longer or shorter than the usual one.

The supply may lie between 4.5 V and 5.5 V. The control board makes these 5 V, and they reach the lidar through the computer's header and the [expansion board](expansion-board.md) (inferred). **The robot's main switch does not stop the lidar while the computer has a supply of its own:**
it then turned and sent with the switch off. So it hangs on the computer's 5 V (inferred, not traced with a meter), and it adds its current to what that supply must give. To stop the head before you reach into the robot, shut the computer down and take its supply away as well. The current has not been measured, so reckon with
the higher figures of the data sheets: 300 mA while starting (LD19) and 290 mA while scanning (STL-19P). The robot's supplies are on [power](power.md), the cable on [wiring](wiring.md).

At the computer's end, the serial port must be free of a login console. Keep `nvgetty.service` disabled, because it would open one on this very port ([background services](../software/systemd-services.md#keep-the-login-console-off-the-lidars-port)).

How this is known: the part maker's documents ([LD19 development manual](../overview/references.md#ldrobot-ld19-development-manual) section 2 and
[STL-19P data sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 5.3), which agree on the socket and its contacts. The order at the expansion board is inferred from a photograph. Nothing was checked with a meter.
The speed is measured over 32354 turns of 2026-12-30 and 2026-12-31 ([turns.csv](../evidence/2026-12-31-lidar-turns-and-own-body/turns.csv)). That the lidar runs with the switch off was measured on 2026-12-30 ([first-listening.txt](../evidence/2026-12-30-lidar-raw-bytes/first-listening.txt)); that the switch was off is reported by its owner.

## Check that it works

Use this when scans seem to be missing. It only reads, and the robot may stand as it is. In [a shell in the container](../api/ros2-basics.md#get-a-shell) type (not tried on the robot):

```sh
ros2 topic hz /scan_raw
```

You should see a rate of about 10 a second. Ctrl+C ends the command.

- **If nothing comes,** the driver may have ended, because it gives up when no valid data arrive within 3 seconds of its start. Look at the lidar's cable. Then [start the robot's programs again](../software/operations.md#start-the-robots-programs-again);
  read the warning there first, because the legs and the arm move.
- **If scans come here,** the lidar and its driver work. Give the same command with `/scan`. If nothing comes there, the fault lies with the range filter.

**The lidar needs no program to run, and no order.** It turns and sends while nothing is sent to it, so it most likely begins by itself when it gets power (inferred; switching its supply on was not watched). The computer's own counter showed 255296 bytes received on that port and not one sent. The first program that opened the port soon after a restart of the computer, whose supply stayed on, on a system without a lidar driver, found it at full speed: about 19500 bytes a second. So when the driver stays silent
although the lidar has power, [listen to the port itself](../api/lidar-serial-protocol.md#link-settings): bytes that begin with `54 2C` mean that the lidar and its cable are good and the fault lies in the software. No bytes at all mean the cable, the supply or the lidar.

Do not take the name `/dev/lidar` for a sign of life. It exists also when no lidar is connected ([configuration](../software/configuration.md#stable-device-names)).

How this is known: the rate was measured with another program; the end of the driver was read in its source, not provoked. That the lidar sends without a program was measured on 2026-12-30
([first-listening.txt](../evidence/2026-12-30-lidar-raw-bytes/first-listening.txt)), with another system than the maker's on the computer.

## Change what is taken out

A lidar that works still leaves out what the maker's settings tell it to. You may want to keep readings nearer than 0.2 m, or to open the blanked sector. Of all the settings of the driver and the filter, these five are worth changing.

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,shipped_value,unit,effect where=page:hardware/lidar.md,worth_changing:yes notes=no -->
| Parameter | Value as shipped | Unit | Effect |
|---|---|---|---|
| enable_angle_crop_func | true (Hiwonder's code) | does not apply | If true, the readings between angle_crop_min and angle_crop_max are blanked: distance and intensity become NaN, not zero. |
| angle_crop_min | 120.0 (Hiwonder's code) | degrees | The angle, as the lidar itself counts it, at which the blanked part of the scan begins. Used only if enable_angle_crop_func is true. |
| angle_crop_max | 240.0 (Hiwonder's code) | degrees | The angle, as the lidar itself counts it, at which the blanked part of the scan ends. Used only if enable_angle_crop_func is true. |
| filter1.params.lower_threshold | 0.2 (Hiwonder's code) | m | Distances below this value are replaced by lower_replacement_value; so is one exactly at it, except where rounding saves it, as at the shipped 0.2. |
| filter1.params.upper_threshold | 15.0 (Hiwonder's code) | m | Distances at or above this value are replaced by upper_replacement_value. |
<!-- END GENERATED -->

The first three belong to the driver and stand in `/home/ubuntu/ros2_ws/src/peripherals/launch/include/ld19.launch.py`. The two thresholds belong to the range filter and stand in
`/home/ubuntu/ros2_ws/src/peripherals/config/lidar_filters_config.yaml`. Both files are in the container.

Two things can surprise you:

- **The crop angles are counted clockwise,** as the lidar itself counts them, while a scan counts to the left. The shipped 120 to 240 is the same both ways. But 90 to 180 would blank the right rear, which is 180 to 270 in the
  scan (inferred).
- **With the crop off, the robot most likely sees only itself there** (inferred). [Nothing of the room](#which-directions-the-robot-hides-from-itself) showed from 120 to 240 degrees in the one posture that was looked at. A few of these readings lay at 200 to 227 mm, just beyond the range filter's 0.2 m, so they would stay on `/scan` and look like
  an obstacle right behind the robot (inferred). Leave the crop on, unless you study the robot's own parts.

To make a change (not tried on the robot):

1. Copy the file to a place outside its folder, so that you have a way back.
2. Change the value with an editor.
3. [Start the robot's programs again](../software/operations.md#start-the-robots-programs-again), because neither program takes a new value while it runs. **The legs and the arm move at that start,** so rest the body and the arm on a support first, not in your hands, as told there.
   You need not build anything, because the robot reads both files from this folder as long as the switch [`need_compile`](../software/configuration.md#the-makers-switches) is `False`, as shipped.
4. Look at a scan. Directions that you have opened now hold distances, at least in part.

To undo it, put the copy back and start the programs again.

The filter that drops weak readings has no switch. It is written into the driver, so only a changed driver would keep them.

How this is known: the shipped values and the use of the switch from Hiwonder's code; what the settings do from the source of both programs.

## Limits and known problems

Of what the lidar misses, the worst is the blind third behind the robot, because the robot can walk backward into something that the lidar never reports.

A second limit comes from the walk. **The scan plane is fixed to the body, so it tips with every step.** In the maker's tripod walk the body nods by 2.9 to 3.6 degrees from lowest to highest, and
rolls by 1.3 to 2.0 degrees ([specifications](specifications.md#how-the-body-moves-while-it-walks)). Half of the nod, 1.5 to 1.8 degrees to each side, moves the plane ahead of the robot up and down by about 3 cm at a distance
of 1 m and by 8 to 9 cm at 3 m (inferred). From about 4.5 m on, the lowest part of a nod can bring the plane down to the floor (inferred), which then looks like a wall. So do not take a far, low or short-lived
reading during a walk for an obstacle; compare several scans, or look again when the robot stands.

How this is known: the tilt was measured with the motion sensor in the walks of 2026-12-28 ([body-motion.csv](../evidence/2026-12-28-walking-body-and-camera/body-motion.csv)). The movement of the plane is
worked out from it and from the height of 140 mm, and leaves out any rise and fall of the body; nobody has seen it in a scan.

The other known problems of the lidar follow.

<!-- BEGIN GENERATED problems page=hardware/lidar.md -->
### The maker's sources name two different lidar models

- **Affects:** lidar
- **What you see:** The manual and the driver's setting say LD19; the product page says STL-19P. The examined lidar gives about 504 readings a turn, about 5000 a second. The LD19 data sheet states 4500 a second, so the measurement speaks against the LD19.
- **What to do:** None needed for software; count the readings of each scan instead of assuming a number. The label on the examined unit will settle the model.
- **Known by:** Hiwonder's document
- **Evidence:** [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.8.2.4; [maker-product-page](../overview/references.md#maker-product-page) section "Specifications"; [evidence/2026-12-29-computer-and-container/ros-nodes.txt](../evidence/2026-12-29-computer-and-container/ros-nodes.txt) the lidar program's node is named /LD19; [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topic /scan_raw, angle_increment and scan_time; [evidence/2026-12-30-lidar-raw-bytes/counts.csv](../evidence/2026-12-30-lidar-raw-bytes/counts.csv) readings in a second; [ldrobot-ld19-data-sheet](../overview/references.md#ldrobot-ld19-data-sheet)

### The lidar reports nothing behind the robot

- **Affects:** `/scan_raw`, `/scan`
- **What you see:** Readings from 120 to 240 degrees are never valid (NaN), so a third of the circle, behind the robot, is missing. On `/scan`, readings below 0.2 m and above 15 m are minus and plus infinity.
- **Why:** The maker's launch file tells the lidar driver to leave this sector out.
- **What to do:** Test every reading with a function such as `isfinite`. Do not walk backward on the strength of the lidar.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/peripherals/launch/include/ld19.launch.py, angle_crop_min and angle_crop_max; [maker-code](../overview/references.md#maker-code) src/peripherals/config/lidar_filters_config.yaml

### The lidar driver can drop thin or dark objects nearer than 5 m

- **Affects:** `/scan_raw`, `/scan`
- **What you see:** A chair leg or a cable may be missing from the scan although it is within range.
- **Why:** A filter in the driver removes small groups of readings with weak returned light.
- **What to do:** Do not rely on the lidar alone to avoid thin objects. No parameter switches the filter off.
- **Known by:** inferred
- **Evidence:** [ldrobot-ldlidar-ros2-source](../overview/references.md#ldrobot-ldlidar-ros2-source) ldlidar_driver/src/filter/tofbf.cpp, NearFilter

### Inside a smooth closed wall the lidar driver can lose whole scans

- **Affects:** `/scan_raw`, `/scan`
- **What you see:** Every other scan is missing, and the ones that come hold about 100 readings in place of 500. With a lidar of 450 readings a turn no scan comes at all. If single points are 5 m away or more, scans come that hold only these.
- **Why:** When the points nearer than 5 m lie close to their neighbors all the way round, the driver's filter takes them for one group, joins the group with itself and then removes it.
- **What to do:** None needed so far: the robot's own parts break the ring, and in 4443 recorded scans it did not happen. Check the number of readings in each scan. For a driver of your own see rebuild/lidar-and-camera-lidar-driver.md.
- **Known by:** inferred
- **Evidence:** [ldrobot-ldlidar-ros2-source](../overview/references.md#ldrobot-ldlidar-ros2-source) ldlidar_driver/src/filter/tofbf.cpp, NearFilter; [ldrobot-ldlidar-ros2-source](../overview/references.md#ldrobot-ldlidar-ros2-source) ldlidar_driver/src/dataprocess/lipkg.cpp, AssemblePacket; pending: reading of 2026-12-28, the recordings of the three walks, topic /scan_raw, number of readings
<!-- END GENERATED -->

## Reference

The complete tables follow, for looking up a name or a number. First comes what was measured on the examined robot, then what the data sheets state, then settings, contacts and identity.

### Measured on the examined robot

Everything that was counted in the scans of this one lidar, with the conditions. The accuracy of a distance is not among it, because it was never compared with a tape measure.
The readings of 2026-12-30 and 2026-12-31 were made while another system than the maker's ran on the computer, so without the maker's driver and filter.

<!-- BEGIN GENERATED table file=data/hardware/sensor-specifications.yaml columns=quantity,measured_value,unit,conditions,known_by where=page:hardware/lidar.md,kind:measured -->
| Quantity | Measured | Unit | Conditions | Known by |
|---|---|---|---|---|
| Readings per turn | 504 (499 to 510) | readings | 32354 turns of 2026-12-30 and 2026-12-31, read without the maker's driver; the 4443 scans of 2026-12-28 held 501 to 506 | measured |
| Angle between two readings | 0.716 | degrees | Median of 4443 scans of 2026-12-28, as the scan message states it | measured |
| Distance readings per second | 4995 | readings per second | 10 seconds of raw bytes on 2026-12-30, robot at rest, read without the maker's driver; by the lidar's own time stamps | measured |
| Scans per second | 10.1 at rest, 9.9 in recordings with walking | Hz | 81 scans in 8 seconds on 2026-12-29; 4443 scans in three recordings on 2026-12-28 | measured |
| Readings without a distance, 120 to 240 degrees (behind the robot) | 99.9 | percent | 4443 scans of 2026-12-28 | measured |
| Readings without a distance, in all other directions | 24 to 26 | percent | Average of each of three recordings in a home, 4443 scans; mostly while walking | measured |
| Readings nearer than 0.2 m | 12 to 13 | percent of all readings | Counted as minus infinity on `/scan`; three recordings of 2026-12-28 | measured |
| Packets per second | 416 | packets per second | 10 seconds of raw bytes on 2026-12-30, robot at rest, read without the maker's driver; by the lidar's own time stamps | measured |
| Turns per second | 9.91 to 9.92 | Hz | 61 recordings of 2026-12-30 and 2026-12-31, 32354 turns, robot lying, standing and walking on its battery; read without the maker's driver | measured |
| Readings that the lidar itself sends as missing | 3.7 | percent of all readings | 10 seconds of raw bytes on 2026-12-30, robot at rest, read without the maker's driver; all 1839 had distance 0 and strength 0 | measured |
| Nearest and farthest distance that the lidar sent | 0.020 and 15.958 | m | 10 seconds of raw bytes on 2026-12-30, robot at rest, read without the maker's driver; 320 of 49920 readings lay beyond 12 m, 175 of them at 15 m or more | measured |
| Scatter of the distance in one direction, by distance | 1.6 below 0.3 m; 5 from 0.3 to 1 m; 12 from 1 to 2 m; 27 from 2 to 4 m; 6 from 4 to 8 m | mm (standard deviation) | 10 seconds of raw bytes on 2026-12-30, robot at rest, read without the maker's driver; the middle value of 292, 46, 85, 34 and 15 directions over 99 turns, surfaces not known | measured |
| Distances from 120 to 240 degrees with nothing blanked | 0.020 to 0.227, or none | m | 10 seconds of raw bytes on 2026-12-30, robot at rest, read without the maker's driver; 16647 readings, 6 percent of them without a distance; servos without power by the owner's report; how legs and arm lay was not written down | measured |
| Readings of the robot itself, 50 to 60 degrees to each side | standing 14 to 44, walking 30 to 50, lying 54 to 59 | percent of the readings there | Nearer than 0.2 m on 2026-12-31, on tiles and carpet, both sides; stance and gait of another program than the maker's | measured |
| Readings of the robot itself, 60 to 70 degrees to each side | standing 84 to 99, walking 94 to 98, lying 99 to 100 | percent of the readings there | Nearer than 0.2 m on 2026-12-31, on tiles and carpet, both sides; stance and gait of another program than the maker's | measured |
| Readings of the robot itself, 70 to 80 degrees to each side | standing 51 to 87, walking 61 to 70, lying 99 to 100 | percent of the readings there | Nearer than 0.2 m on 2026-12-31, on tiles and carpet, both sides; stance and gait of another program than the maker's | measured |
| Readings of the robot itself, 80 to 90 degrees to each side | standing 0 to 16, walking 1 to 5, lying 98 to 99 | percent of the readings there | Nearer than 0.2 m on 2026-12-31, on tiles and carpet, both sides; stance and gait of another program than the maker's | measured |
| Readings of the robot itself, 90 to 100 degrees to each side | standing 0, walking 0, lying 4 to 24 | percent of the readings there | Nearer than 0.2 m on 2026-12-31, on tiles and carpet, both sides; stance and gait of another program than the maker's | measured |
| Readings of the robot itself, 100 to 110 degrees to each side | standing 0 to 3, walking 1 to 3, lying 0 | percent of the readings there | Nearer than 0.2 m on 2026-12-31, on tiles and carpet, both sides; stance and gait of another program than the maker's | measured |
| Readings of the robot itself, 110 to 120 degrees to each side | standing 64 to 85, walking 62 to 84, lying 41 to 79 | percent of the readings there | Nearer than 0.2 m on 2026-12-31, on tiles and carpet, both sides; stance and gait of another program than the maker's | measured |
| Hits on the robot's own legs: distance from the line between the joints | up to 84 | mm | 16049 turns of 2026-12-30 and 2026-12-31 in five sittings, standing and walking, on a box and on the floor; stance and gait of another program than the maker's | measured |
| Direction of the lidar's own angle 0, and the way it counts | straight ahead to within about 3; clockwise seen from above | degrees | 16 walks and turns on carpet and tiles on 2026-12-31, by laying turns of the lidar one on another; read without the maker's driver | measured |

- **Angle between two readings:** Another source says: The LD19 data sheet states 0.8 degrees at 10 turns per second.
- **Distance readings per second:** Another source says: The LD19 data sheet states a fixed 4500 readings per second, so the lidar behaves like another model than the LD19 of the manual; its label has not been read. A student team measured about 5000 on its own ROSpider as well and takes that for the figure of the STL-19P, the model on the maker's product page.
- **Readings without a distance, 120 to 240 degrees (behind the robot):** The driver is set to leave out everything between 120 and 240 degrees, so the robot does not see behind itself. Both topics lack this part.
- **Turns per second:** The turns are even: from its first to its last reading a turn took 100.7 to 100.9 ms in the middle of each recording, with a standard deviation of 0.3 to 0.5 ms and 98.9 and 102.1 ms at the extremes. The 10.1 scans per second at rest are a count of 81 messages in 8 seconds and do not mean a faster head.
- **Nearest and farthest distance that the lidar sent:** No distance was compared with a tape measure; whether the readings beyond 12 m are true is not known. All 320 lay between 14.7 and 16 m in one narrow direction, 6.7 to 10.3 degrees to the right of ahead, and were weak: strength 6 to 27 of 255, half of them 10 or less. They came in each of 99 turns.
- **Scatter of the distance in one direction, by distance:** An upper limit, because a direction moves by up to one step from turn to turn, so slanted and broken surfaces add to it.
- **Distances from 120 to 240 degrees with nothing blanked:** One posture only, most likely with the legs folded as when lying (inferred). Standing and walking were not looked at with nothing blanked.
- **Hits on the robot's own legs: distance from the line between the joints:** A hit 50 mm or farther from every line was still there in 41 to 74 percent of the turns of a sitting, one 85 mm or farther in only 2 of the 16049, and that was not a leg. In a sixth sitting, in which the arm moved, 103 of 3779 turns kept such near hits; what they were was not found out. The 84 mm are not the thickness of a leg: they also hold the errors of the model and the age of the joint angles.
- **Direction of the lidar's own angle 0, and the way it counts:** In 12 of 13 straight walks the measured direction lay within 3 degrees of the ordered one; in the shortest, 90 mm long, 11 degrees beside it. A robot that walks a little askew would shift this, so an object at a known angle has still to settle the exact zero.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

<details>
<summary>Evidence of the 22 measured figures</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensor-specifications.yaml columns=quantity,measured_value,evidence where=page:hardware/lidar.md,kind:measured notes=no -->
| Quantity | Measured | Evidence |
|---|---|---|
| Readings per turn | 504 (499 to 510) | [evidence/2026-12-31-lidar-turns-and-own-body/turns.csv](../evidence/2026-12-31-lidar-turns-and-own-body/turns.csv); pending: reading of 2026-12-28, the recordings of the three walks (runs/walk-1 to walk-3), topic /scan_raw; [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topic /scan_raw |
| Angle between two readings | 0.716 | pending: reading of 2026-12-28, the recordings of the three walks (runs/walk-1 to walk-3), topic /scan_raw; [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topic /scan_raw, angle_increment |
| Distance readings per second | 4995 | [evidence/2026-12-30-lidar-raw-bytes/counts.csv](../evidence/2026-12-30-lidar-raw-bytes/counts.csv) readings in a second; [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topic /scan_raw, scan_time and time_increment; [rospider-2nd-robot-measurements](../overview/references.md#rospider-2nd-robot-measurements) line 119 |
| Scans per second | 10.1 at rest, 9.9 in recordings with walking | [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topic /scan_raw; pending: reading of 2026-12-28, the recordings of the three walks (runs/walk-1 to walk-3), topic /scan_raw |
| Readings without a distance, 120 to 240 degrees (behind the robot) | 99.9 | pending: reading of 2026-12-28, the recordings of the three walks (runs/walk-1 to walk-3), topic /scan_raw |
| Readings without a distance, in all other directions | 24 to 26 | pending: reading of 2026-12-28, the recordings of the three walks (runs/walk-1 to walk-3), topic /scan_raw |
| Readings nearer than 0.2 m | 12 to 13 | pending: reading of 2026-12-28, the recordings of the three walks (runs/walk-1 to walk-3), topic /scan |
| Packets per second | 416 | [evidence/2026-12-30-lidar-raw-bytes/counts.csv](../evidence/2026-12-30-lidar-raw-bytes/counts.csv) packets in a second |
| Turns per second | 9.91 to 9.92 | [evidence/2026-12-31-lidar-turns-and-own-body/turns.csv](../evidence/2026-12-31-lidar-turns-and-own-body/turns.csv) |
| Readings that the lidar itself sends as missing | 3.7 | [evidence/2026-12-30-lidar-raw-bytes/counts.csv](../evidence/2026-12-30-lidar-raw-bytes/counts.csv) readings with distance 0 and strength 0 |
| Nearest and farthest distance that the lidar sent | 0.020 and 15.958 | [evidence/2026-12-30-lidar-raw-bytes/counts.csv](../evidence/2026-12-30-lidar-raw-bytes/counts.csv) smallest and largest distance; [evidence/2026-12-30-lidar-raw-bytes/far-readings.csv](../evidence/2026-12-30-lidar-raw-bytes/far-readings.csv) |
| Scatter of the distance in one direction, by distance | 1.6 below 0.3 m; 5 from 0.3 to 1 m; 12 from 1 to 2 m; 27 from 2 to 4 m; 6 from 4 to 8 m | [evidence/2026-12-30-lidar-raw-bytes/scatter-at-rest.csv](../evidence/2026-12-30-lidar-raw-bytes/scatter-at-rest.csv) |
| Distances from 120 to 240 degrees with nothing blanked | 0.020 to 0.227, or none | [evidence/2026-12-30-lidar-raw-bytes/counts.csv](../evidence/2026-12-30-lidar-raw-bytes/counts.csv) readings from 120 to 240 degrees |
| Readings of the robot itself, 50 to 60 degrees to each side | standing 14 to 44, walking 30 to 50, lying 54 to 59 | [evidence/2026-12-31-lidar-turns-and-own-body/own-body-by-direction.csv](../evidence/2026-12-31-lidar-turns-and-own-body/own-body-by-direction.csv) |
| Readings of the robot itself, 60 to 70 degrees to each side | standing 84 to 99, walking 94 to 98, lying 99 to 100 | [evidence/2026-12-31-lidar-turns-and-own-body/own-body-by-direction.csv](../evidence/2026-12-31-lidar-turns-and-own-body/own-body-by-direction.csv) |
| Readings of the robot itself, 70 to 80 degrees to each side | standing 51 to 87, walking 61 to 70, lying 99 to 100 | [evidence/2026-12-31-lidar-turns-and-own-body/own-body-by-direction.csv](../evidence/2026-12-31-lidar-turns-and-own-body/own-body-by-direction.csv) |
| Readings of the robot itself, 80 to 90 degrees to each side | standing 0 to 16, walking 1 to 5, lying 98 to 99 | [evidence/2026-12-31-lidar-turns-and-own-body/own-body-by-direction.csv](../evidence/2026-12-31-lidar-turns-and-own-body/own-body-by-direction.csv) |
| Readings of the robot itself, 90 to 100 degrees to each side | standing 0, walking 0, lying 4 to 24 | [evidence/2026-12-31-lidar-turns-and-own-body/own-body-by-direction.csv](../evidence/2026-12-31-lidar-turns-and-own-body/own-body-by-direction.csv) |
| Readings of the robot itself, 100 to 110 degrees to each side | standing 0 to 3, walking 1 to 3, lying 0 | [evidence/2026-12-31-lidar-turns-and-own-body/own-body-by-direction.csv](../evidence/2026-12-31-lidar-turns-and-own-body/own-body-by-direction.csv) |
| Readings of the robot itself, 110 to 120 degrees to each side | standing 64 to 85, walking 62 to 84, lying 41 to 79 | [evidence/2026-12-31-lidar-turns-and-own-body/own-body-by-direction.csv](../evidence/2026-12-31-lidar-turns-and-own-body/own-body-by-direction.csv) |
| Hits on the robot's own legs: distance from the line between the joints | up to 84 | [evidence/2026-12-31-lidar-turns-and-own-body/own-legs-distance-from-middle-line.csv](../evidence/2026-12-31-lidar-turns-and-own-body/own-legs-distance-from-middle-line.csv) |
| Direction of the lidar's own angle 0, and the way it counts | straight ahead to within about 3; clockwise seen from above | [evidence/2026-12-31-lidar-turns-and-own-body/walks-by-lidar-and-motion-sensor.csv](../evidence/2026-12-31-lidar-turns-and-own-body/walks-by-lidar-and-motion-sensor.csv) |
<!-- END GENERATED -->

</details>

### Specified performance

LDROBOT's figures for both models: range, error, speed, light, supply, temperature, laser class and working life. The label has to settle which of them apply. Both models are in laser class 1 of IEC 60825.

<details>
<summary>All 36 stated figures, smallest, typical and largest</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensor-specifications.yaml columns=quantity,part_model,minimum,typical,maximum,unit,known_by where=page:hardware/lidar.md,kind:specified -->
| Quantity | Model the figure is for | Minimum | Typical or stated | Maximum | Unit | Known by |
|---|---|---|---|---|---|---|
| Distance range | LD19 | 0.02 | does not apply | 12 | m | part maker's document |
| Distance range | STL-19P | 0.03 | does not apply | 12 | m | part maker's document |
| Distance range, dark surface | STL-19P | 0.03 | does not apply | 8 | m | part maker's document |
| Error of the average distance | LD19 | -45 | does not apply | 45 | mm | part maker's document |
| Error of the average distance | STL-19P | -30 | does not apply | 30 | mm | part maker's document |
| Standard deviation of a distance reading | LD19 | does not apply | 10 | does not apply | mm | part maker's document |
| Standard deviation of a distance reading | STL-19P | does not apply | 15 | does not apply | mm | part maker's document |
| Resolution of a distance reading | LD19 | does not apply | 15 | does not apply | mm | part maker's document |
| Turns per second | LD19 | 5 | 10 | 13 | Hz | part maker's document |
| Turns per second | STL-19P | 6 | 10 | 13 | Hz | part maker's document |
| Distance readings per second | LD19 | does not apply | 4500 | does not apply | readings per second | part maker's document |
| Distance readings per second | STL-19P | does not apply | 5000 | does not apply | readings per second | part maker's document |
| Distance readings per second, by the manufacturer's driver | LD19, LD06, STL-06P, STL-26 | does not apply | 4500 for the LD19 and LD06, 5000 for the STL-06P and STL-26 | does not apply | readings per second | part maker's document |
| Angle between two readings | LD19 | does not apply | 0.8 | does not apply | degrees | part maker's document |
| Angle between two readings | STL-19P | does not apply | 0.72 | does not apply | degrees | part maker's document |
| Error of the angle | LD19 | does not apply | does not apply | 2 | degrees | part maker's document |
| Error of the angle | STL-19P | -1 | 0 | 1 | degrees | part maker's document |
| Tilt of the scan plane | LD19 | 0 | 0.5 | 2 | degrees | part maker's document |
| Tilt of the scan plane | STL-19P | 0.5 | does not apply | 2 | degrees | part maker's document |
| Height of the scan plane above the frame lidar_frame | LD19 | does not apply | about 26 without ears, 27 with ears | does not apply | mm | inferred |
| Ambient light it tolerates | LD19 | does not apply | does not apply | 30 | klx | part maker's document |
| Ambient light it tolerates | STL-19P | does not apply | does not apply | 60 | klx | part maker's document |
| Laser wavelength | LD19 | 895 | 905 | 915 | nm | part maker's document |
| Laser wavelength | STL-19P | 895 | 905 | 915 | nm | part maker's document |
| Laser safety class | LD19 | does not apply | Class 1 of IEC 60825 | does not apply | does not apply | part maker's document |
| Laser safety class | STL-19P | does not apply | Class 1 of IEC 60825 | does not apply | does not apply | part maker's document |
| Supply voltage | LD19 | 4.5 | 5 | 5.5 | V | part maker's document |
| Supply voltage | STL-19P | 4.5 | 5 | 5.5 | V | part maker's document |
| Supply current while starting | LD19 | does not apply | 300 | does not apply | mA | part maker's document |
| Supply current while scanning | LD19 | does not apply | 180 | does not apply | mA | part maker's document |
| Supply current while scanning | STL-19P | does not apply | 290 | does not apply | mA | part maker's document |
| Operating temperature | LD19 | -10 | 25 | 40 | degrees Celsius | part maker's document |
| Operating temperature | STL-19P | -10 | 25 | 45 | degrees Celsius | part maker's document |
| Working life | LD19 | 10000 | does not apply | does not apply | h | part maker's document |
| Working life | STL-19P | 10000 | does not apply | does not apply | h | part maker's document |
| Turns per second, by Hiwonder | LD19 | 9.9 | 10 | 10.1 | Hz | Hiwonder's document |

- **Error of the average distance:** Nearer than 300 mm the lidar still gives readings, but its data sheet states no accuracy for them, only that they follow the distance.
- **Height of the scan plane above the frame lidar_frame:** Reasoning: The data sheet's drawing shows the laser 7.8 mm below the top of a housing with ears, 34.8 mm high; for the housing without ears the same sheet gives a height of 33.5 mm. In the maker's robot model lidar_frame lies at the underside of the housing. Not measured on the robot.
<!-- END GENERATED -->

</details>

<details>
<summary>Conditions of each figure, and where it is stated</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensor-specifications.yaml columns=quantity,part_model,conditions,evidence where=page:hardware/lidar.md,kind:specified notes=no -->
| Quantity | Model the figure is for | Conditions | Evidence |
|---|---|---|---|
| Distance range | LD19 | surface that returns 70 percent of the light | [ldrobot-ld19-data-sheet](../overview/references.md#ldrobot-ld19-data-sheet) section 2.3 |
| Distance range | STL-19P | white surface that returns 80 percent of the light | [ldrobot-stl-19p-data-sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 4.1 |
| Distance range, dark surface | STL-19P | black surface that returns 4 percent of the light | [ldrobot-stl-19p-data-sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 4.1 |
| Error of the average distance | LD19 | 300 mm to 12 m, average of 100 readings, matt surface that returns 70 percent of the light | [ldrobot-ld19-data-sheet](../overview/references.md#ldrobot-ld19-data-sheet) section 2.3 |
| Error of the average distance | STL-19P | 2 to 12 m, white surface; within 20 mm from 0.5 to 2 m and within 10 mm from 0.03 to 0.5 m | [ldrobot-stl-19p-data-sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 4.1 |
| Standard deviation of a distance reading | LD19 | 300 mm to 12 m | [ldrobot-ld19-data-sheet](../overview/references.md#ldrobot-ld19-data-sheet) section 2.3 |
| Standard deviation of a distance reading | STL-19P | 2 to 12 m, white surface; 4 mm from 0.5 to 2 m and 2 mm from 0.03 to 0.5 m | [ldrobot-stl-19p-data-sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 4.1 |
| Resolution of a distance reading | LD19 | does not apply | [ldrobot-ld19-data-sheet](../overview/references.md#ldrobot-ld19-data-sheet) section 2.3 |
| Turns per second | LD19 | speed set from outside through the control pin | [ldrobot-ld19-data-sheet](../overview/references.md#ldrobot-ld19-data-sheet) section 2.3 |
| Turns per second | STL-19P | speed set from outside through the control pin | [ldrobot-stl-19p-data-sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 4.1 |
| Distance readings per second | LD19 | fixed | [ldrobot-ld19-data-sheet](../overview/references.md#ldrobot-ld19-data-sheet) section 2.3 |
| Distance readings per second | STL-19P | fixed | [ldrobot-stl-19p-data-sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 4.1 |
| Distance readings per second, by the manufacturer's driver | LD19, LD06, STL-06P, STL-26 | The driver's own table of models; it has no entry for the STL-19P. Only the LD06, the LD19 and the STL27L (21600) can be chosen by a product name | [ldrobot-ldlidar-ros2-source](../overview/references.md#ldrobot-ldlidar-ros2-source) ldlidar_driver/src/dataprocess/lipkg.cpp function SetProductType; [evidence/2026-12-29-computer-and-container/third-party-file-hashes.txt](../evidence/2026-12-29-computer-and-container/third-party-file-hashes.txt) ldlidar_driver/src/dataprocess/lipkg.cpp |
| Angle between two readings | LD19 | at 10 turns per second | [ldrobot-ld19-data-sheet](../overview/references.md#ldrobot-ld19-data-sheet) section 2.3 |
| Angle between two readings | STL-19P | at 10 turns per second | [ldrobot-stl-19p-data-sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 4.1 |
| Error of the angle | LD19 | does not apply | [ldrobot-ld19-data-sheet](../overview/references.md#ldrobot-ld19-data-sheet) section 2.3 |
| Error of the angle | STL-19P | does not apply | [ldrobot-stl-19p-data-sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 4.1 |
| Tilt of the scan plane | LD19 | does not apply | [ldrobot-ld19-data-sheet](../overview/references.md#ldrobot-ld19-data-sheet) section 2.2 |
| Tilt of the scan plane | STL-19P | does not apply | [ldrobot-stl-19p-data-sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 4.1 |
| Height of the scan plane above the frame lidar_frame | LD19 | The scan plane is then about 61 or 62 mm above the frame base_link | [ldrobot-ld19-data-sheet](../overview/references.md#ldrobot-ld19-data-sheet) page 7; [maker-code](../overview/references.md#maker-code) src/simulations/rospider_description/urdf/lidar.urdf.xacro joint lidar_link_joint; [maker-code](../overview/references.md#maker-code) src/simulations/rospider_description/meshes/body/lidar_link.STL |
| Ambient light it tolerates | LD19 | does not apply | [ldrobot-ld19-data-sheet](../overview/references.md#ldrobot-ld19-data-sheet) section 2.3 |
| Ambient light it tolerates | STL-19P | does not apply | [ldrobot-stl-19p-data-sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 4.1 |
| Laser wavelength | LD19 | infrared, not visible | [ldrobot-ld19-data-sheet](../overview/references.md#ldrobot-ld19-data-sheet) section 2.2 |
| Laser wavelength | STL-19P | infrared, not visible | [ldrobot-stl-19p-data-sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 4.3 |
| Laser safety class | LD19 | does not apply | [ldrobot-ld19-data-sheet](../overview/references.md#ldrobot-ld19-data-sheet) section 2.2 |
| Laser safety class | STL-19P | does not apply | [ldrobot-stl-19p-data-sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 4.3 |
| Supply voltage | LD19 | does not apply | [ldrobot-ld19-data-sheet](../overview/references.md#ldrobot-ld19-data-sheet) section 2.1 |
| Supply voltage | STL-19P | does not apply | [ldrobot-stl-19p-data-sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 4.2 |
| Supply current while starting | LD19 | does not apply | [ldrobot-ld19-data-sheet](../overview/references.md#ldrobot-ld19-data-sheet) section 2.1 |
| Supply current while scanning | LD19 | does not apply | [ldrobot-ld19-data-sheet](../overview/references.md#ldrobot-ld19-data-sheet) section 2.1 |
| Supply current while scanning | STL-19P | does not apply | [ldrobot-stl-19p-data-sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 4.2 |
| Operating temperature | LD19 | does not apply | [ldrobot-ld19-data-sheet](../overview/references.md#ldrobot-ld19-data-sheet) section 2.1 |
| Operating temperature | STL-19P | does not apply | [ldrobot-stl-19p-data-sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 4.1 |
| Working life | LD19 | does not apply | [ldrobot-ld19-data-sheet](../overview/references.md#ldrobot-ld19-data-sheet) section 2.3 |
| Working life | STL-19P | does not apply | [ldrobot-stl-19p-data-sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 4.1 |
| Turns per second, by Hiwonder | LD19 | reached within 3 seconds after power-on | [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.8.2.4, page 98 |
<!-- END GENERATED -->

</details>

### The two lists of a scan

Size, format and unit of the distances and of the strengths, with what marks a missing reading. The rate is the lidar's own; the measured rate of the topic is on [sensor interfaces](../api/sensor-interfaces.md#lidar).

<details>
<summary>Distances and strengths: size, format, unit, rate, range</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensor-streams.yaml columns=stream,read_through,size,format,unit,rate_hz,known_by where=page:hardware/lidar.md -->
| Stream | Read through | Size | Format | Unit | Rate at the sensor (Hz) | Known by |
|---|---|---|---|---|---|---|
| Distances of one turn | `/scan_raw` | about 504 readings per turn (501 to 506 seen) | sensor_msgs/msg/LaserScan, field ranges: 32-bit floating point | m | 10 (measured) | measured |
| Strength of the returned light, one value for each distance | `/scan_raw` | as many as there are distances | sensor_msgs/msg/LaserScan, field intensities: 32-bit floating point holding whole numbers | does not apply | 10 (measured) | measured |

- **Distances of one turn:** The first reading points straight ahead and the angle grows counterclockwise seen from above, 0.72 degrees from one reading to the next. The lidar itself counts clockwise; its driver turns the order round. The topic `/scan` holds the same scan with everything nearer than 0.2 m replaced by minus infinity and everything beyond 15 m by plus infinity. The number of readings changes from turn to turn, so take it from each message. The time in the message is the moment it was published, after the turn was complete, not the moment of the first reading.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/sensor-streams.yaml columns=stream,no_reading_value,range,known_by where=page:hardware/lidar.md notes=no -->
| Stream | Value for no reading | Range as delivered | Known by |
|---|---|---|---|
| Distances of one turn | NaN (measured) | 0.024 to 10.5 seen, besides the few 0.0; the message states 0.02 to 25 | measured |
| Strength of the returned light, one value for each distance | NaN (measured) | 6 to 255 seen | measured |
<!-- END GENERATED -->

</details>

### All settings

The parameters are what the launch file and the filter's file hand to the two programs. The four other settings are fixed inside the driver or the lidar, so no parameter changes them.

<details>
<summary>The 18 parameters of driver and range filter, with their values as shipped</summary>

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,node,shipped_value,unit,set_in,effect,known_by where=page:hardware/lidar.md -->
| Parameter | Node | Value as shipped | Unit | Set in | Effect | Known by |
|---|---|---|---|---|---|---|
| product_name | /LD19 | LDLiDAR_LD19 (Hiwonder's code) | does not apply | peripherals/launch/include/ld19.launch.py | Tells the driver which model is connected. The driver ends with an error on any other name. | part maker's document |
| topic_name | /LD19 | scan (Hiwonder's code) | does not apply | peripherals/launch/include/ld19.launch.py | The name of the topic on which the driver publishes. | part maker's document |
| frame_id | /LD19 | lidar_frame (Hiwonder's code) | does not apply | peripherals/launch/include/ld19.launch.py | The frame name in the header of the scans. | part maker's document |
| port_name | /LD19 | does not apply | does not apply | peripherals/launch/include/ld19.launch.py | The device path of the lidar's serial line. The path is in data/hardware/buses.yaml. | part maker's document |
| port_baudrate | /LD19 | does not apply | bit/s | peripherals/launch/include/ld19.launch.py | The speed of the lidar's serial line. The speed is in data/hardware/buses.yaml. | part maker's document |
| laser_scan_dir | /LD19 | true (Hiwonder's code) | does not apply | peripherals/launch/include/ld19.launch.py | True puts the readings of a scan in counterclockwise order; false, in clockwise order. | part maker's document |
| enable_angle_crop_func | /LD19 | true (Hiwonder's code) | does not apply | peripherals/launch/include/ld19.launch.py | If true, the readings between angle_crop_min and angle_crop_max are blanked: distance and intensity become NaN, not zero. | part maker's document |
| angle_crop_min | /LD19 | 120.0 (Hiwonder's code) | degrees | peripherals/launch/include/ld19.launch.py | The angle, as the lidar itself counts it, at which the blanked part of the scan begins. Used only if enable_angle_crop_func is true. | part maker's document |
| angle_crop_max | /LD19 | 240.0 (Hiwonder's code) | degrees | peripherals/launch/include/ld19.launch.py | The angle, as the lidar itself counts it, at which the blanked part of the scan ends. Used only if enable_angle_crop_func is true. | part maker's document |
| filter1.name | /scan_to_scan_filter_chain | box_filter | does not apply | peripherals/config/lidar_filters_config.yaml | A label for the first filter of the chain. It chooses nothing. (part maker's document) | Hiwonder's code |
| filter1.type | /scan_to_scan_filter_chain | laser_filters/LaserScanRangeFilter | does not apply | peripherals/config/lidar_filters_config.yaml | Which filter is the first of the chain. The one named here replaces every distance outside two limits. (part maker's document) | Hiwonder's code |
| filter1.params.lower_threshold | /scan_to_scan_filter_chain | 0.2 (Hiwonder's code) | m | peripherals/config/lidar_filters_config.yaml | Distances below this value are replaced by lower_replacement_value; so is one exactly at it, except where rounding saves it, as at the shipped 0.2. | part maker's document |
| filter1.params.upper_threshold | /scan_to_scan_filter_chain | 15.0 (Hiwonder's code) | m | peripherals/config/lidar_filters_config.yaml | Distances at or above this value are replaced by upper_replacement_value. | part maker's document |
| filter1.params.lower_replacement_value | /scan_to_scan_filter_chain | -.inf (Hiwonder's code) | m | peripherals/config/lidar_filters_config.yaml | What a distance at or below lower_threshold is replaced by. | part maker's document |
| filter1.params.upper_replacement_value | /scan_to_scan_filter_chain | .inf (Hiwonder's code) | m | peripherals/config/lidar_filters_config.yaml | What a distance at or above upper_threshold is replaced by. | part maker's document |
| filter1.params.use_message_range_limits | /scan_to_scan_filter_chain | false (Hiwonder's code) | does not apply | peripherals/config/lidar_filters_config.yaml | If true, the limits range_min and range_max of each scan message are used in place of lower_threshold and upper_threshold. | part maker's document |
| filter2.name | /scan_to_scan_filter_chain | not set | does not apply | nothing sets it | The label of a second filter in the chain. It is not set, so the chain has one filter. (part maker's document) | Hiwonder's code |
| filter2.type | /scan_to_scan_filter_chain | not set | does not apply | nothing sets it | The kind of a second filter in the chain. It is not set, so the chain has one filter. (part maker's document) | Hiwonder's code |

- **topic_name:** The launch file renames the topic scan to scan_raw, so the raw scans appear on /scan_raw; /scan carries the scans after the lidar filter.
- **frame_id:** The launch file accepts an argument lidar_frame and does not use it: the name is written fixed.
- **enable_angle_crop_func:** This blanks a third of every scan. The driver's own README says that blanked readings become 0; its code writes NaN.
- **filter1.name:** The label is box_filter, but the filter is a distance filter, not a box filter.
- **filter1.params.lower_replacement_value:** A program that reads /scan must expect minus infinity, plus infinity and NaN among the distances.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>The 4 fixed settings: speed, scale, stated range, filter for weak readings</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensor-settings.yaml columns=setting,value,unit,part_default,effect,known_by where=page:hardware/lidar.md -->
| Setting | Value as shipped | Unit | Default without it | Effect | Known by |
|---|---|---|---|---|---|
| Turning speed | 10 | turns per second | 10 while the control pin of the lidar is grounded (part maker's document) | Sets how many scans arrive in a second and how close together their readings lie. | measured |
| Millimeters to meters | 0.001 | m per mm | does not apply | The lidar sends whole millimeters; the driver publishes meters. | part maker's document |
| range_min and range_max in the scan message | 0.02 and 25 | m | does not apply | The message states these limits for every lidar the driver knows. They are not the limits of the lidar that is fitted. | measured |
| Filter for single near readings | on | does not apply | does not apply | Nearer than 5 m, small groups of readings with weak returned light are dropped and show as NaN. A thin object can vanish that way. | part maker's document |

- **Turning speed:** The lidar takes no commands over its serial line, so its speed can only be changed through the control pin. Counted over 32354 turns it is 9.91 to 9.92.
- **Millimeters to meters:** The driver's source file on the examined robot is identical to its manufacturer's public one.
- **range_min and range_max in the scan message:** Another source says: The data sheet of the LD19 states 0.02 to 12 m.
- **Filter for single near readings:** Groups of one or two readings are dropped when their strength is on average below 220 of 255, larger groups of up to 15 when it is not above 15. No parameter switches the filter off. Read from the driver's source, which is identical on the examined robot; the effect was not measured.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>Where each fixed setting is made, what applies it, and when a change takes effect</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensor-settings.yaml columns=setting,kind,set_in,applied_by,takes_effect,one_unit_only where=page:hardware/lidar.md notes=no -->
| Setting | Kind | Set in | Applied by | Takes effect | For one unit only |
|---|---|---|---|---|---|
| Turning speed | inside-sensor | unknown (measure it during the teardown) | the lidar | unknown (measure it during the teardown) | no |
| Millimeters to meters | scale-factor | src/demo.cpp of the lidar driver | the lidar driver, node `/LD19` | driver-restart | no |
| range_min and range_max in the scan message | fixed-in-program | src/demo.cpp of the lidar driver | the lidar driver, node `/LD19` | driver-restart | no |
| Filter for single near readings | fixed-in-program | ldlidar_driver/src/filter/tofbf.cpp of the lidar driver | the lidar driver, node `/LD19` | driver-restart | no |
<!-- END GENERATED -->

</details>

### Socket, position and identity

What is recorded about the part itself. No photograph of it is published yet.

<details>
<summary>The socket and its 4 contacts, with the highest allowed voltages</summary>

<!-- BEGIN GENERATED table file=data/hardware/connectors.yaml columns=designator,purpose,family,pitch_mm,pin_count,pin_1_mark,known_by where=board:lidar -->
| Designator | Purpose | Family | Pitch (mm) | Pins | Where pin 1 is | Known by |
|---|---|---|---|---|---|---|
| lidar socket | Supply, data and motor control of the lidar. | ZH series, 1.5 mm (named ZH1.5T-4P) | 1.5 | 4 | At the left end, looking into the socket with the lidar upright. (part maker's document) | part maker's document |

- **lidar socket:** From the manual of the LD19. The STL-19P has the same socket with the same pins in the same order. The label of the examined lidar has not been read.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/pins.yaml columns=connector,pin,signal,direction,voltage_mv,max_voltage_mv,known_by where=board:lidar -->
| Connector | Pin | Signal | Direction | Voltage (mV) | Highest allowed (mV) | Known by |
|---|---|---|---|---|---|---|
| lidar-connector | 1 | Tx, data from the lidar | out | 3300 | does not apply | part maker's document |
| lidar-connector | 2 | PWM, speed control of the motor | in | not recorded | 3300 | part maker's document |
| lidar-connector | 3 | ground | ground | not recorded | not recorded | part maker's document |
| lidar-connector | 4 | P5V, supply | power-in | 5000 | 5500 | part maker's document |

- **lidar-connector:** Must be connected to ground when it is not used; the lidar then turns at its own 10 turns a second.
- **lidar-connector:** The lidar works from 4.5 V to 5.5 V.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>Position and rotation in the maker's robot model</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensors.yaml columns=location,frame,parent_frame,position_mm,position_measured_mm,rotation_deg where=page:hardware/lidar.md notes=no -->
| Location | Frame | Parent frame | Position x, y, z (mm) | Position measured x, y, z (mm) | Rotation roll, pitch, yaw (degrees) |
|---|---|---|---|---|---|
| At the front of the body, below the base of the arm. (Hiwonder's code) | lidar_frame (Hiwonder's code) | base_link (Hiwonder's code) | 101.6, 0.2, 35.2 (Hiwonder's code) | unknown (measure it during the teardown) | 0, -0.06, 0.04 (Hiwonder's code) |
<!-- END GENERATED -->

</details>

<details>
<summary>Manufacturer, model and documents of the lidar</summary>

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,made_by,model,references,origin,known_by where=page:hardware/lidar.md -->
| Name | Made by | Model | Documents | Origin | Known by |
|---|---|---|---|---|---|
| Lidar (2-D, 360 degrees) | LDROBOT (inferred) | unknown (photograph it during the teardown) | [LD19 development manual](https://elecrow.com/download/product/SLD06360F/LD19_Development%20Manual_V2.3.pdf) ([entry](../overview/references.md#ldrobot-ld19-development-manual)); [LD19 data sheet](https://ws.dfrobot.com.cn/Fi2C_5ICX6v1yCkN1mJls6WYbLvt) ([entry](../overview/references.md#ldrobot-ld19-data-sheet)); [STL-19P data sheet](https://files.waveshare.com/wiki/D500-LiDAR-Kit/LDROBOT_STL-19P_Datasheet_EN_v1.0%281%29.pdf) ([entry](../overview/references.md#ldrobot-stl-19p-data-sheet)); [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([entry](../overview/references.md#ldrobot-ldlidar-ros2-source)) | off the shelf | Hiwonder's document |

- **Lidar (2-D, 360 degrees):** The scans of the examined lidar fit the STL-19P better: about 5000 distance readings a second, the figure in LDROBOT's data sheet for the STL-19P, where the LD19 has 4500 (inferred). The driver works with either.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/sensors.yaml columns=name,measures,fitted,component,origin,known_by where=page:hardware/lidar.md -->
| Sensor | Measures | On the examined robot | Part | Origin | Known by |
|---|---|---|---|---|---|
| Lidar | Distance to the nearest surface, and strength of the returned light, all around the robot in one plane. | fitted | lidar | off the shelf | measured |

- **Lidar:** It reaches the computer over a serial line, opened as /dev/lidar. By the LD19 data sheet it only sends; it takes no commands. Which model it is has not been read off its label. For LD19: the maker's manual, and the product name LDLiDAR_LD19 in the launch file that starts its driver. For STL-19P: the maker's product page, and the measured 5000 readings a second, the figure in LDROBOT's data sheet for that model, where the LD19 gives 4500.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

**Next:** [sensor interfaces](../api/sensor-interfaces.md#lidar), to read a scan in your own program, or [depth camera](depth-camera.md), the robot's other eye, for what lies below the scan plane.

## Open questions

The label is the gap that matters most, because it settles the model and with it the accuracy and the current. The second is the accuracy of a distance, which nobody has compared with a tape measure. How the scan plane tips while the robot walks is only worked out from the tilt of the body.

<details>
<summary>What has not been read or measured</summary>

<!-- BEGIN GENERATED unknowns files=data/components.yaml,data/hardware/sensors.yaml,data/hardware/sensor-streams.yaml,data/hardware/sensor-specifications.yaml,data/hardware/sensor-settings.yaml where=page:hardware/lidar.md -->
**Photograph it during the teardown** (1)

- `data/components.yaml` lidar, model: LD19 according to the manual and the driver setting, STL-19P according to the product page

**Measure it during the teardown** (3)

- `data/hardware/sensor-settings.yaml` lidar-turning-speed, set in: whether the control pin of the lidar is grounded or driven
- `data/hardware/sensor-settings.yaml` lidar-turning-speed, takes effect
- `data/hardware/sensors.yaml` lidar, position measured mm
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **Which lidar it is:** settle the model from the label; the maker's sources disagree (see [known problems](../overview/known-problems.md)).
- TODO(teardown-photo): **Socket, position and identity:** enter a row for the bracket that holds the lidar, if there is one, and say whether it is the maker's own part.
- TODO(teardown-photo): **Which lidar it is:** copy the text of the label, without the serial number: model, hardware revision, supply and laser class.
- TODO(teardown-photo): **Socket, position and identity:** the lidar from the top, the bottom and four sides, with its label and its socket legible.
- TODO(teardown-photo): **Mounting and scan direction:** the lidar installed, showing which way its front mark points and what stands in its view.
- TODO(teardown-measure): **Mounting and scan direction:** measure the position of the scan plane on the body.
- TODO(robot-on): **Mounting and scan direction:** in the default stance, measure with a ruler from the floor to the center of the lidar's window. About 140 mm confirms the height worked out above.
- TODO(robot-on): **Mounting and scan direction:** settle angle 0 to a degree with an object placed at a known angle. So far it is known to within about 3 degrees, and the direction of counting is settled.
- TODO(robot-on): **Mounting and scan direction:** repeat the list of the directions that the robot hides with the maker's programs running, in their standard stance and while walking; the list above is from another program's stance.
- TODO(robot-on): **Which directions the robot hides from itself:** look at 120 to 240 degrees with nothing blanked while the robot stands and walks.
- TODO(teardown-measure): **Connector and cable:** check that the socket on the lidar has the 1.5 mm pitch of the data sheets. Its cable is an open point of [wiring](wiring.md).
- TODO(teardown-measure): **Connector and cable:** trace the lidar's 5 V with a meter from the computer's header through the expansion board, and enter the supply on [power](power.md). So far it is only known that the lidar runs on what the computer gets.
- TODO(robot-on): **Connector and cable:** measure the supply voltage at the lidar and the current it draws, at start and while scanning, with leads fitted while the battery was out and the computer without power, by the rules of [layer 11](../teardown/refitting-and-first-power-on.md#layer-11-powered-measurements-body-open).
- TODO(robot-on): **How far and how exactly it measures:** measure the accuracy at several distances against a tape measure, and the spread too, on a light and on a dark surface that stand square to the beam. The spread above is from surfaces that nobody noted.
- TODO(robot-on): **How far and how exactly it measures:** measure the shortest distance it reports correctly.
- TODO(robot-on): **Check that it works:** say how you can see that the lidar works: whether the turning of its head can be seen or heard from outside, and any light.
- TODO(robot-on): **Limits and known problems:** describe what it does not see or sees wrongly: glass, mirrors, black surfaces, sunlight, and anything above or below the scan plane.
- TODO(saved-files): **Limits and known problems:** look in the scans recorded during the walks of 2026-12-28 for the movement of the scan plane, for example readings of the floor beyond about 4.5 m that come and go with the step.
- TODO(not-findable): name the chips inside the sealed housing; opening it would likely spoil the lidar.
- TODO(robot-on): **Limits and known problems:** with the robot still, stand a thin dark rod about 1 m in front of the lidar, record `/scan_raw`, and repeat with a wide pale board. This shows whether the driver drops thin dark objects.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>12 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>9 places cited</summary>

  - src/peripherals/launch/include/ld19.launch.py
  - src/peripherals/launch/include/ld19.launch.py ms200_node
  - src/peripherals/launch/include/ld19.launch.py, angle_crop_min and angle_crop_max
  - src/peripherals/config/lidar_filters_config.yaml
  - src/simulations/rospider_description/urdf/lidar.urdf.xacro joint lidar_link_joint
  - src/simulations/rospider_description/meshes/body/lidar_link.STL
  - src/peripherals/launch/include/ld19.launch.py product_name
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint joint1
  - src/simulations/rospider_description/urdf/lidar.urdf.xacro

  </details>

- [Hiwonder's manual](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/) ([details](../overview/references.md#maker-manual)): section 1.8.2.4
- [Hiwonder's product page](https://www.hiwonder.com/products/rospider) ([details](../overview/references.md#maker-product-page)): section "Specifications"
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - section 1.8.2.4
  - section 1.8.2.4, page 98
  - section 1.8.2.4, page 99
- [Hiwonder's manual, chapter 3](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/3_LiDAR_Course.html) ([details](../overview/references.md#maker-manual-chapter-3))
- [LD19 development manual](https://elecrow.com/download/product/SLD06360F/LD19_Development%20Manual_V2.3.pdf) ([details](../overview/references.md#ldrobot-ld19-development-manual)): section 2
- [LD19 data sheet](https://ws.dfrobot.com.cn/Fi2C_5ICX6v1yCkN1mJls6WYbLvt) ([details](../overview/references.md#ldrobot-ld19-data-sheet))

  <details>
  <summary>6 places cited</summary>

  - page 7
  - section 2.3
  - section 2.2
  - section 2.1
  - section 3.2
  - section 3.1

  </details>

- [STL-19P data sheet](https://files.waveshare.com/wiki/D500-LiDAR-Kit/LDROBOT_STL-19P_Datasheet_EN_v1.0%281%29.pdf) ([details](../overview/references.md#ldrobot-stl-19p-data-sheet))
  - section 5.3
  - section 4.1
  - section 4.3
  - section 4.2
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](../overview/references.md#ldrobot-ldlidar-ros2-source))

  <details>
  <summary>9 places cited</summary>

  - file src/demo.cpp, function ToLaserscanMessagePublish
  - ldlidar_driver/src/filter/tofbf.cpp, NearFilter
  - ldlidar_driver/src/dataprocess/lipkg.cpp, AssemblePacket
  - ldlidar_driver/src/dataprocess/lipkg.cpp function SetProductType
  - src/demo.cpp function ToLaserscanMessagePublish, start_scan_time
  - src/demo.cpp function ToLaserscanMessagePublish
  - file src/demo.cpp, function main
  - ldlidar_driver/src/filter/tofbf.cpp function NearFilter
  - src/demo.cpp function main, EnableFilterAlgorithnmProcess

  </details>

- [filters](https://github.com/ros/filters/tree/2.1.0) ([details](../overview/references.md#ros-filters-source)): file include/filters/filter_chain.hpp
- [laser_filters](https://github.com/ros-perception/laser_filters/tree/ros2) ([details](../overview/references.md#ros-laser-filters-source)): file include/laser_filters/range_filter.h at tag 2.0.7, functions configure and update
- [Student project: measurements](https://github.com/rospider/rospider-2nd/blob/main/docs/experiments/2026-11-17-robot-readonly-measurement.md) ([details](../overview/references.md#rospider-2nd-robot-measurements)): line 119

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
