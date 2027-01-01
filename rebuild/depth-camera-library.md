<!--
title: Depth camera library and USB protocol
description: "How to replace the compiled library of the depth camera -- the calls its driver makes, the packets on the USB cable byte by byte, the picture message, the calibration block, and the steps from raw pictures to what the driver publishes."
part: rebuild
status: draft
order: 37
group: The computer and its software base
-->
# Depth camera library and USB protocol

The depth camera library stands between the camera on its USB cable and the camera's driver, the program that publishes the pictures. It finds the camera, sends it commands, receives its pictures and finishes them. Without it no program on the robot gets a color picture or a distance. The camera is bought. The library comes compiled, for 64-bit ARM processors and for 64-bit PCs, so you need to write your own only for another kind of computer, or if you want one that you can read. This page says what it does. Remember one thing: the camera itself computes the distances. What is left for the computer is to take messages apart, correct and clean the depth picture, and lay it over the color picture.

This page rests on the machine code and the header files (the declarations of its calls) of the library `libdeptrum_stream_aurora900`, version 1.1.19, from a public archive. The robot has version 1.1.22 with equal header files. Version 1.1.19 was also run with the examined camera, and gave color, infrared and depth.
**No packet on this page has been sent to a camera.** Confirm the packets with a recording of the robot's USB traffic before you rely on them; [open questions](#open-questions) says how to make one.
Three things stay unknown: whether the camera's messages end with a checksum, the unit of the camera's own times, and what the camera does with some of its settings. Read first: [depth camera](../hardware/depth-camera.md).

HAZARD: Send only the commands listed on this page. The camera also takes commands that write its firmware, its files and its serial number, and nobody knows how to bring back a camera that was written wrongly.

The drawing shows the library's work in the shaded box. If you replace only the library, everything outside the box stays as it is. The two-letter names are messages on the USB cable.

```mermaid
flowchart TB
  settings["Camera driver<br/>hands over its settings"]
  subgraph library [The library]
    send[Sends commands]
    read[Takes messages apart]
    clean["Corrects depth, cuts range,<br/>removes specks, cuts edges"]
    lay[Lays depth over color]
    points[Works out colored points]
  end
  camera["Depth camera<br/>works out distances,<br/>holds the calibration"]
  topics["Camera driver<br/>publishes topics"]
  settings -- "C++ calls" --> send
  send -- "gp, ir, rs, qp" --> camera
  camera -- "calibration;<br/>rr with the pictures" --> read
  read -- "depth" --> clean --> lay --> points
  read -- "color" --> topics
  lay -- "depth" --> topics
  points -- "points" --> topics
```

## How one set of pictures reaches the driver

Follow one set: a color, an infrared and a depth picture that belong together. Before it can come, the library has opened the camera, asked for a picture size with the message `ir`, and read the camera's calibration with the message `gp`.
It has asked for the start with the message `qp`. From then on the camera sends one message named `rr` for each set, without being asked again.

The camera has one USB interface with two channels for large amounts of data, called bulk endpoints: one for each direction. A thread, a part of the library that runs beside the rest, reads the incoming one in pieces of up to 16384 bytes.
It puts the pieces of one message together and takes the message apart into numbered fields. One field is the color picture, one the infrared picture, one the depth picture.

The depth picture shows what the infrared lens sees. The library corrects its distances with numbers that the camera holds. It takes away distances outside the chosen range and small islands of pixels.
Then it moves every depth pixel to the place where the color lens sees the same point, for which it needs the calibration. From depth and color together it works out colored points, and it hands the set to the driver.

This has three consequences:

- A replacement needs no secret of depth computing.
- It does need the camera's own calibration, which only the camera has.
- The time in a picture's header is not the camera's. The library stamps each set with the computer's clock, in whole milliseconds, at the moment when the message has arrived.

How this is known: the machine code of the public library 1.1.19, functions `UvcFrontend::*`, `DeptrumCameraAurora930::*`, `RgbDepthIrSourceAurora900::NextChunk`; not tried.

## What you need

If your computer has a 64-bit ARM processor or is a [64-bit PC](third-party-software.md#build-it-on-a-64-bit-pc), take the [compiled library](third-party-software.md#the-camera-driver), because no packet on this page has been tried. If you write your own, you have two ways:

- **Write your own driver.** It opens the camera with the messages below and publishes the topics listed on [lidar and camera](lidar-and-camera-integration.md#start-the-camera). This is the smaller job. You can skip the next section.
- **Write a library with the original's C++ classes,** so that the original driver links against it. The next section lists the calls that it must answer.

Both ways need the first three things of this table, the second way also the fourth:

| What | Used for | Where it comes from |
|---|---|---|
| libusb 1.0 with its header files | talking to a USB device from an ordinary program | a public library; the original brings its own copy |
| OpenCV | converting the color picture | a public library; the original brings its own copy |
| the device rule for vendor 3251 | lets a normal user open the camera | [device names on the computer](lidar-and-camera-integration.md#device-names-on-the-computer) |
| the driver's source and the library's header files | building the original driver around your library | the [public archive](../overview/references.md#deptrum-aurora-930-ros2-driver-source) |

How this is known: the public archive. The public library 1.1.19 names its own OpenCV as 4.6.0; which libusb 1.0 it holds is not recorded.

## The calls of the original driver

The original driver does not talk to the camera itself. It calls the library, so a library of your own must answer the calls of this section. They belong to two classes of the name space `deptrum::stream`: `DeviceManager`, of which there is one, and `Aurora900`, a kind of `Device`. Every call returns 0 for success.

**Take the exact declarations from the header files** `device.h`, `aurora900_series.h`, `stream.h`, `stream_types.h` and `common_types.h` in the folder `include/deptrum` of the library. Whoever has the driver's source has them too, because they come in the same archive.
Compile your library against these very files, not against a copy with another order. The classes have virtual functions, and a C++ program finds those by their place in the class. This page does not repeat the declarations, because the files are marked "all rights reserved".

The three tables below say what each call must do, in the order of use.

### Find and open the camera

First the driver looks for a camera, opens it and chooses the size of the pictures:

| Call | Given | What must happen |
|---|---|---|
| `DeviceManager::GetInstance` | -- | returns the one manager |
| `RegisterDeviceConnectedCallback` | a function with (flag, device information), and a switch that is on unless given | call the function with flag 1 when a camera appears, 2 when it goes. With the switch on, also close a camera that goes and start it again when it is back. In the original only a program that makes this call gets a [lost camera](lidar-and-camera-camera-driver.md#when-the-camera-drops-off-usb) back by itself |
| `GetDeviceList` | -- | fills a list of the cameras found, with vendor, product, serial number and USB path. Right after a camera was plugged in the list can [still be empty](lidar-and-camera-camera-driver.md#when-the-camera-drops-off-usb) (inferred) |
| `CreateDevice`, or `CreateDeviceByUsbPort` | one entry, or a USB path | makes the object, sends nothing |
| `DeviceManager::EnableLogging` | file name, on | from now on write a log |
| `Open` | -- | opens the USB device |
| `GetSupportedFrameMode` | -- | fills the list of three sizes: see [picture sizes](#picture-sizes-and-rate) |
| `SetMode` | infrared size, color size, none | sends the sizes, reads the calibration |

### Hand over the settings

Then the driver passes on its parameters. The call `Upgrade` stands among them and is the dangerous one, because it writes firmware into the camera ([hazard](../hardware/depth-camera.md#settings)).

| Call | Given | What must happen |
|---|---|---|
| `Upgrade` | file name | only if the driver's `update_file_path` is set: **writes firmware**; leave it out and return an error |
| `EnableDepthIrMirroring` | on or off | whether the pictures are mirrored left to right. The driver has no parameter for it and never sets the value that it hands over (its source); take it as off |
| `SwitchAutoExposure`, `SetExposure` | off; the infrared camera and a value of 1 to 31. With the driver's `exposure_enable` false: on, and no `SetExposure` | [settings](#settings) |
| `SetGain`, `GetGain` | the infrared camera and a value of 10 to 159 | [settings](#settings) |
| `GetDeviceName` | -- | must return exactly `Aurora930`; otherwise the driver leaves out the next six calls |
| `SetRemoveFilterSize` | number of pixels | size of the islands that are removed |
| `DepthCorrection`, `SwitchAlignedMode` | on or off | [from message to picture](#from-message-to-picture) |
| `FilterOutRangeDepthMap` | nearest and farthest distance in mm | the same |
| `SetLaserDriver` | 1, 2 or 3 | the pattern projector: automatic, indoor, outdoor |
| `SetHeartbeat` | off as shipped | nothing to do; the original also tells the camera, by a message `hp` |
| `SetIrFps` | 5, 10, 12 or 15 | sends the sizes again with this rate; any other value is an error, and the driver then ends |

The six calls that depend on the name are those from `SetRemoveFilterSize` to `SetHeartbeat`. With another name your library never learns what the driver's parameters say about cleaning, correction, alignment, range and projector.

### Take the pictures

Last the driver reads what it needs to know about the camera, starts the stream and asks for one set after the other:

| Call | Given | What must happen |
|---|---|---|
| `GetDeviceInfo` | -- | versions, serial number and name, for the log |
| `GetCameraParameters` | -- | calibration of both lenses and of their places to each other, for the size chosen |
| `CreateStream` | list of kinds: `kRgbdIr` and `kRgbdPointCloud` as shipped | makes a stream object |
| `Stream::Start` | -- | the pictures begin |
| `Stream::GetFrames` | longest wait, 2000 ms | hands out one set: a list of frames |
| `Stream::Stop`, `DestroyStream`, `Close` | -- | the end |

`GetFrames` returns hexadecimal 42005 when nothing came in time and 2100C when the camera is not open. The driver knows these two and goes on after each, after 2100C with a pause of 2 seconds. **A short loss on USB gave neither of them.** In both losses seen with the original, `GetFrames` returned 22010, which the header files call a timeout of the camera. The driver prints such a code in decimal, as `Get frames error,139280`, and asks again at once. So let a program of your own take every code but 0 as "no set this time", and not wait for 2100C alone. **Nor is 22010 a sign that the camera is lost.** A program that waited only 0.2 seconds at a time got it at one start of nine and beside four busy programs, and the camera was well each time. So ask again, and act only when no set has come for some seconds. How to get a lost camera back is told with the [driver](lidar-and-camera-camera-driver.md#when-the-camera-drops-off-usb). The header files name two more codes that may mean only "not yet": 22002, data not ready, and 22102, no color picture that matches. Neither was seen.

A frame is one picture or one list of points. It has these members: number, size in bytes, columns, rows, bits per pixel, temperature, kind, attributes, format, time in ms, data. The driver looks for five kinds:

| Kind | Number | Data that the driver expects |
|---|---|---|
| color | 1 | BGR: blue, green and red, 3 bytes a pixel; or NV12, which it knows by the size rows x 1.5 x columns |
| infrared | 2 | 1 byte a pixel |
| depth | 3 | 2 bytes a pixel, low byte first, mm |
| points | 5 | layout not described here; as shipped the driver publishes colored points |
| colored points | 6 | for each pixel: x, y, z as 32-bit floating point in mm, then red, green, blue and one unused byte, 16 bytes in all; z = 0 for no point |

NV12 is the form in which the camera sends its color picture: the brightness of all pixels first, then the color with half as many bytes.

How this is known: the driver's public source and the library's public header files; the return values from the same source, 22010 from the [driver's output of 2026-12-28](../evidence/2026-12-28-camera-lost-on-usb/README.md) and, with version 1.1.19 under [another system than the maker's](../overview/as-examined.md#readings-under-another-system), from [readings of 2026-12-30](../evidence/2026-12-30-camera-rates/README.md). That the recovery hangs on the call was read in the machine code of `DeviceManagerImpl`, version 1.1.19: its switch is off until `RegisterDeviceConnectedCallback` is called.

## Opening the USB device

From here on the page describes the other side, the cable. Everything on it goes through one USB device, which you open in four steps:

1. Find the device with vendor `3251` and product `1930` (hexadecimal). Open it.
2. If the kernel has a driver on interface 0, detach it. Claim interface 0.
3. Read the active set-up of the device. Of the endpoints of interface 0 take the bulk endpoint with direction "in" for reading and the one with direction "out" for writing. On the examined camera these are hexadecimal 81 and 02, as the library wrote into its log.
4. Start one thread that reads all the time, because the camera sends its pictures without being asked.

The original keeps to these limits:

| Transfer | Most bytes at a time | Longest wait |
|---|---|---|
| writing | 1,024,000 bytes | 1000 ms |
| reading | 16384 bytes | 500 ms |

A read that ends without data is normal; read again. If either direction reports that it has stopped (in USB terms a stall), clear the stall and go on.

How this is known: machine code of `CustomUsbDevice::Open`, `Read`, `Write` and `UvcFrontend::Send`; vendor, product and the two endpoints measured, the endpoints on 2026-12-28.

## Packets

What goes through the two endpoints are packets, and one message in either direction is one packet. The drawing shows a whole one: the command `ir`, which asks for pictures of 640 x 400, 15 sets a second.

![The command that asks for a picture size as a row of 23 bytes: head, body with three fields, checksum](../images/depth-camera-library/ir-packet-bytes.svg)

Read it from the left. `55` starts every packet. The body is 13 bytes long, so the length is `0D 00 00`: numbers of more than one byte have their low byte first. The check byte `F2` lets a reader recognize a head, because `0D` and `F2` add up to `FF`.
In the body stand the name `ir`, the sequence number 2 and the number of fields, 3. Each field here is one byte that names it and one byte of value: size code 0 for infrared, size code 0 for color, and `0F`, which is 15. The last four bytes are the checksum of the body.

### Layout of a packet

Every packet has this frame:

| Bytes | Content |
|---|---|
| 0 | 55 |
| 1 to 3 | n, the length of the body |
| 4 | 00 |
| 5 | check: the lowest byte of NOT (byte 1 + byte 2 + byte 3), so that bytes 1 to 5 add up to FF in the lowest byte |
| 6 .. 6+n-1 | body |
| the next 4 | checksum of the body, low byte first, not counted in n |

The body says which message it is and carries its fields:

| Bytes of the body | Content |
|---|---|
| 0, 1 | name of the message, two letters in ASCII |
| 2 to 5 | sequence number; the original gives its first command 0, and each further command the next one |
| 6 | number of fields |
| 7 on | the fields, one after the other |

Each field begins with one byte. Its lowest six bits are the number of the field, so numbers go from 0 to 63. Its two highest bits are the type, which says how much follows:

| Type | What follows |
|---|---|
| 0 | 1 byte |
| 1 | 2 bytes |
| 2 | 4 bytes |
| 3 | 3 bytes of length, then that many bytes of data or text |

The checksum is a CRC-32 with the polynomial 04C11DB7, start value FFFFFFFF, bits taken from the highest down, and the result inverted. This form is known as CRC-32/BZIP2; the text `123456789` gives FC891918.

### Receiving

The library computes the checksum for what it sends, but **it does not check it in what it receives.** So it is not known whether the camera sends one, nor whether the camera's length n counts it. A careful reader takes n bytes as the body, and at the next packet skips bytes until a head with a good check byte comes.

The original's receiver works like this:

1. Read a piece.
2. If its first byte is 55, bytes 1 to 5 add up to FF, and n is not above 15,728,640, take n. Otherwise throw the piece away and read again.
3. Go on reading until n bytes of the body are there.
4. Hand the body on.

The camera seems to send the head of a large message as a piece of six bytes of its own (inferred from a special case in the reader).

### Answers

The camera answers a command with a message of the same sequence number. To a command that only sets something, the answer is named `ak` (yes) or `nk` (no). An `nk` holds a code of 1 or 2 bytes in field 0 and a text in field 1; the original takes an `nk` with the code 0 for a yes. To a question, the answer is a message with the fields asked for. If no answer comes in 3 seconds, 2 for `ir`, the command has failed.

How this is known: machine code of `UvcFrontend::CreateSendMsg`, `CheckFrameHead`, `LoadToEnd`, `BuildMessageTask` and `CommandTask::WaitAck`; the table of the checksum compared with the polynomial. The packet in the drawing was computed for this page.

## Commands that the driver needs

With these packets you talk to the camera. A few messages are enough to read the versions and the calibration, choose a size, set the exposure, and start and stop the pictures:

| Name | Fields sent | Answer | Purpose |
|---|---|---|---|
| `gi` | none | texts in the fields 0, 1, 2, 8, 9, 11, 13 and 14 | 0 is the serial number, 1 the version of the firmware; the others are further versions, not told apart |
| `ir` | 0: infrared size, 1: color size, 2: pictures a second; all of type 0 | yes or no | [sizes and rate](#picture-sizes-and-rate) |
| `gp` | none | 0: text; 1 to 5: data | calibration; [field 4](#calibration) holds the lenses, field 5 the correction of depth |
| `rs` | 10: empty text, then one setting | yes or no | exposure, gain, noise |
| `rm`, `dm` | 0: value, type 0 | yes or no | mode of the color camera's exposure; projector |
| `sp` | none | yes or no | stop the pictures |
| `qp` | 1: infrared and depth, 2: color, 0: test mode; all of type 0, in this order | yes or no | start the pictures |

Send them in this order for a working start:

1. `gi`, to read the versions.
2. `ir`, to choose the size. The original puts the rate 10 in here, whatever rate the driver wants.
3. `gp`, to read the calibration.
4. The [settings](#settings).
5. `ir` again, with the rate that you want, 15 as shipped.
6. `sp`, because a camera left running by a crashed program would otherwise go on with old settings.
7. `qp` with 1, 1, 0. The pictures begin.

At the end send `sp`, then release the interface.

### Picture sizes and rate

The driver's parameter `resolution_mode_index` chooses the row of this table. The third column is what you put into `ir`, the same code for infrared and color. The last column holds the numbers by which the C++ calls name the sizes.

| Index | Size, both pictures | Code in `ir` | `FrameMode` infrared, color |
|---|---|---|---|
| 0 | 320 x 200 | 2 | 13, 31 |
| 1 | 480 x 300 | 1 | 17, 32 |
| 2 (the robot's) | 640 x 400 | 0 | 20, 33 |

Mind that index and code run in opposite directions. The rate must be 5, 10, 12 or 15. Ask for it, because the original's first `ir` says 10: a program that set no rate got 10.0 to 10.1 sets a second, and one that asked for 15 got up to 14.7.

### Settings

Each of the following settings is one message `rs` with two fields: the empty text as number 10, and the value.

| Setting | Field | Type | Values |
|---|---|---|---|
| automatic exposure of the infrared lens | 7 | 0 | 1 on, 0 off |
| exposure of the infrared lens | 2 | 1 | 1 to 31, in steps of 0.1 ms |
| gain of the infrared lens | 0 | 1 | 10 to 159 |
| size of the islands to remove | 31 | 2 | 30 to 400 |

Two settings need another message. Switching the automatic exposure off takes `rs` with field 7 = 0 and then `rm` with field 0 = 0 for the color lens. The projector is set by `dm` with field 0 = 1 (automatic), 2 (indoor) or 3 (outdoor).

HAZARD: The projector is an infrared laser. Do not change its current, and do not look into it from close by.

The remaining calls of the driver send nothing. Mirroring, correction, alignment and range are done by the library itself, as [from message to picture](#from-message-to-picture) says.

### Messages to leave out at first

When it opens the camera, before `gi`, the original also sends the two messages of this table. They are given so that you can recognize them in a recording:

| Name | Fields sent | Answer | Purpose |
|---|---|---|---|
| `MT` | 0 and 1, type 2: low and high half of the seconds since 1970, plus 28800 | not waited for | sets the camera's clock, always to Chinese time |
| `cw` | 1: the text `enable_dt_face_kit`; 2: the text `1` | yes or no | writes a named setting of the camera |

After them it sends the question `DB`. The answer holds counts of crashes and restarts, which the original only logs. On the examined robot the log showed them [in one line](lidar-and-camera-camera-driver.md#the-counters-of-the-camera).

Leave out all three at first, `cw` above all: it changes a setting inside the camera, and whether it stays there is not known. Whether the pictures come without them is not known either; the original goes on when `cw` fails (inferred).

How this is known: machine code of `SetCameraMode`, `SetOptionValue`, `StartStream`, `StopStream` and of the calls in `Aurora900Impl`; the meaning of the values from the library's header files and guide; the numbers of the sizes and the rates [measured with version 1.1.19](../evidence/2026-12-29-camera-public-library/README.md) on 2026-12-29 and [2026-12-30](../evidence/2026-12-30-camera-rates/README.md), under another system than the maker's.

## The picture message `rr`

After `qp` the camera sends one message `rr` for each set of pictures. A replacement needs these fields of it:

| Field | Type | Content |
|---|---|---|
| 20 | 3 | color picture, NV12: columns x rows bytes of brightness, then half as many of color |
| 21 | 3 | infrared picture, 1 byte a pixel |
| 22 | 3 | depth picture, 2 bytes a pixel, in **sixteenths of a millimeter**, 0 for no reading |
| 27 and 30 | 2 | the camera's time of the color picture: low half, high half |
| 28 and 31 | 2 | the same for the infrared picture |
| 60 and 61 | 2 | the same, most likely for the depth picture |
| 33 | 1 | a temperature |

**Judge a set by the lengths of its pictures,** and test them against the size you chose before you use a picture. At 640 x 400 the three pictures have 384000, 256000 and 512000 bytes, and at 320 x 200 they have 96000, 64000 and 128000. The library hands them out in these sizes (measured).

**Do not look for an error code.** The original asks each message for a field 99 with an error code. But it has cut the number to six bits before, so it can never find one: the byte that would carry 99 is field 35 of type 1. Whether the camera ever sends that is not known.

**For now, take the time from the computer.** The unit of the camera's times is not known, and the original does not use them. It gives every set the time of the computer's clock, in ms, at the moment of taking the message apart.

**Skip any field you do not know.** Further fields hold a picture that the driver does not use (23), exposure data as text (25 and 26), data on faces, and test pictures (51, 52). Messages named `pe` report events and may be dropped.

How this is known: machine code of `FramePreProcess` and `Frame930Process`, and of `NextChunk`, which says what each field becomes.

## Calibration

The pictures alone do not say where a depth pixel lies in the color picture. For that you need the values of the two lenses and their places to each other, which only the camera has. They come in the answer to `gp`: field 4 holds the lenses, field 5 the correction of depth.

### The lenses

Field 4 is a block of 216 bytes, low byte first, matrices row by row. The four numbers at the offsets 0 to 12 are whole numbers of 32 bits, and all others are 32-bit floating point. In the block `fx` and `fy` are the focal lengths of a lens in pixels, and `cx` and `cy` the column and row of its center.

| Offset | Content |
|---|---|
| 0, 4 | columns and rows for which the infrared values hold: `Wi`, `Hi` |
| 8, 12 | columns and rows for which the color values hold: `Wc`, `Hc` |
| 16 | a scale; skip it, because the library uses it only in a way to work out points that the driver never asks for |
| 20 | matrix of the infrared lens, 9 numbers: fx 0 cx, 0 fy cy, 0 0 1 |
| 56 | its distortion: k1, k2, p1, p2, k3 |
| 76 | matrix of the color lens, 9 numbers |
| 112 | its distortion, 5 numbers |
| 132 | a turn `Ra`, 9 numbers |
| 168 | a turn `Rb`, 9 numbers |
| 204 | the shift `T`, 3 numbers, in mm |

Refuse a block of another length (one of 100 bytes belongs to a sister model).

These values hold for the full pictures of the lenses, not for the smaller ones that the camera sends. For a picture of W x H, one of the three sizes, the original works out:

- **Infrared:** with `s = W / Wi`, multiply fx, fy, cx and cy by `s`.
- **Color:** the camera cuts its color picture before it makes it smaller: 204 columns at the left, 180 at the right, 82 rows at the top and 38 at the bottom. With `f = s / 1.2`: `fx' = fx * f`, `fy' = fy * f`, `cx' = (cx - 204) * f`, `cy' = (cy - 82) * f`.
- **From infrared to color:** the turn is `R = Ra * Rb`, the shift is `T`.

For 640 x 400 and `Wi` = 1280 this gives f = 1 / 2.4. The cuts fit a full color picture of 1920 x 1080: what is left, 1536 x 960, is exactly 2.4 times 640 x 400. The distortion numbers do not change with the size.

### The numbers for the correction

Field 5 holds the numbers for the [correction of depth](#the-correction-of-depth), which is on as shipped. The library uses its first 48 bytes:

| Offset | Type | Content |
|---|---|---|
| 0, 4 | 32-bit floating point | `a`, `b` |
| 8, 12, 16 | 32-bit floating point | `w1`, `w2`, `w3`, a small turn |
| 20 | 4 bytes | not used |
| 24, 32, 40 | 64-bit floating point | `p`, `q`, `r` |

How this is known: machine code of `LightMagicImpl::Initialize`, `SetIrDepthDPI`, `ComputeIrToRgbRemapper` and `GetCameraParameters`; the names of the parts from the texts of the same library. The numbers `Wi`, `Wc` and `Hc` for this camera are inferred. Not compared with a real block.

## From message to picture

With the message taken apart and the calibration read, the computer finishes each set. As shipped, all of the following steps are on, and they run in this order. The depth stays in sixteenths of a millimeter until step 7.

1. **Color.** Convert NV12 to BGR with OpenCV's `cvtColor` and `COLOR_YUV2BGR_NV12`. Without mirroring the library hands the NV12 picture on as it came and the driver converts it. With mirroring the library does it, with the same code, and flips the picture.
2. **Correction** (`depth_correction`). Bend the distances by the camera's own numbers; see [below](#the-correction-of-depth).
3. **Range.** Set depths below the nearest or above the farthest distance to 0: 150 and 4000 mm as shipped. Compare in sixteenths, so with 2400 and 64000. Both limits themselves are kept.
4. **Specks.** Remove small islands of pixels, noise size 110 as shipped; see [below](#the-removal-of-specks).
5. **Edges.** Set the 15 outermost rows and columns on all four sides to 0. At 640 x 400 rows 15 to 384 and columns 15 to 624 remain, counted from 0. No parameter of the driver changes this. Alignment is off in the library until a program asks for it, and only without alignment does the finished picture show these even strips.
6. **Alignment** (`align_mode`). Move depth and infrared to where the color lens sees the same thing; see [below](#the-alignment-with-the-color-picture).
7. **Range** once more, then millimeters: add 8, divide by 16, drop the rest.
8. **Points.** With alignment on, take the values of the color lens: `x = (u - cxc) / fxc * Z`, `y = (v - cyc) / fyc * Z`, `z = Z`, in mm, and the color of the same pixel. Here u is the column, v the row and Z the depth of the pixel; the c at the end of a lens value stands for color.

**Steps 2 to 4 run in this place only at 640 x 400 with `ir_fps` 15,** the shipped setting. At any other size or rate the library cuts the edges (step 5), aligns (step 6), corrects with the lens values of the **color** lens, because the picture is now seen from there, and then does step 7. So it cuts the range only once and removes no specks. How the camera itself prepares the picture then is not known.

How this is known: machine code of version 1.1.19, functions `RgbDepthIrSourceAurora900::NextChunk`, `DepthFittingAurora930::Process` and, in `LightMagicImpl`, `RemapRgbDepthInternal`, `ValidDepthSet`, `FilterOutBorderDepthMap`, `CvtDepthScale16ToOne` and `GenerateXyzRgbPointCloudFromAlignImage`. The recordings of 2026-12-28, made with version 1.1.22, fit: in 3260 depth pictures the empty strips are where a cut of 15 pixels lands after the move, and 39 percent of the pixels equal their right neighbor. Step 8 agrees with [measured messages](lidar-and-camera-integration.md#turn-a-depth-pixel-into-a-point). Step 5 was also measured: in [one picture taken with version 1.1.19](../evidence/2026-12-29-camera-public-library/README.md) on 2026-12-29 without alignment, exactly 15 rows and columns were empty on every side. That alignment is off until asked for is inferred from the even strips of that picture.

### The correction of depth

Step 2 bends the distances by a few numbers that belong to the single camera, those of [field 5](#the-numbers-for-the-correction). First make whole millimeters of the raw depth: add 8, divide by 16, drop the rest. With `Z` this depth (0 stays 0), `X = (u - cx) / fx * Z` and `Y = (v - cy) / fy * Z`, work out:

```
S  = matrix of the turn about the axis (w1, w2, w3) * 0.35, by the length of that vector in radians (Rodrigues)
c  = S[row 3, column 1] / 0.35        d = S[row 3, column 2] / 0.35
Z1 = Z + (1 - a * X) * (c * X + d * Y) * (a * Z + b)
new depth = p * Z1 * Z1 + q * Z1 + r
```

Rodrigues' formula turns an axis and an angle into a matrix. Round the result to the nearest sixteenth of a millimeter. A result below 0 becomes 0, and so does one of 65535 sixteenths or more, which would not fit into the picture. The lens values are those of the lens from which the picture is seen: in step 2 the infrared lens.

If `a`, `b`, `p`, `q` and `r` are all closer to zero than 0.00000001, leave the depth as it is. A camera without a correction would have `q` = 1 and the others 0.

How this is known: machine code of `LightMagicImpl::Initialize`, `LightMagicImpl::DepthCorrection` and `NfsDepthCorrection`. The numbers of the examined camera have not been read, so how much the correction changes is not known.

### The removal of specks

Step 4 clears small islands of depth pixels. The library works on a picture of half the size, made of every second pixel of every second row, with one step for 8 mm and everything beyond 2040 mm alike. It goes through three stages:

1. **Outlines.** Every island is judged by its outer outline, reduced to its corner points as OpenCV's `findContours` does with `CHAIN_APPROX_SIMPLE`. An island with up to 29 points is removed. One with 30 to 150 points is removed if the mean brightness of the infrared picture at these points is less than `m + 3`, where `m` is the brightest value in the ten top rows of the infrared picture; if `m` is above 119 this second test is left out.
2. **Regions.** The rest is split into regions. A half-size pixel belongs to the region of its upper, lower, left or right neighbor if the two differ by less than 3 steps, 24 mm. A region of up to 30 half-size pixels is removed. One below the noise size, which the library keeps between 30 and 400, is looked at again: take the first pixel of another region in the square of 10 pixels around its starting pixel. If at least half of the region differs from that pixel by more than 3 steps, the region is removed. If no other region is that near, it stays.
3. **Back to full size.** Every half-size pixel that is now empty clears its four pixels in the full picture.

A copy may use OpenCV's `filterSpeckles` instead (proposal). That function takes signed 16-bit numbers, and 4000 mm in sixteenths is too large for them. So give it a copy of the picture in whole millimeters, with the new value 0, the size 440 (four full pixels for each half-size pixel) and the difference 24. Then set to 0, in the picture of sixteenths, every pixel that has become 0 in the copy. It will not remove exactly the same pixels.

The noise size also goes to the camera, as [field 31](#settings), and what the camera does with it is not known.

How this is known: machine code of version 1.1.19, `DepthPostProcess::RemoveDepthNoisePixel`, `RemoveIsolatePixel`, `LableRegionGrow`, `SingelPixelGrow`, `CheckConnectivity` and `RemoveOutlierByDownsampleMask`. The robot's version 1.1.22 has by its release notes a correction for the depth of small objects, so its limits may differ.

### The alignment with the color picture

Step 6 is why a program can look up the distance of a color pixel at the same place. It works from the [lens values for the chosen size](#the-lenses); an i at the end of a name stands for infrared, a c for color.

For each infrared pixel (u, v) with depth Z in mm:

1. Work out the point in space: `p = Z * ((u - cxi) / fxi, (v - cyi) / fyi, 1)`.
2. Move it to the color lens: `q = R * p + T`.
3. The new place in the picture is `(x, y) = (fxc * qx / qz + cxc, fyc * qy / qz + cyc)`, and the new depth is `qz`. Lens distortion is not used.
4. Skip the pixel unless `1 < x < W - 2` and `1 < y < H - 2`.
5. Turn `qz` into sixteenths of a millimeter and **drop the rest,** without rounding. If you round instead, about 6 of 100 pixels of the finished picture are 1 mm too far.
6. Write this depth into **four** pixels: columns `floor(x)` and `floor(x) + 1` in the rows `floor(y)` and `floor(y) + 1`. This closes most gaps between moved pixels. If a pixel has a depth already, keep the nearer.

The infrared picture is moved too, but its edges are not cut and it is not moved pixel by pixel. The whole picture gets one shift sideways, `Tx * fxc / Zm` in whole pixels, on top of a fixed turn, with interpolation between pixels. `Zm` is the mean depth in mm of the middle tenth of the rows and columns, from 45 to 55 percent, or 400 if fewer than 300 pixels there have a depth. So in the infrared picture only things near the depth `Zm` lie over the color picture.

How this is known: the machine code named above for all eight steps. The limits, the rounding and the cut were read in the [build of the same version for PCs](../overview/references.md#deptrum-aurora-930-driver-x86-64); the share of 6 in 100 was computed with an invented picture.

## Check your copy

Test the packets first, because that needs no camera. These six were computed from the rules above with the sequence numbers 1 to 6; they are not recordings. Your writer must give the same bytes:

| Message | Bytes, hexadecimal |
|---|---|
| `gi`, number 1 | 55 07 00 00 00 F8 67 69 01 00 00 00 00 E1 A3 90 F9 |
| `ir`, number 2: 640 x 400 twice, 15 a second | 55 0D 00 00 00 F2 69 72 02 00 00 00 03 00 00 01 00 02 0F 1B 66 CF 5C |
| `gp`, number 3 | 55 07 00 00 00 F8 67 70 03 00 00 00 00 74 C0 A3 1F |
| `rs`, number 4: infrared exposure 10 | 55 0E 00 00 00 F1 72 73 04 00 00 00 02 CA 00 00 00 42 0A 00 6A 35 B1 FE |
| `sp`, number 5 | 55 07 00 00 00 F8 73 70 05 00 00 00 00 D2 C6 A3 72 |
| `qp`, number 6: all pictures | 55 0D 00 00 00 F2 71 70 06 00 00 00 03 01 01 02 01 00 00 AF EE 4A FE |

Test the correction of depth next, with invented numbers: `a` = 0.00001, `b` = 0.2, `w1`, `w2`, `w3` = 0.1, -0.2, 0.05, `p` = 0.000001, `q` = 1.001, `r` = -0.4, both focal lengths 445, `cx` = 318, `cy` = 201. A raw value of 16008 at column 500, row 300 must become 16391. If you get 16374 or 16383, the whole millimeters are made in another way.

Then test the alignment, again with invented numbers: the same lens values for infrared, for color both focal lengths 452, `cxc` = 322, `cyc` = 203, no turn, and the shift -10, 0, 0.6 mm. One raw value of 16014 at column 500, row 300, all others 0, must give 16023 in the columns 502 and 503 of the rows 303 and 304, and 1001 mm at the end. A copy that rounds gives 16024 and 1002 mm. In the range step 2400 and 64000 must stay, while 2399 and 64001 become 0.

Then connect a camera and go down this table. Nobody has done these tests with a copy yet. The fourth decides whether this page has the unit of depth right.

| Do | Expect |
|---|---|
| send `gi` | texts, among them `2.0.8` if the camera is like the examined one |
| send `gp` | field 4 with 216 bytes; the turn close to a unit matrix; the shift about -10 mm in x and below 1 mm in y and z |
| send `ir`, `sp`, `qp`, wait | 11 to 15 messages `rr` a second, with 384000, 256000 and 512000 bytes in the fields 20, 21 and 22 |
| hold a flat wall 1 m in front of the camera | raw values near 16000 in the middle of field 22, within a few hundred; about 1000 after the division by 16. If the raw values are near 1000, this page is wrong about the unit |
| look for a distance near the edges of the finished picture | none within some pixels, more at one edge than at the other, because the cut of 15 pixels moves with the alignment. On the examined camera the empty strips were 0 to 1 at the top, 29 at the bottom, 6 at the left and 24 at the right |
| work out `cxc` and `cyc` at 640 x 400 | near the middle of the picture, 320 and 200; without the cuts of 204 and 82 they would be far off |

How this is known: the packets and the invented examples computed for this page; the camera's version, shift and rate measured with the original on 2026-12-28.

## What a rebuild should not copy

Two habits of the original are worth leaving behind:

- **The stamp of the computer's clock at arrival.** The camera's own times, once their unit is known, are better for a robot that moves.
- **A log without a limit of its size.** The original's log file [grows until you empty it](lidar-and-camera-integration.md#what-the-camera-driver-does).

## What it must copy to stay compatible

Whichever of the two ways you chose, keep these points:

- The depth picture laid over the color picture, 0 for no reading, distances in mm, because the maker's programs take a pixel of the color picture and look up its distance at the same place.
- The three sizes and four rates, and the end of the program on a wrong rate.

**Next:** [lidar and camera](lidar-and-camera-integration.md), for the topics that the driver makes of this, or [helper scripts](helper-scripts.md), the last piece of the software base.

## Open questions

One recording settles most of this page: which bytes the original sends, what the camera answers, and whether its messages end with a checksum. Until somebody makes it, every packet here is read from machine code and not tested.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Packets:** record the USB traffic of the original from the start of the camera program until ten sets of pictures have come, on the computer with the kernel's `usbmon` and `tcpdump -i usbmon1 -w camera.pcap`, robot standing, nothing else started. It needs administrator rights and only listens. Compare the first packets with the tables. Keep the file private: it holds the serial number and pictures of the room.
- TODO(robot-on): **Commands that the driver needs:** from the same recording, whether `MT`, `cw` and `DB` go out before `gi` as described, whether the camera answers `cw` with yes, and whether pictures come when a program of your own leaves the three out.
- TODO(robot-on): **The picture message:** from the same recording, the unit of the times in the fields 27, 28, 30, 31, 60 and 61, by comparing two messages.
- TODO(robot-on): **Calibration:** compare the block with the two `camera_info` topics at 640 x 400; they must agree through the formulas.
- TODO(robot-on): **From message to picture:** record one raw set and the published pictures of the same scene, to confirm the unit of field 22, the correction with the numbers of field 5, and the removal of specks.
- TODO(ask-maker): **What you need:** whether Deptrum gives out the protocol, or library 1.1.22, or a library for processors other than 64-bit ARM and x86-64.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-ros2-driver-source))
- [Aurora 930 driver for PCs](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-x86_64-0.2.10-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-driver-x86-64))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
