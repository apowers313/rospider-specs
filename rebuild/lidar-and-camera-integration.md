<!--
title: Lidar and depth camera integration
description: "Which lidar and camera to buy, how to fit, wire and start them -- hole patterns, bracket, cables, drivers, launch files, the true geometry of the depth picture, tests with expected results."
part: rebuild
status: draft
order: 14
group: Hardware
-->
# Lidar and depth camera integration

The lidar and the depth camera let the robot see. The [lidar](../hardware/lidar.md) measures distances all around the body, for mapping, navigation and the lidar modes. The [camera](../hardware/depth-camera.md) on the arm sends pictures and distances to every program that looks for a color, a hand or an object. You buy both devices and take their manufacturers' drivers as they are. You make what joins them to the robot: a bracket, the lidar's cable, two rules for device names and four short launch files, which start the drivers with their settings. Remember one thing: the depth picture has the geometry of the *color* lens, although the topic beside it publishes the values of the infrared lens.

This page rests on the maker's launch files and robot model, the source of both drivers, the data sheets and recordings of the examined robot. Nobody has built these parts from it, and neither device was taken off the robot. Three things it cannot settle: in which housing the lidar's model comes, which plugs sit at three of the cable ends, and which threads are in the housings.

The drawing shows the way of the data from each device to the programs that use it. Thick lines are cables. The two frames show what each of the two launch files that you call starts.

```mermaid
flowchart TB
  lidar["Lidar, on the body"] == "lidar cable" ==> exp["Expansion board,<br/>computer's header pin 10"]
  cam["Depth camera, on its bracket"] == "USB cable" ==> usb["Computer's USB socket,<br/>upper left"]
  exp --> tty["/dev/lidar,<br/>a name for /dev/ttyTHS1"]
  tty --> lf
  subgraph lf ["lidar.launch.py"]
    ld["Lidar driver<br/>/LD19"] -- "/scan_raw" --> filt["Range filter<br/>/scan_to_scan_filter_chain"]
  end
  usb --> aur
  subgraph cf ["depth_camera.launch.py"]
    aur["Camera driver<br/>/aurora/aurora"]
    tf["Two senders<br/>of fixed frames"]
  end
  filt -- "/scan" --> users["Mapping,<br/>lidar modes"]
  aur -- "/depth_cam/..." --> vis["Vision programs"]
  tf -- "/tf_static" --> vis
```

## How a scan and a picture reach a program

The lidar's head turns ten times a second. Without being asked, it sends packets of twelve points over the cable and the [expansion board](../hardware/expansion-board.md) to a serial port of the computer, which a rule names `/dev/lidar`. The lidar driver collects packets until the angle passes the front of the lidar. Then it cleans the finished turn, reverses its clockwise order and publishes it on the topic (a named stream of ROS 2 messages) `/scan_raw`. A second, ready-made program, the range filter, replaces what is too near or too far and publishes `/scan`.

The camera works out distances inside its own housing. Its driver asks it over USB for color, depth and points that belong together, stamps them with one time and publishes each on a topic of its own. The launch file (the file that starts programs with their settings) renames these topics to `/depth_cam/...`. It also starts two programs that say where the camera's frames are. A frame is a named point with three axes from which positions are measured.

This has two consequences:

- **The lidar's packets matter only if you replace its driver,** because everything after the driver is a standard message.
- **Take the camera's compiled library if you can.** The camera's own USB traffic is known only from the machine code of that library ([depth camera library](depth-camera-library.md)).

How this is known: the source of both drivers and the maker's launch files; the turning rate and the topics were measured.

## What you need

Buy the two devices, take the three programs as they are, and make or buy the bracket and the cables. Full version numbers, checksums and build options of the programs are on [third-party software](third-party-software.md).

| Part or program | Which | Where it comes from |
|---|---|---|
| Lidar | LDROBOT STL-19P or LD06, without ears; see the next section | resellers of LDROBOT |
| Cable of the lidar | make it, [below](#wire-the-lidar) | [wiring harness](wiring-harness.md) |
| Depth camera | Hiwonder "Aurora930 Pro": a Deptrum Aurora 930 module in a housing of 76.5 x 20.7 x 21.8 mm | Hiwonder, with its 550 mm cable |
| Camera bracket | make it, [below](#make-the-camera-bracket) | the maker includes one in the kits with this camera |
| Screws and nuts | four black M3 x 6 and four M3 nuts for camera and bracket; two M2 x 18 with nuts for the lidar (proposal, see [below](#fasten-the-lidar)) | [bill of materials](bill-of-materials.md) |
| Lidar driver | `ldlidar_stl_ros2`, commit bf668a8, 2023-05-08, MIT license | [LDROBOT lidar driver](../overview/references.md#ldrobot-ldlidar-ros2-source) |
| Range filter | Ubuntu package `ros-humble-laser-filters`, 2.0.7 | [laser_filters](../overview/references.md#ros-laser-filters-source) |
| Camera driver | `deptrum-ros-driver-aurora930` 0.2.11 with library 1.1.22 on the examined robot; 0.2.1001 with library 1.1.19 is what you can get | [Aurora 930 driver source](../overview/references.md#deptrum-aurora-930-ros2-driver-source) |

### Which lidar to order

**Order a lidar whose housing has no ears for screws,** if you make the body as the maker drew it, because the four holes of its upper plate (the deck) fit only such a housing. Three models of LDROBOT come into question. All three work with the same driver and the same settings. They differ in how many readings they give and in the housings that their data sheets know:

| | STL-19P | LD19 | LD06 |
|---|---|---|---|
| Readings in a turn at 10 turns a second | 500 | 450 | 450 |
| Housing with ears | 54.00 x 46.29 x 35.0 mm | 54.00 x 46.29 x 34.80 mm | none |
| Housing without ears | not in its data sheet | 38.59 x 38.59 x 33.50 mm | 38.59 x 38.59 x 33.30 mm |
| Laser below the top | 7.8 mm | 7.8 mm | 7.6 mm |
| Current while scanning | 290 mA | see [lidar](../hardware/lidar.md#specified-performance) | 180 mA; 300 mA at the start |

The socket (ZH 1.5 mm, 4 contacts in the same order) and the serial settings are the same for all three: 230400 bit/s, 8N1 (8 data bits, no parity, 1 stop bit).

**The examined robot most likely carries an STL-19P** (inferred). It gives about 5000 readings a second, the figure of that model alone. The blurred model line of its label reads like `STL-19P` too, and the maker's product page names it. The manual and the driver's setting say LD19. Whether its housing has ears cannot be seen. The robot model draws one without, with the wells and the hole square of the LD06.

So choose in this order:

1. Ask the seller for an STL-19P without ears. It gives the readings of the original. No order number for such a version was found.
2. Otherwise take an LD06. It is sold by that name, its body fits the drawn holes, and it gives a tenth fewer readings. Programs that count the readings of each scan, as the maker's do, do not mind.
3. An LD19 without ears does the same as the LD06. Its data sheet gives a height for that version, but no order number.

**A housing with ears does not fit this deck.** Seen from above with the front mark ahead, one ear stands ahead of the turning center, one behind it, and one to the left. In `base_link`, the body's frame, their holes would come to these places:

| Ear | From the turning center (mm) | x, y in `base_link` (mm) | What is there |
|---|---|---|---|
| front | 23.4 ahead, 8.5 to the right | 125.0, -8.3 | nothing: the deck ends at x 120.7 |
| rear | 23.4 behind, 8.5 to the right | 78.2, -8.3 | a post of servo 19, whose hole is 3.7 away |
| left | 23.4 to the left | 101.6, 23.6 | free deck |

How this is known: the part maker's documents ([LD19 data sheet](../overview/references.md#ldrobot-ld19-data-sheet) page 7, [STL-19P data sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) sections 4.1, 4.2, 5.1 and 5.5, [LD06 data sheet](../overview/references.md#ldrobot-ld06-data-sheet) pages 3 to 6). The label from a photograph of the examined robot (2026-12-27, not published yet). The places of the ears are worked out from the outline and the figure of the coordinate system in the STL-19P data sheet; edge and posts from the robot model.

### Which camera to order

With the camera there is no such choice. **Order it from Hiwonder under the name "Aurora930 Pro",** because only the maker's housing fits the bracket. "Aurora 930" names the same electronics: the maker's product reports `Aurora 930` over USB (vendor 3251, product 1930). But Deptrum's bare module measures 61 x 18 x 14.3 mm, 69.2 mm with its steel wings, and the maker's housing around it is larger.

The examined camera has firmware 2.0.8. No other version was tried. There is no need to write one, because the driver only reads the version and prints it.

How this is known: the size of the module from the [Aurora 930 specification](../overview/references.md#deptrum-aurora-930-data-sheet) sections 3 and 4; the camera's identity and firmware were measured.

## Fasten the lidar

The lidar goes on first, with its cable plugged, [while both sides of the deck can be reached](frame-and-legs.md#put-the-frame-together). It stands upright on the deck, low in the front and under the arm, with the arrow on its top pointing forward. The table gives the places in the frame `base_link`: x forward, y to the left, z up, in millimeters.

| Feature | Value |
|---|---|
| Center of the turning head | x 101.6, y 0.2 |
| Plate under it | 1.5 mm thick, from z 33.5 to 35.0 |
| Four holes in the plate, 2.0 mm in diameter | x 87.4 and 115.6, y -14.1 and 14.1: a square of 28.2 mm |
| Free corners of the lidar, front right and rear left, as drawn | on the same square: a well from below, 6 wide and 11.6 deep; then a web 1.2 thick with a hole of 2.5; above it an open bore, 3.9 wide at the web and 3.7 at its mouth, which lies 20.5 above the underside |
| Other two corners | closed from below; the lidar's own housing screws come from above |
| Underside of the lidar, origin of `lidar_frame` | z 35.2; all digits and the tiny turn of the joint `lidar_link_joint` are on [robot description](robot-description.md#body-lidar-and-motion-sensor) |
| Laser plane | 25.7 above the underside, so z about 61, for the LD06 and the LD19 without ears; 27.0 to 27.2 above it, z about 62, for a housing with ears (inferred) |
| Lidar's socket | faces the robot's right side; pin 1 is then the rearmost |

**Only two of the four corners take a screw,** the front right and the rear left one. The other two hold the lidar's own housing screws, so leave those alone. The LD06 data sheet gives nearly the same shape for a free corner: a well 4.8 mm wide and 11.8 mm deep, and at its top a hole of 2.5 mm.

So the screw goes in from above. Its head sinks into the bore and rests on the web, 12.8 mm above the underside. From there the thread runs down through the well into the deck.

The maker's screw is not known. The bore decides what fits: as drawn, a head may be at most 3.6 mm wide. A common M2.5 head has 4.5 mm and stays outside. This way is a proposal, not tried:

1. Measure bore, web and well of your lidar first, because all three figures come from a drawing.
2. Drill the two holes in the deck 2.2 mm wide, so that an M2 screw passes.
3. Put two M2 screws with small heads in from above (a standard M2 socket head, 3.8 mm wide, only if your bore is wider than drawn). Hold each with a nut under the deck. From the web to the lower face of the deck are 14.3 mm, and the nut takes 1.6 mm, so take screws 18 mm long. Do it before the body is closed.

Keep everything that is not leg or arm out of the ring between z 55 and 68, because it would hide a part of the scan. What stands behind the lidar does not matter: the driver leaves out the 120 degrees at the back.

How this is known: worked out from the shapes and joints of the maker's robot model ([Hiwonder's code](../overview/references.md#maker-code), folder `src/simulations/rospider_description`, meshes `base_link` and `lidar_link`, joint `lidar_link_joint`) and from the [LD06 data sheet](../overview/references.md#ldrobot-ld06-data-sheet) page 6. That the four holes and the four corners belong together is inferred: they meet within 0.1 mm. The direction was confirmed on the robot, because in three recorded walks the surroundings moved as they do with angle 0 ahead. The place was not measured.

## Wire the lidar

The lidar needs supply, ground and one data wire from the expansion board. The contacts stand in a different order at each end, so **connect by name, never pin to pin.** A straight cable would put 5 V on a signal contact. The table follows the four contacts of the [lidar's socket](../hardware/lidar.md#connector-and-cable); the names in its last column are those printed on the [expansion board](../hardware/expansion-board.md#lidar-socket).

| Contact of the lidar | Name there | Goes to |
|---|---|---|
| 1 (left end, looking into the socket with the lidar upright) | Tx, its data | header pin 10 of the computer (its receive line), through the expansion board |
| 2 | PWM, speed control | ground |
| 3 | GND | GND |
| 4 | P5V, supply | 5V |

Two points are not settled. Settle both with a meter before you connect anything:

1. **Which contact of the expansion board leads to header pin 10?** The print reads `RX`, seen on another robot's board, but one owner reported a cable that uses the contacts TX, GND and 5V. With all supplies off, measure from header pin 10 to both contacts and use the one that has a connection. The lidar's Tx on the computer's transmit line gives no scans and ties two outputs together.
2. **Where does the lidar's PWM contact go in the maker's cable?** On the examined robot four black wires enter the plug at the expansion board, so the maker's cable probably joins PWM to the contact there that the data does not use (inferred). The data sheets of both models demand ground when the speed is not set from outside. So join contact 2 to contact 3 at the lidar's end: solder a short wire from contact 2 onto the ground wire just behind the plug, because a ZH contact is made for one wire. The lidar then holds 10 turns a second by itself.

The plug at the lidar is a ZH plug, 1.5 mm, 4 contacts. The plug at the board has the same shape on the examined robot, but neither it nor the length was measured. The [wiring harness](wiring-harness.md#parts-for-servo-cables-of-your-own) names the parts to order, and proposes the same plug at both ends and 250 mm (inferred). On an expansion board of your own fit a ZH socket, and the question is gone.

How this is known: the lidar's side from both data sheets ([LD19 development manual](../overview/references.md#ldrobot-ld19-development-manual) section 2, [STL-19P data sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 5.3). The board's side is inferred from a photograph, and the owner's report is [forum topic 244](../overview/references.md#maker-forum-topic-244). Nothing was metered.

## Make the camera bracket

The other device hangs on the arm. A flat plate, 2.0 mm thick, joins the camera's back to `link4`, the limb of the arm behind it, and lies square to the arm. The drawing shows the plate with the camera's holes below and the arm's holes above.

![The camera bracket seen flat: two holes for the camera at the lower edge, two for the arm at the top, a window for the cable and a slot](../images/frame-and-legs/camera-bracket.svg)

Cut it to these sizes. x runs along the camera and y toward the arm's middle; the origin is midway between the two camera holes. All in millimeters.

| Feature | Place and size |
|---|---|
| Lower part, at the camera | from x -28.0 to 27.5 and y -8.3 to 8.3, corners rounded with a radius of about 5 |
| Slopes | from (-21.3, 8.8) to (-12.9, 17.2) and from (20.8, 8.8) to (12.4, 17.2) |
| Upper part, at the arm | from x -12.4 to 11.8, up to y 25.5, corners rounded with a radius of about 4 |
| Two holes for the camera, 3.05 in diameter | (-22.5, 0) and (22.5, 0) |
| Two holes for the arm, 3.0 in diameter | (-8.4, 21.5) and (7.8, 21.5) |
| Slot (`C` in the drawing) | from (-9.4, -4.1) to (8.8, 1.7), ends round |
| Window (`B`), all corners round | lower edge at y 6.7 from x -6.5 to 6.0; widest at y 9.5, from x -9.4 to 8.9; upper edge at y 18.5 from x -5.1 to 4.5 |

**The window must stay,** because the camera's cable comes from behind through it. The camera's socket opens toward the arm just in front of the plate: its mouth is 12.3 mm wide and 5.7 mm high, at y 10.9 and about 12 mm in front of the plate's back. The slot carries nothing in the model, so leave it out if you like.

**Drill the holes 3.2 mm wide** (proposal), because a hole drawn 3.0 mm wide does not let every M3 screw pass. At the arm the fit is tight as well. There `link4` has two short slots, 3.2 mm wide and 3.7 mm long across the arm. They are 16.67 mm apart where the plate has 16.17, so two M3 screws only just pass.

Fasten the camera to the plate with two of the M3 x 6 screws, and the plate to the arm with the other two. **Do not take longer screws for the camera.** In the model its back wall is 2.0 mm thick with a hole of 3.0 mm, and behind it lies a six-sided pocket for an M3 nut, 5.8 mm across and 2.8 mm deep. So a screw of 6 mm goes through 2 mm of plate and 2 mm of wall and holds in 2 mm of nut. One longer than 6.8 mm would leave the nut and may press on what lies behind.

**Have four M3 nuts at hand.** Whether the camera comes with nuts in its two pockets is not known, so look before you mount it. At the arm nothing is drawn that could hold a thread: the slots of `link4` are wider than the screw. So put a loose nut behind each slot (proposal).

The camera's socket faces the side on which the arm lies. When the arm holds the camera level, looking ahead, the socket is at the bottom and the pictures are upright.

### Where the plate puts the camera

You need these figures if you check the camera's place against the robot model. In the frame of `link4` (z along the arm), the model draws the plate between z 44.8 and 46.8, with its camera holes at x -41.7, y 22.5 and -22.5, and its arm holes at x -20.2, y 8.4 and -7.8. The two joints that carry the camera's frame, with all digits, are on [robot description](robot-description.md#camera).

Real parts sit a little differently. The slots of `link4` lie at x -19.7, so the plate that is screwed on sits 0.5 mm nearer to the arm than the model draws it. And the model lets the plate stand 1.7 mm deep in the camera's back, which real parts cannot. So with a plate of 2.0 mm the camera sits 1.7 mm farther forward than its frame `depth_cam_link` says (inferred).

How this is known: read from the shapes `camera_connect_link`, `depth_cam_link` and `link4` and the joints `camera_connect_joint` and `depth_cam_joint` of the maker's robot model ([Hiwonder's code](../overview/references.md#maker-code), folder `src/simulations/rospider_description`). The four screws of M3 x 6 are from the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.2.1.2, whose picture of the cable also shows the way through the window. The material is not known; aluminum sheet will do. No bracket was measured.

## Wire the camera

The camera's cable runs from its small six-way socket through the window and along the arm to the **upper left USB socket** of the computer, seen from outside. The system then sees the camera on USB path `1-2.1`, at 480 Mbit/s. Nothing in the software depends on that socket, because the driver takes the first camera it finds.

**Buy the camera with its cable,** because the family of the camera's plug is not known. The cable is most likely the "data cable, 550 mm" of the packing list. If you must make or repair one, join the contacts as this table says, and mind that D+ comes before D- at the camera:

| Contact of the camera | Signal | Contact of a USB-A plug | Wire color in the data sheet's picture |
|---|---|---|---|
| 1, 2 | VBUS, 5 V | 1 | red |
| 3 | D+ | 3 | green |
| 4 | D- | 2 | white |
| 5, 6 | ground | 4 | black |

Contact 1 is at the left end when you look at the camera's front with the socket at the bottom. The six contacts are drawn 1.25 mm apart in the robot model (inferred). Lead the cable along the arm with enough slack for every pose; the slack has not been measured.

**Put nothing else that draws much into the USB socket below.** The camera asks for a supply that can give 1.5 A, while a pair of the computer's sockets gives 1 A in all. On the examined robot the camera runs from the socket all the same: its stated average is below 1.6 W, about 0.3 A. The peak has not been measured.

How this is known: contacts from the [Aurora 930 specification](../overview/references.md#deptrum-aurora-930-data-sheet) section 5; the USB path measured; contacts of the USB-A plug from the USB standard.

## Device names on the computer

Both devices are now joined to the computer, but their drivers cannot reach them yet. Two rules change that: one gives the lidar's port the name that its driver opens, the other lets a normal user open the camera. They are rules of udev, the part of Linux that names devices. Each stands in a file of its own in `/etc/udev/rules.d`, on the computer and not in the container:

| File | Applies to | Sets |
|---|---|---|
| `lidar.rules` | `SUBSYSTEM=="tty"`, `KERNEL=="ttyTHS1"` | `GROUP="dialout"`, `MODE="0666"`, `SYMLINK+="lidar"` |
| `99-deptrum-libusb.rules` | `SUBSYSTEM=="usb"`, `ATTRS{idVendor}=="3251"` | `MODE:="0666"`, `TAG+="uaccess"`, `TAG+="udev-acl"` |

Each file is one line: what it applies to and what it sets, separated by commas. Any rule with this effect does. The second file comes with the camera driver, in the folder `scripts` of the camera library under `ext`. **Do not take the `lidar.rules` of the maker's public code.** It is another one: it looks for a USB adapter on USB paths `1-2.3.4` and `1-2.1.4` and gives no link here. After a change run `udevadm control --reload-rules` and `udevadm trigger` as administrator, or start the computer again.

Two more things must be right. The port `ttyTHS1` must be free, so keep `nvgetty.service` disabled, as on the examined robot, because it would open a login console on a serial port of the header ([background services](../software/systemd-services.md)). And [the container](../software/container.md), in which the drivers run, must be started with the computer's `/dev`, as the maker's is. It then sees both devices.

How this is known: the installed rules read on the robot on 2026-12-29.

## Start the lidar

With `/dev/lidar` in place, one launch file, `lidar.launch.py`, starts the driver and the range filter. Write it as two files with these names, because other launch files include them by name:

| File in package `peripherals` | Arguments and defaults | Starts |
|---|---|---|
| `launch/lidar.launch.py` | `lidar_frame` = `lidar_frame`, `scan_raw` = `scan_raw`, `scan_topic` = `scan` | the next file, handing on the first two; then the filter |
| `launch/include/ld19.launch.py` | `lidar_frame`, `scan_raw`, same defaults | the driver |

Both read the environment variable `need_compile` first and stop with an error if it is not set. With `True` they take files from the installed package, otherwise from `/home/ubuntu/ros2_ws/src/peripherals`.

The two programs are started as this table says. The driver calls its output `scan`, and the filter calls its input the same, so the launch files rename both to the same name, the value of the argument `scan_raw`. Start them with another value, and driver and filter still find each other:

| | Driver | Filter |
|---|---|---|
| Package, program | `ldlidar_stl_ros2`, `ldlidar_stl_ros2_node` | `laser_filters`, `scan_to_scan_filter_chain` |
| Node name | `LD19` | its own, `scan_to_scan_filter_chain` |
| Renamed topics | `scan` to the value of the argument `scan_raw` | `scan` to the value of the argument `scan_raw`; `scan_filtered` to that of `scan_topic` |
| Settings | the table below | file `config/lidar_filters_config.yaml` |

### Settings of the lidar's driver

The driver gets nine parameters (named values that a program is started with). Write each with its type:

| Parameter of the driver | Value | Type |
|---|---|---|
| `product_name` | `LDLiDAR_LD19` | string |
| `topic_name` | `scan` | string |
| `frame_id` | `lidar_frame`, written fixed; the argument `lidar_frame` is ignored | string |
| `port_name` | `/dev/lidar` | string |
| `port_baudrate` | 230400 | integer |
| `laser_scan_dir` | true | boolean |
| `enable_angle_crop_func` | true | boolean |
| `angle_crop_min`, `angle_crop_max` | 120.0, 240.0 | floating point |

**Leave `LDLiDAR_LD19` for all three models.** The driver accepts only three names, `LDLiDAR_LD06`, `LDLiDAR_LD19` and `LDLiDAR_STL27L`, and ends with an error on any other. The first two do exactly the same: they count with 4500 points a second and [clean the turn](lidar-and-camera-lidar-driver.md#clean-the-turn) by the same rules. The third is for a faster lidar and cleans by other rules. An STL-19P has no name of its own; the examined robot runs it as an LD19.

What the driver does with the bytes, for whoever writes another one or asks why a reading is missing, is on [lidar driver](lidar-and-camera-lidar-driver.md).

### Settings of the range filter

The filter marks what is too near or too far. A distance below 0.2 m becomes minus infinity, one at or above 15.0 m infinity. NaN ("not a number", the driver's mark for no reading) and the intensities stay as they are.

A reading of exactly 200 mm stays, although the program asks for "at or below". It compares the distance in 32-bit floating point with a limit in 64-bit, and 0.2 is a hair larger in 32-bit. Exactly 15 m has no such remainder and is replaced.

The filter hears `/scan_raw` as best effort and publishes `/scan` reliably, with a queue of 1000. It works through waiting messages 200 times a second.

Its file holds, for any node name (`/**`, then `ros__parameters`), one filter under `filter1`: `name` `box_filter`, `type` `laser_filters/LaserScanRangeFilter`, and `params`. Under `params` stand `use_message_range_limits` false, `lower_threshold` 0.2, `upper_threshold` 15.0, `lower_replacement_value` minus infinity and `upper_replacement_value` infinity. In the file the two infinities are written `-.inf` and `.inf`. A sum to check your seven values is under [settings and calibration](settings-and-calibration.md).

The original file also holds three filters behind `#`, which do nothing: `LaserScanAngularBoundsFilter` from -1.6 to 1.6, `LaserScanResizeFilter` to 455 readings with a tolerance of 3, and `LaserScanBoxFilter` around `lidar_link`, x -0.2 to 0.2 and y -0.12 to 0.12.

### Two files that you can do without

`lidar_view.launch.py` starts the robot model, `lidar.launch.py` and the viewer RViz. It fails when `need_compile` is `True`, because it calls a function that it never imports. A file `cspc.launch.py` for another lidar is there too; nothing uses it, and its driver is not on the robot. How the launch files hang together is on [launch tree](launch-tree.md).

How this is known: the maker's code on the examined robot; the public copy does the same. What the filter does was read in its [source](../overview/references.md#ros-laser-filters-source) at version 2.0.7, the names of the models in the driver's. The driver's 30 source files were compared with the public ones: only the port name in a launch file that the robot does not use differs.

## Build the camera driver

The camera needs one step more before you can start it, because its driver must be built. **Take the archive that the maker offers.** The driver's source is open to read but not free to pass on ("all rights reserved"), so do not copy it into your own repository. The library that talks to the camera is compiled, for 64-bit ARM; a second archive holds it for [64-bit PCs](third-party-software.md#build-it-on-a-64-bit-pc). What it does, down to the USB packets, is on [depth camera library](depth-camera-library.md).

The driver needs these ROS packages: `rclcpp`, `std_msgs`, `sensor_msgs`, `geometry_msgs`, `cv_bridge`, `tf2`, `tf2_ros`, `tf2_geometry_msgs`, `angles`, and OpenCV. The packages of Ubuntu 22.04 have the same names with `ros-humble-` in front and `-` for `_`. OpenCV is `libopencv-dev`, version 4.5.4 on the robot. Install `ros-humble-cv-bridge`, `ros-humble-tf2-geometry-msgs` and `ros-humble-angles` by hand, because the driver's `package.xml` does not name them, so `rosdep` does not find them. You need no libusb for the build, because the camera library brings its own. The steps follow the package's own notes and the [maker's guide](../overview/references.md#maker-aurora-930-ros-guide). They were not tried for this page.

1. Fetch the archive and compare its size and checksum with those on [third-party software](third-party-software.md#build-it-with-the-public-library), because another version may lie in the maker's folder one day. In the container, make the workspace `/home/ubuntu/third_party_ros2/aurora_ws/src` and unpack the archive there.
2. Look into `package.xml`. If the name reads `deptrum-ros-driver`, change it to `deptrum-ros-driver-aurora930`, because the launch file asks for that name. With the public library nothing else needs a change. The robot's `CMakeLists.txt` differs in two more numbers, but only because its [library is newer](third-party-software.md#build-it-with-the-robots-library).
3. Leave the folder `ext` complete. It holds the camera library in a folder whose name carries the version, and copies of glog 0.4.0 and gflags 2.2.2. If the library's folder is missing, the build looks for it on a server that you cannot reach, and fails.
4. In `aurora_ws` run `colcon build --cmake-args -DSTREAM_SDK_TYPE=AURORA930`. Without this option it builds the driver of another camera.
5. Put the workspace on the ROS path; see [ROS set-up](ros-setup.md). On the examined robot it stands before the others.
6. Install the [device rule](#device-names-on-the-computer) on the computer.

The library's folder name says Ubuntu 18.04, but version 1.1.22 of it runs in the robot's Ubuntu 22.04 container.

**A newer system does not stand in the library's way.** The robot's 1.1.22 loaded without a missing library on Ubuntu 24.04 and 26.04, but there it was only loaded and took no picture. The public 1.1.19 delivered pictures on Ubuntu 26.04, under the kernels 7.2.11 and 7.3.11. In a bare system install `libusb-1.0-0`, `libudev1`, `libstdc++6` and `libgomp1` first, as was done there. This says nothing about the ROS driver around the library.

**If systemd starts your camera program and limits its sockets,** allow `AF_NETLINK` in `RestrictAddressFamilies`. With `AF_UNIX` alone the library found no camera, although the camera was on USB and the program was allowed to open it. The reason is most likely that the USB library asks the kernel for the devices through such a socket (inferred).

**You get another version number than the robot's, but the same driver source.** Between 0.2.11 and the public 0.2.1001 only version numbers, the package name, release notes, samples and the library differ. The release note of 0.2.11 names one change, better depth of small objects, and that lies in the library. The older library [works with the examined camera](third-party-software.md#the-camera-driver) when a small program calls it. Nobody has run the public driver around it, or compared its depth with that of the newer one.

**If the maker's folder is gone,** a [community copy](../overview/references.md#saioogcn-aurora-930-driver-copy) on GitHub holds the same source with the same library 1.1.19. It differs from the archive in the package's name, which is already right there, in its launch file, and in two files that the build does not need. The same terms hold for it.

How this is known: the build files of the public archive, compared with the robot's and with the community copy by checksum; the changed line from the state of the robot's copy on 2026-12-29; versions from the [container's package list](../evidence/2026-12-29-computer-and-container/container-packages.txt). The newer systems: [1.1.22 loaded](../evidence/2026-12-29-camera-library-on-newer-ubuntu/README.md) under the maker's kernel, 1.1.19 with pictures on [2026-12-29](../evidence/2026-12-29-camera-public-library/README.md) and [2026-12-30](../evidence/2026-12-30-camera-library/README.md), where the sockets were tried too.

## Start the camera

Once the driver is built, a second pair of launch files starts it. The first, `peripherals/launch/depth_camera.launch.py`, only chooses the camera. If the variable `DEPTH_CAMERA_TYPE` is `aurora`, it includes `launch/include/aurora930_launch.py`, otherwise `usb_cam.launch.py`. It needs `need_compile` as well, and it stops with an error if either variable is not set. The second file, `aurora930_launch.py`, starts three programs:

| Program | Package | Name | Settings |
|---|---|---|---|
| `aurora930_node` | `deptrum-ros-driver-aurora930` | none given, only the namespace `aurora`; the program calls itself `aurora`, so `/aurora/aurora` | 24 parameters, [below](#arguments-of-the-camera); output to the screen |
| `static_transform_publisher` | `tf2_ros` | random | place 0 0 0, turn -1.57 0 -1.57, from `depth_cam_link` to `depth_camera_link` |
| `static_transform_publisher` | `tf2_ros` | random | the same, from `depth_cam_link` to `rgb_camera_link` |

The last two rows place the frames that the pictures name. `depth_cam_link` comes from the robot model and has x along the view. The pictures expect z along the view, so the turn brings the axes into that order. Its three numbers are yaw, pitch and roll in radians, in the old order of arguments of that program.

### Topics of the camera

The launch file also renames the driver's topics. The middle column holds the names that the robot's programs use:

| The driver's own name | Name on the robot | Type |
|---|---|---|
| `/aurora/rgb/image_raw` | `/depth_cam/rgb/image_raw` | `sensor_msgs/msg/Image`, `bgr8` |
| `/aurora/rgb/camera_info` | `/depth_cam/rgb/camera_info` | `sensor_msgs/msg/CameraInfo` |
| `/aurora/depth/image_raw` | `/depth_cam/depth/image_raw` | `sensor_msgs/msg/Image`, `mono16` |
| `/aurora/ir/camera_info` | `/depth_cam/depth/camera_info` | `sensor_msgs/msg/CameraInfo` |
| `/aurora/ir/image_raw` | `/depth_cam/ir/image` | `sensor_msgs/msg/Image`, `mono8`; off as shipped |
| `/aurora/points2` | `/depth_cam/points2` | `sensor_msgs/msg/PointCloud2` |

All are published reliably, with a queue of 1. Mind the fourth row: the lens values beside the depth picture are those of the infrared lens, and they [do not fit it](#turn-a-depth-pixel-into-a-point).

### Arguments of the camera

The launch file gives the driver these 24 parameters. What each one does is under [settings of the camera](../hardware/depth-camera.md#settings).

| Type | Parameters and values |
|---|---|
| boolean, true | `rgb_enable`, `depth_enable`, `rgbd_enable`, `point_cloud_enable`, `exposure_enable`, `gain_enable`, `depth_correction`, `align_mode`, `stream_sdk_log_enable` |
| boolean, false | `ir_enable`, `heart_enable` |
| integer | `boot_order` 1, `ir_fps` 15, `rgb_fps` 15, `exposure_time` 10, `gain_value` 10, `threshold_size` 110, `minimum_filter_depth_value` 150, `maximum_filter_depth_value` 4000, `resolution_mode_index` 2 |
| floating point | `laser_power` 1.0 |
| text | `log_dir` `/tmp/`, `usb_port_number` empty, `update_file_path` empty |

Do not leave one out in the belief that the driver has the same default: for ten of them, `rgbd_enable` and `exposure_time` among them, its own differs.

Take care how you write the arguments, because one of them can write into the camera itself:

<!-- BEGIN GENERATED hazards id=camera-firmware-parameter form=short -->
- HAZARD: The depth camera's parameter `update_file_path` makes its driver write that file into the camera as firmware. ([full text](../hardware/depth-camera.md#settings))
<!-- END GENERATED -->

- **The 24 parameters** are not declared as arguments. Each is read as a launch setting of its own name, with the shipped value as its default (`LaunchConfiguration(name, default=...)`). So `--show-args` does not list them, yet a value given on the command line counts.
- **`usb_port_number` and `update_file_path`** need plain empty text as their default. The launch system makes an empty text of it, and the robot shows both that way. Do not put quotation marks into the value, because `update_file_path` starts a firmware write as soon as it holds any sign.
- **`laser_power`** must be written `1.0`, with its point, because the driver declares it as floating point.
- **The first file's own arguments** are `depth_camera_name` (`depth_cam`), `tf_prefix` (empty) and `app` (`false`). None has an effect with this camera. The file hands `camera_name` (the value of `depth_camera_name`) and `tf_prefix` to `aurora930_launch.py`, which reads neither, and nothing to `usb_cam.launch.py`.

The maker's public launch file is named `aurora930.launch.py` and differs in one value: it switches the infrared picture on.

How this is known: the maker's code on the examined robot; names and types measured on 2026-12-29.

## What the camera driver does

With both launch files in place, the driver waits up to 30 seconds for a camera, hands it the settings, and then publishes one set of pictures after the other. A color picture is `bgr8`. Depth is in whole millimeters, 0 for no reading. The points stand at the beginning of a list that has a place for every pixel. All messages of a set carry the same time, the computer's own.

The library and the driver write logs into `log_dir`, and these grow without limit, so empty that folder from time to time.

The steps one by one, what each fault does and the bytes of the point message are on [camera driver](lidar-and-camera-camera-driver.md). You need that page only if you write another driver or look for a missing picture.

How this is known: the driver's public source, whose files are the robot's.

## Where the lenses are

The driver says what a picture holds, but to place a pixel in the room you must also know from where it was taken. The robot model gives the camera one frame, `depth_cam_link`: x along the view, y to the left, z up. Its origin lies in the middle of the camera on the round infrared lamp, **not on a lens.** The drawing shows the camera from the front, so its own left, the y axis, points to the right.

![Front of the camera with the dot projector at y -20, the infrared lamp at 0, the color lens at 10 and the infrared lens at 20 mm](../images/lidar-and-camera-integration/camera-lenses-from-the-front.svg)

The four openings stand in one line at z 0:

| Opening | y in `depth_cam_link` (mm) | Seen from the front, socket at the bottom | Width of the opening (mm) |
|---|---|---|---|
| Dot projector | -20 | left | 7.0 |
| Infrared lamp | 0 | middle | 3.8 |
| Color lens | 10 | right of the middle | 8.0 |
| Infrared lens, from which depth is made | 20 | right end | 8.0 |

So, seen in the direction of view, the color lens is 10 mm to the *right* of the infrared lens. The two are turned against each other by less than 0.3 degrees on the examined camera. The front face is at x 5.8, the back at x -14.2.

How this is known: the places of the openings from the robot model's shape `depth_cam_link`; which opening is which from the [Aurora 930 specification](../overview/references.md#deptrum-aurora-930-data-sheet) section 4, whose spacings of 10, 10 and 20 mm agree; the turn from the camera's own calibration, printed by its driver on 2026-12-28.

## Turn a depth pixel into a point

Depth is made from the infrared lens, but you must compute with the color lens. As shipped, depth and infrared are warped so that they lie over the color picture. So take the lens values of the **color** topic, `/depth_cam/rgb/camera_info`, for the depth picture:

```
x = (u - cx) / fx * Z        x to the right in the picture
y = (v - cy) / fy * Z        y down
z = Z                        z along the view
```

Here u is the column and v the row, counted from 0, and Z is the depth in meters. `fx` and `fy` are the focal lengths of the lens and `cx` and `cy` its center, in pixels. No distortion is applied. The result is measured from the color lens, whatever frame the message names. In `depth_cam_link` that is the point (z, 10 mm - x, -y), give or take the few millimeters by which the lens lies behind the front face.

**The values on `/depth_cam/depth/camera_info` do not fit.** They would be right only with `align_mode` off, which nobody tried. Three stored messages prove it: the first point of each, put back into the picture, must fall on a whole pixel. With the color lens's values the three fall on (57.000, 5.000), (56.000, 1.000) and (272.000, 45.000). With the infrared lens's values the first falls on (55.7, 17.1).

You can repeat this with your own camera ([test 4](#check-your-copy)). Keep all decimals of the lens values. The readings in this repository give them in whole numbers, which moves the first point to (56.8, 4.8).

**Expect empty strips at the edges of the depth picture.** They come from the warping and from a cut of 15 pixels at each edge ([why](depth-camera-library.md#from-message-to-picture)). In 3260 depth pictures of 2026-12-28 every distance lay in the columns 6 to 615 and the rows 0 to 370. The infrared picture is not cut, only moved: its 16 lowest rows and at least its 5 rightmost columns stayed 0.

How this is known: measured in the messages; that the first point is the first pixel with a distance is inferred from whole numbers in both directions. The pictures themselves agree: in the recordings of two walks their edges lay within [1 to 4 pixels](../hardware/depth-camera.md#lens-calibration) of each other, not 13 rows apart.

## Check your copy

The tests go from the plug to the picture, so do them in order. If you wrote a lidar driver of your own, first run the [tests that need no lidar](lidar-and-camera-lidar-driver.md#check-your-copy).

Tests 2 to 5 need the robot's programs running and the robot standing still. If you have to start the programs, support the body and the arm first, because the legs and the arm move at that start ([how](../software/operations.md#start-the-robots-programs-again)).

**1. The devices.** On the computer: `ls -l /dev/lidar` shows a link to `ttyTHS1`; `lsusb -d 3251:1930` shows one device. The link exists also when no lidar is connected, so it tests the rule and not the cable.

**2. The lidar.** `ros2 topic hz /scan_raw` shows about 10. In one message:

- `angle_max` is 6.2832;
- the number of `ranges` is 2 pi / `angle_increment` + 1 (about 450 for an LD19 or LD06, 504 for the examined lidar);
- the middle third is NaN.

On `/scan` the same places are NaN, and no value lies below 0.2 or above 15 except the infinities.

Then hold a board 0.5 m to the robot's *left*: the readings near a quarter of the list show 0.5. If they show up at three quarters, the order is not reversed. If the board shows up elsewhere, the lidar is turned.

**3. The camera.** `ros2 topic list` shows the five [topics of the camera](#topics-of-the-camera) without the infrared one. `ros2 topic hz /depth_cam/rgb/camera_info` shows 10 to 15. A color picture has 640 x 400 pixels, `step` 1920; a depth picture `step` 1280, encoding `mono16`. A point message has width 256000, `point_step` 32, and 8192000 bytes.

**4. Depth against points.** Take a depth picture, a point message and a `/depth_cam/rgb/camera_info` with the same time, and keep all decimals. Find the first pixel with a value, row by row. Worked out with the color lens's values, it must equal the first point within a millimeter. The depth picture must have empty strips at its edges (on the examined camera the last 29 rows; yours has its own calibration), and many pixels must equal their right neighbor (39 percent in the recordings).

**5. Frames.** `ros2 run tf2_ros tf2_echo base_link lidar_frame` gives 0.102, 0.000, 0.035 and no turn. `ros2 run tf2_ros tf2_echo depth_cam_link depth_camera_link` gives place 0 and the quaternion (four numbers that describe a turn) -0.500, 0.500, -0.500, 0.500.

How this is known: 1 to 3 and 5 are readings of the examined robot, except the board in test 2, which nobody tried; 4 follows from [the section on depth pixels](#turn-a-depth-pixel-into-a-point), its last sentence from the recordings of 2026-12-28.

## What a rebuild should not copy

A faithful copy has the original's faults too. The first two below put points in the wrong place, and the third stops the pictures.

### One frame, two places, both wrong

The launch file and the driver both publish the frame `rgb_camera_link`, 10 mm apart, and neither place is right. The launch file puts it at the origin of `depth_cam_link`, on the infrared lamp. The driver publishes the color lens at about -10 mm in x of `depth_camera_link`, but by the drawings it is at +10 mm. The camera's calibration moves *points* from the infrared to the color lens. The driver uses the same numbers for the place of the *lens*, which has the opposite sign (inferred).

The driver cannot be told to stop, but the launch file can lead its message astray. Rename the driver's `/tf_static` to a name nobody reads, for example `/aurora/tf_static_unused` (not tried). The frame then comes from the launch file alone.

**Keep both frames at 0, as the launch file has them.** It is the place that a program on the examined robot got, so a copy then works like the original. The better place for both frames is y +0.010 m in `depth_cam_link`, because both pictures and the points have the color lens's geometry. Move them there only if you use programs of your own, and move both, never one.

### The lens values beside the depth picture

Publish the color lens's values on `/depth_cam/depth/camera_info` too. Then the maker's grasping examples, which read that topic, compute with values that fit. Their own offsets were tuned to the wrong ones, so check where the gripper goes, with the robot supported.

### Small shared memory

The original's pictures [stop after some minutes](../hardware/depth-camera.md#known-limits) with the default block of about 0.5 MB of shared memory, through which the camera program hands them on. Give the program 64 MB from the start:

1. Put the settings file of [restart the camera program](../software/operations.md#restart-the-camera-program-with-larger-shared-memory) beside the other settings, as `/home/ubuntu/ros2_ws/src/peripherals/config/camera-64mb.xml`.
2. Give the camera's entry in `aurora930_launch.py` the option `additional_env={'FASTRTPS_DEFAULT_PROFILES_FILE': '<that path>'}`. It then holds for this program alone.

Doing it by hand worked on the examined robot; doing it in the launch file was not tried.

### Smaller faults

For the quarter turn in the launch file use 1.5707963 in place of 1.57; the maker's value is off by 0.05 degrees. What the lidar's driver does wrong is on [lidar driver](lidar-and-camera-lidar-driver.md#what-a-rebuild-should-not-copy), and all faults of the original are on [known problems](../overview/known-problems.md).

How this is known: the two senders of the frame and the loss of pictures were measured. The right place of the color lens is inferred from the drawings. The rest is from the maker's code and the driver's source.

## What it must copy to stay compatible

Other oddities must stay, because the maker's programs rely on them:

- The topic names, types and frames, `mono16` for depth included, because the maker's programs convert it themselves.
- Angle 0 ahead and counting counterclockwise, and NaN in the blind sector. Programs that take slices of the list expect a full circle.
- A number of readings that may change from scan to scan, with a matching `angle_increment`.
- The node name `/aurora/aurora` and the file names of the four launch files, which other launch files include.
- `depth_cam_link` where the model has it, because the arm programs work out positions from it.

**Next:** [lidar driver](lidar-and-camera-lidar-driver.md), for what happens to the lidar's bytes, or [robot description](robot-description.md), for the frames that carry both devices. If you take the ready-made driver, go on with [servo set-up](servo-setup.md).

## Open questions

Buying both devices with their cables avoids most of these gaps. The first three stop you only if you make a cable or a plate yourself.

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **Which lidar to order:** copy model and revision from the lidar's label, without the serial number, and note whether the housing has ears.
- TODO(teardown-measure): **Fasten the lidar:** count the screws that hold the lidar, measure thread and length, and the distance between them; 28.2 mm confirms a housing without ears. Note the width of the screw's head and the depth at which it sits.
- TODO(teardown-measure): **Wire the lidar:** with the battery out and the computer unplugged, measure from header pin 10 to RX and to TX of the lidar socket on the expansion board, and from each contact at the lidar's plug to each contact at the other plug. Note where the lidar's contact 2 goes.
- TODO(teardown-measure): **Wire the lidar:** measure pitch and width of the plug at the expansion board, and the length of the cable.
- TODO(teardown-photo): **Wire the camera:** photograph the camera's plug from three sides with a ruler, and measure pitch, cable length and which wire goes where.
- TODO(teardown-measure): **Make the camera bracket:** measure thickness, hole distances and material of the bracket, and the depth of the threads in the camera's back.
- TODO(robot-on): **Where the lenses are:** cover the color lens, seen from the front, and note which opening it is. It confirms the order of the openings.
- TODO(robot-on): **Turn a depth pixel into a point:** put a box with sharp edges 0.5 m before the camera and compare its edges in a color and a depth picture of the same time. Repeat with `align_mode` set to false in the launch file.
- TODO(robot-on): **Build the camera driver:** run the public version 0.2.1001 beside the robot's own, one at a time, and compare topics, rates and depth.
- TODO(robot-on): **Wire the camera:** measure the camera's current at start and with all streams on.
- TODO(ask-maker): ask for the drawing of the lidar cable and for the camera driver package 0.2.11.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>13 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): section 1.2.1.2
- [Hiwonder's guide to the camera driver](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/2.Configuration_and_Usage_in_ROS.html) ([details](../overview/references.md#maker-aurora-930-ros-guide))
- [Forum topic 244: cables](https://forum.hiwonder.com/t/rospider-jetson-orin-nano-cable-connector-guide-things-the-written-manual-leaves-out/244) ([details](../overview/references.md#maker-forum-topic-244))
- [LD19 development manual](https://elecrow.com/download/product/SLD06360F/LD19_Development%20Manual_V2.3.pdf) ([details](../overview/references.md#ldrobot-ld19-development-manual)): section 2
- [LD19 data sheet](https://ws.dfrobot.com.cn/Fi2C_5ICX6v1yCkN1mJls6WYbLvt) ([details](../overview/references.md#ldrobot-ld19-data-sheet)): page 7
- [STL-19P data sheet](https://files.waveshare.com/wiki/D500-LiDAR-Kit/LDROBOT_STL-19P_Datasheet_EN_v1.0%281%29.pdf) ([details](../overview/references.md#ldrobot-stl-19p-data-sheet))
  - sections 4.1, 4.2, 5.1 and 5.5
  - section 5.3
- [LD06 data sheet](https://www.inno-maker.com/wp-content/uploads/2020/11/LDROBOT_LD06_Datasheet.pdf) ([details](../overview/references.md#ldrobot-ld06-data-sheet))
  - pages 3 to 6
  - page 6
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](../overview/references.md#ldrobot-ldlidar-ros2-source))
- [Aurora 930 specification](https://www.deptrum.com/uploads/website/2026/10/d5ca0db15257d5bbcfced93d8b3a7d96.pdf) ([details](../overview/references.md#deptrum-aurora-930-data-sheet))
  - sections 3 and 4
  - section 5
  - section 4
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-ros2-driver-source)): src/aurora900_ros2_device.cc, function SetDeviceParams
- [laser_filters](https://github.com/ros-perception/laser_filters/tree/ros2) ([details](../overview/references.md#ros-laser-filters-source))
- [Community copy of the camera driver](https://github.com/SaiOogcn/dev_ws_DanZhao) ([details](../overview/references.md#saioogcn-aurora-930-driver-copy))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
