<!--
title: Check a rebuilt robot against the original
description: "Tests that tell a faithful copy from a faulty one -- for each what to do, what the examined robot gave or its code promises, and the limit within which a copy passes, from supplies and servos to a measured walk."
part: rebuild
status: draft
order: 5
group: Start here
-->
# Check a rebuilt robot against the original

These tests decide whether a rebuilt robot may be called a ROSpider: a program written for the original must run on it unchanged, and it must stand and walk like the original. They begin at the
supplies and end with a walk, so the first test that fails is the nearest to the fault. Two of them matter most. The height of the standing robot, taken with a ruler, shows whether the horns were
mounted right, the discs that join each servo's shaft to the part it moves. The comparison of names and rates shows whether the software is complete.

The expected values were measured on the examined robot where that was possible. The others come from the maker's code, documents or robot model, and the end of each section says which. The maker states no
limits, so the limits are this spec's. They are exact for names, packets and stored settings. For measured quantities they are the spread that the original itself showed, widened a little for the
instrument. Nobody has built a robot from this spec yet, so the tests have not been tried on a copy.

Read first: [from parts to a walking robot](commissioning.md). Your robot must have passed its stages.

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

The drawing shows the way of a walking command from top to bottom. Below the name of each part stand the sections of this page that test it.

```mermaid
flowchart TB
  cmd(["Walking command"]) --> programs["<b>Robot programs</b><br/>Start;<br/>Programs, topics and services;<br/>Motion on the stand"]
  eyes["<b>Lidar, camera, motion sensor</b><br/>Sensors"] -- "readings" --> programs
  programs -- "servo counts" --> board["<b>Control board</b><br/>Supplies and control board"]
  board -- "servo bus" --> servos["<b>24 servos</b><br/>Servos"]
  servos -- "horns" --> body["<b>Legs, body, arm</b><br/>Shape and size"]
  body --> walk(["<b>The robot walks</b><br/>Walking; Endurance"])
```

## How the tests find a fault

Follow the command "five steps ahead" through the robot. The walking program (`/controller`) works out where the 18 leg servos have to go. It gives each place in counts, the unit of a servo's position:
1000 counts are 240 degrees. The servo program (`/controller_manager`) limits the counts, and the board driver (`/ros_robot_controller`) hands them to the control board. The board passes them on over the servo
bus, one line that all 24 servos share. Each servo turns its horn, the horn turns a part of the leg, and the feet carry the body ahead.

If the robot limps, any of these parts can be the cause, and from the outside the faults look alike. So the tests start at the bottom of this chain. Board and servos come first, while the robot's programs are stopped and
nothing else sends commands. Then come the shape of the standing robot, the start of the programs, and what programs and sensors deliver. Movement comes last, first with the feet in the air, then on the floor.

Three rules follow from this:

- **Do the sections in order, and stop at a failure,** because the later tests build on the earlier ones.
- **Read the limits as they stand.** "Exact" means equal, and a number with a range means inside the range. Where the original gives no value, write down what your robot does; with a second rebuilt robot that becomes the
  comparison.
- **If you must leave something out, leave out the endurance tests last.** Some faults of the original, such as the camera that falls silent, show only after minutes.

How this is known: the way of the command from the maker's code, as told on [walking](../api/walking.md#how-a-walking-command-becomes-steps); the size of a count on [servos](../hardware/servos.md#position-units).

## What you need

- a multimeter, a steel ruler, a tape of 4 m and a stop watch;
- a bench supply for one of the endurance tests;
- a level hard floor of 4 m, and a stand that carries the body with all feet free;
- this repository on a computer in the robot's network;
- a battery above 11 V at the start.

## Supplies and control board

Everything else rests on the control board, so its supply, its packets and its motion sensor come first. Packets are the short messages on the USB cable between the board and the computer; their layout is on
[serial protocol](../api/control-board-serial-protocol.md). Put the robot on the stand, [stop its programs](../software/operations.md#stop-the-robots-programs) and
[free the port](../software/operations.md#free-the-control-boards-port-as-well), because two programs that read one port take bytes from each other. Two rows need a meter at live contacts. Clip the ground lead on first, use insulated probes, and touch one contact at a time, because a slip at `J8` is a short circuit of the battery:

<!-- BEGIN GENERATED hazards id=battery-side-unprotected form=short -->
- HAZARD: By the schematic battery input, charger jack and servo sockets have no fuse, and the charger jack always carries battery voltage. ([full text](../hardware/power.md#what-is-protected-and-what-is-not))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=serial-port-reset-lines form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](../api/control-board-serial-protocol.md#link-settings))
<!-- END GENERATED -->

| Test | Original | Passes if |
|---|---|---|
| voltage of the computer's supply, computer running | 5.2 V by the schematic | 4.75 to 5.25 V at the computer's plug, the range of the module |
| USB identity of the board | `1a86:55d4`, one port `ttyACM`, driver `cdc_acm` | exact |
| battery packets, robot still | one each 1.05 s, value in millivolts | 0.9 to 1.2 s apart; within 5 percent of a meter at `J8`, the battery terminal |
| motion packets | 113.9 a second, 8.8 ms apart and never more than 14.5 ms on battery; 112.1 by the data sheet of the sensor's A type | 108 to 118; about 125 if your board has the C type |
| step of the values | 1/8192 g and 1/512 degree per second | exact, else the range setting differs |
| robot level and still: acceleration | x -0.01, y 0.06, z 1.00 g | z 0.95 to 1.05 g, x and y within 0.1 g |
| the same: turning rate | within 5.2 degrees per second of zero | within 10 degrees per second and steady to 0.1 |
| nose of the robot lifted | y grows | exact |
| right side lifted | x grows | exact |
| request to a servo number that does not exist | a reply with status -1, after 4.8 to 6.7 ms | the status exact, within 10 ms, and the board goes on |
| position of servo 1 asked 100 times, nothing else sent | 2.1 ms in the middle, 4.5 ms at most | every answer within 10 ms |
| the computer's data cable pulled while the servos hold the standing pose | servos keep their position | exact |
| button `K1` on the control board pressed | event 0x01, one short beep at the click | exact |

A turning rate that is not zero at rest is no fault, because the program `/imu_calib` takes it out later. Nor is another rate of the motion packets, if your firmware sets one of its own: a rate above 100 serves the maker's programs as well.
Leave the robot on the stand for the last two rows. Nobody has pulled the cable on the original, and of `K1` only a report of a short press was seen. Do not hold `K2` on an original board, because [its legs can move](../software/control-board-firmware.md#what-the-board-does-by-itself).

How this is known: USB, packets, rates and rest values measured on 2026-12-28 and 2026-12-29; supply from the schematic; the two rows on requests and the period of 1.05 s [measured](../evidence/2026-12-30-control-board-timing/README.md) on 2026-12-30; the last two rows from the maker's published firmware file.

## Servos

A board that passes can now be asked about its servos. Leave the robot as it is, with its programs stopped and the port free. The program `set_up_servo.py` reads IDs and limits
([servo set-up](servo-setup.md#a-program-that-does-it)); `joints.py state` reads position, supply voltage, temperature and holding state, and `joints.py move` moves one joint slowly ([the program](commissioning-joints.md#a-program-that-moves-one-joint)). Do not ask for these through ROS:

<!-- BEGIN GENERATED hazards id=servo-state-request-ends-driver form=short -->
- HAZARD: Asking through ROS for a servo's voltage or torque state ends the program that drives all 24 servos. ([full text](../api/servo-control.md#ask-a-servo-where-it-really-is))
<!-- END GENERATED -->

| Test | Original | Passes if |
|---|---|---|
| IDs that answer | 1 to 24 | exact, each once |
| position and temperature limits | the table on [commissioning](commissioning.md#4-give-each-servo-its-number-and-its-limits) | exact |
| voltage limits | 4500 and 14000 mV | exact |
| offset, the stored correction of the zero | -24 to +26 counts, set for each servo by itself | within -30 to 30 |
| holding state after the programs were stopped | on, in all 24 | exact |
| position reached, against the last command (see below) | the 18 leg servos within 9 counts and five of the six arm servos within 4, in each of two readings | all 24 within 10 |
| supply reported by the servos, robot standing | 11.00 to 11.18 V while the board said 11.03 V; in [later readings](../hardware/sensors.md#how-far-the-servos-agree-on-the-voltage) up to 0.26 V between servos | spread below 0.3 V |
| direction of each joint for 20 counts more | the column "Higher counts move it" on [first movements](commissioning-joints.md#reference) | all 24 |

For the position, compare with the command that the robot got last, because two of them look alike. After a start it is the start pose, the column "Count when standing" on [first movements](commissioning-joints.md#reference). After a counted walk, and after `gait: -2`, it is the stance of the walking program, which lies up to 5 counts beside the start pose. The two readings of the original were made after walks, so they are held against the stance:

| Servos | Start pose | Stance after a walk |
|---|---|---|
| 1 to 6 | 660, 340, 320, 680, 470, 530 | 655, 344, 319, 680, 471, 528 |
| 7 to 12 | 660, 340, 320, 680, 500, 500 | 664, 335, 318, 681, 500, 500 |
| 13 to 18 | 660, 340, 320, 680, 530, 470 | 655, 344, 319, 680, 528, 471 |
| 19 to 24 | 500, 720, 130, 150, 500, 500 | not moved by a walk |

The limit of 30 counts for the offset is this spec's own and holds for a copy, because half a tooth of the shaft is 30 counts: a larger offset means a horn on the wrong tooth. It is no measure for a robot of the maker's, since [another ROSpider](servo-setup.md#the-gripper) works with 100 at the gripper.

A larger spread of the supply points to a thin cable or a bad plug. In each reading one arm servo stood some 120 counts from the start pose, first 22 and then 20, and the next reading or the one before found it in place. Why it stood there is not known, so command the start pose before you read. The last row moves the joints: go one joint at a time and slowly, as the page it links to says.

How this is known: measured on 2026-12-28, the stance as the message in [leg-commands.csv](../evidence/2026-12-28-walks/leg-commands.csv); the directions are the manual's.

## Shape and size

Servos that obey are of no use on horns that sit wrong, so now measure the robot itself. Set it on the level floor in its start pose, the stance it takes at the end of a start, with the programs running and the battery above 11 V. Measure with a
ruler from the floor. The first row is the one that tells about the horns.

| Test | By the model | Passes if |
|---|---|---|
| center of the upper leg servo's horn, each leg | 95 mm | 95 +-6 mm, and all six within 5 mm |
| center of the knee horn | 123 mm | +-6 mm |
| underside of the body | 76 mm | +-8 mm, level to 1 degree |
| middle feet, point of contact, left to right | 420 mm | +-12 mm |
| front feet; rear feet, left to right | 318; 314 mm | +-12 mm |
| front to rear foot on each side | 355 mm | +-12 mm, both sides within 5 mm |
| lowest and highest point of the lidar's housing | 113 and 146 mm | +-8 mm; 150 mm for the taller STL-19P |
| lowest and highest point of the camera's housing | 312 and 340 mm | +-15 mm |
| camera's view against level | 29 degrees down | 26 to 32 degrees |
| outside, front to rear x width x height | 386 x 442 x 340 mm | +-15 mm each |
| mass with battery | 3.2 kg, stated for the Ultimate kit; a student team weighed 3.253 kg | 2.9 to 3.5 kg |

A height near 70 mm on all legs means that the horns were set with the axes level instead of the housings ([how to set them](commissioning.md#5-put-the-horns-on-at-count-500)). One leg that stands apart from the others most likely has a horn one tooth off.
But the values are worked out from the maker's robot model, and **the original itself has never been measured with a ruler**. So a difference on all legs alike can also be an error of the model.

Then check a second shape, on the stand and with the programs stopped: all servos at 500, the middle of their travel. Bring them there one at a time and slowly, as in [stage 8](commissioning.md#8-join-everything-with-the-programs-off) of the commissioning. The upper leg servo housings are then level, the lower
leg housings upright, the arm points straight up and the jaws stand 2 to 3 cm apart.

How this is known: inferred from the maker's robot model with the joint angles of 2026-12-29; two depth pictures of the original agree with its camera height to 6 mm. The shape at 500 and the opening are the manual's
([chapter 8](../overview/references.md#maker-manual-chapter-8) section 8.1.1). The weighed mass is from the [student project](../overview/references.md#rospider-2nd-model-mass-errors).

## Start

The robot has the right shape, so next watch whether it takes its pose by itself. Put it on the stand, hands off. The first two rows need a login, the others eyes, ears and a stop watch.

The third row is a start by hand, in [a shell in the container](../api/ros2-basics.md#get-a-shell), the closed-off Linux system in which the robot's programs run. Stop the running programs first, or two copies of them will command the same servos.

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

| Test | Original | Passes if |
|---|---|---|
| `systemd-analyze` | 39.2 s until the computer's own system is up | below 60 s |
| time from the kernel's start to the start of the programs | 58 s | below 90 s |
| start pose after `ros2 launch bringup bringup.launch.py` | 43 s, on a computer that had run it before | 30 to 70 s, also after a fresh power-on; taken once, in 1 s |
| the counts commanded then | the column "Count when standing" on [first movements](commissioning-joints.md#reference) | exact |
| beep | once, 1900 Hz, 0.2 s, 100 s after the program `startup_check` has made its node | 95 to 110 s after the start time of its process |
| display | line 1 `SSID:`, line 2 `IP:`, line 3 `BAT:` and millivolts | exact |
| light of the expansion board while the robot has its own hotspot open | on 0.5 s, off 0.5 s | by eye; leave the row out if you wrote [no hotspot program](start-up-chain.md#how-far-they-can-be-written-again) |

For the beep read the start time of the process in the container, before the beep, with `ps -eo lstart,args | grep startup_check`. Do not count from your launch command, because the programs appear only some 15 to 30 seconds after it.

Keep the robot still for the first 40 s of every start. The program `/imu_calib` takes the first readings of the motion sensor after its start as the zero of the turning rate, so a robot that was moved then has a wrong zero until the next start.

How this is known: times measured on 2026-12-28 and 2026-12-29; beep, display, light and the zero of the turning rate read from the maker's programs on the robot, not observed.

## Programs, topics and services

A robot that stands up may still lack a program that nobody misses until it is needed. Three comparisons with the original find it, and none of them moves anything. They look at nodes, the names under which
programs report to ROS 2; at topics, the named channels on which they send messages; and at services, the requests that they answer ([ROS 2 basics](../api/ros2-basics.md)).

Start the robot normally and wait at least four minutes. Until then the program `startup_check` still runs and adds a node.

### Compare the names

This comparison finds a program that is missing, a topic with another name or type, and a changed delivery setting, the rule by which ROS 2 repeats or keeps a message. It holds your robot against the
[reading of 2026-12-29](../evidence/2026-12-29-computer-and-container/ros-graph.json).

1. Copy the script `tools/read-robot/read_ros_graph.py` of this repository to `/home/ubuntu/docker/tmp` on the robot's computer. The container sees it in `/home/ubuntu/share/tmp`.
2. Take a reading of your robot, in that folder of the container:

   ```sh
   python3 read_ros_graph.py --seconds 20 > mine.json
   ```

3. Put `mine.json` and the original's `ros-graph.json` into one folder. Save this there as `compare.py` and run `python3 compare.py ros-graph.json mine.json`:

   ```python
   import collections, json, re, sys
   old, new = (json.load(open(name)) for name in sys.argv[1:3])
   plain = lambda text: re.sub(r'(publisher|impl)_[0-9A-Za-z]{6,}', r'\1_*', text)
   own = lambda text: re.match(r'/(_ros2cli|spec_graph_reader)', text)  # helpers of the reading itself
   def view(reading):
       out = collections.Counter()
       for n in reading['nodes']:
           if own(n['name']):
               continue
           out['node ' + plain(n['name'])] += 1
           for verb in ('serves', 'calls'):
               for s in n[verb] if isinstance(n[verb], list) else []:
                   out['%s %s %s %s' % (plain(n['name']), verb, plain(s['name']), s['types'])] = 1
       for t in reading['topics']:
           out['topic %s %s' % (t['name'], t['types'])] += 1
           for role in ('publishers', 'subscribers'):
               for e in t[role]:
                   if not own(e['node']):
                       out['%s of %s: %s %s %s' % (role[:-1], t['name'], plain(e['node']), e['reliability'], e['durability'])] += 1
       return out
   a, b = view(old), view(new)
   for sign, rest in (('missing', a - b), ('added', b - a)):
       for line in sorted(rest):
           print(sign, rest[line], line)
   print('no difference' if a == b else 'differences above')
   ```

4. Read the result. The words "no difference" pass. So do added lines of a voice device, and lines about a program that you left out on purpose. Every other "missing" line names a fault.

The robot itself has 44 nodes, 59 topics and 276 services. The reading of 2026-12-29 holds 46 nodes and 282 services, because it also counts two helpers and the six parameter services of the first. The helpers are the reading program's own node,
`/spec_graph_reader`, and `/_ros2cli_daemon_14_<random>`, which runs only after somebody has used the `ros2` command. The comparison leaves both out. The names `/controller_client`, `/step_controller` and `/joint_control` appear several times,
because several programs carry helper nodes of those names.

The comparison also tells which node serves a service and which node calls it, so a helper that lacks its service client shows. It cannot see queue depths (how many messages wait) and callback groups (which parts of a program may run at the
same time), because ROS 2 does not tell them to others. For those, hold your code against the tables on [ROS 2 set-up](ros-setup.md#every-end-of-the-graph).

How this is known: names, types and settings measured on 2026-12-29. A reading of the original from 2026-12-28 has the same nodes, topics and services, so a normal start gives the same graph each time. The comparison program was run on that reading against itself and
against changed copies of it. Other random names and a missing helper of the `ros2` command give "no difference"; a missing service client, a service on the wrong node and a changed delivery setting are each reported.

### Compare the settings

A wrong limit or a wrong joint number shows in no name, so the settings of the programs are a test of their own. Print the parameters and compare them as [settings and calibration](settings-and-calibration.md#parameters-at-power-on) says. You pass if only the
lines that page excepts differ.

### Compare the rates

A program can be there under its right name and still work too slowly. The file `mine.json` holds the messages per second of each topic under `hz`. Take the reading for this test on the battery, with the robot standing, the camera program
as the maker starts it, and nothing recording.

| Topic | Original, per second | Passes if |
|---|---|---|
| `/controller_manager/joint_states`, `/controller_manager/servo_states` | 45.9, 45.8 | 40 to 51 |
| `/joint_states` | 21.4 | 18 to 25 |
| `/ros_robot_controller/imu_raw`, `/imu_corrected`, `/imu` | 43.3, 44.7, 44.6 | 35 to 51 |
| `/odom` | 30.6 | 25 to 35 |
| `/ros_robot_controller/battery` | 0.9 | 0.8 to 1.1 |
| `/ros_robot_controller/joy`, receiver plugged in | 20.7 | 18 to 25 |
| `/scan_raw`, `/scan` | 10.2, 10.3 | 9.5 to 10.5 |
| `/depth_cam/rgb/image_raw`, `/depth_cam/depth/image_raw` | 6.3, 7.5; with the [larger shared memory](../software/operations.md#restart-the-camera-program-with-larger-shared-memory) 11.9 each at rest and 10.5 while walking | 5 or more as the maker starts the program; 9 or more with the larger memory. Up to the 15 that the camera is set to, more is no fault |
| `/tf` | 42.8 | 35 to 100 |
| `/diagnostics` | 1.1 | 0.9 to 1.2 |

On another computer the rates of camera and filters can be higher, which is no fault. Lower ones are to be expected under load: while the original walked and recorded, the servo topics fell to 39 to 42, the motion sensor's to 36 to 40 and `/odom` to 27 to 29 a second.

How this is known: rates measured on 2026-12-28. A look at the rates in the original's `ros-graph.json` misleads, because that reading of 2026-12-29 was made while the battery did not feed the board and the motion sensor [sent nothing](../hardware/imu.md#the-motion-sensor-sent-nothing-while-the-board-ran-from-the-usb-cable).

## Sensors

The rates show that lidar and camera send, but not that they look the right way. These tests show that both are mounted the right way round and deliver what the maker's programs expect. Put the robot on the floor or a stand, programs running. The lidar measures
distances all round, and each turn of it is one message on `/scan_raw`.

| Test | Original | Passes if |
|---|---|---|
| an object 1 m straight ahead | the readings near the start of `/scan_raw` | within 3 degrees of 0 |
| the object 1 m to the robot's left | 90 degrees: the angle grows counterclockwise | within 3 degrees |
| readings in one turn | 501 to 506 | 440 to 520; about 450 with an LD19 |
| readings from 120 to 240 degrees | all without a value (NaN) | exact |
| camera on USB | `3251:1930` | exact |
| pictures | color and depth 640 x 400; depth in millimeters, label `mono16` | exact |
| a wall 1.00 m in front of the camera, measured with the tape | not measured; the maker of the camera states 8 mm at 1 m | 980 to 1020 mm in the middle of the depth picture |
| turn the robot by hand by 90 degrees to the left, programs running | `/imu` gives the turn as positive | 85 to 95 degrees |

An object on the wrong side means a lidar mounted the wrong way round. Make the turn in the last row slowly, because the motion sensor [cuts off](../hardware/imu.md#turns-faster-than-64-degrees-per-second-are-cut-off) everything above 64 degrees per second and the sum then comes out too small.

How this is known: lidar and camera measured on 2026-12-28 and 2026-12-29; the place of 90 degrees and the sign of the turn from code and from the recorded turns; the accuracy from the [camera's introduction in the manual](../overview/references.md#maker-manual-chapter-1) section 1.8.2.3.

## Motion on the stand

Now the robot moves on command, first where it cannot fall. Rest the body on the stand with the feet free and nothing within reach of the arm. Have the [stop message](../api/walking.md#stop-the-robot) typed ready in a second shell and a hand near the power switch, because the stop itself is one of the things that you test here. Keep fingers off the legs, the arm and the jaws. A walking command is a message on the topic `/controller/traveling`. In
it `gait` is the order in which the feet lift, `stride` and `height` are in millimeters, and `time` is the seconds for one step ([all fields](../api/walking.md#choose-the-values-of-a-counted-walk)). Always write `steps`:

<!-- BEGIN GENERATED hazards id=zero-steps-means-forever form=short -->
- HAZARD: A walking command with 0 steps also walks without end. ([full text](../api/walking.md#choose-the-values-of-a-counted-walk))
<!-- END GENERATED -->

| Test | Original | Passes if |
|---|---|---|
| `gait: 2, stride: 40, height: 15, time: 1.0, steps: 5` | right front, right rear and left middle foot lift together, then the other three; ends by itself in about 6 s | the same feet; 5.5 to 6.5 s |
| the messages on `/servo_controller` during it | 54 for each step, about 22 ms apart: 270; one more if a stance (`gait: -2`) was sent first | the number exact; the middle gap 20 to 24 ms |
| the stance alone: `gait: -2, time: 2.0` | one message for the 18 leg servos with a duration of 2 s, the counts of the [stance after a walk](#servos) and not those of the start pose | exact with the maker's leg library, within 1 count with your own |
| the counts of servos 1 to 18 in one of these steps | the 54 lines "ahead" of [leg-commands.csv](../evidence/2026-12-28-walks/leg-commands.csv), the same in all 294 recorded steps | exact with the maker's leg library, within 1 count with your own |
| twenty steps, after 3 s `gait: 0, time: 1.0` | by the code finishes the step, then stands | still within 3 s |
| the same with `gait: -2` | by the code breaks the step off and stands | still within 2 s |
| gripper, servo 24, to 450 and 600 | not measured; the table below | within 3 mm of the pair that fits your opening at 500 |
| arm through `/servo_controller`: servo 19 to 600 and back | turns left by 24 degrees | 23 to 25 degrees |
| servo 12, the right middle hip, to 600 through `/servo_controller` | the leg goes backward, while `coxa_RM_joint` is published with the other sign than at the other right hips | the leg as said; write down which sign you publish |

The two stops matter more than their place in the table: do not go to the floor before both work, because they have **never been tried on the original**. The sign in the last row is a [fault of the original](../api/servo-control.md#the-reported-angle-of-the-right-middle-hip-has-the-wrong-sign) that you may correct.

The gripper has no single right value, because it depends on how its horn was set. Measure the gap between the jaws at 500, find the nearest row, and compare:

| Gap at 500 | Gap at 450 | Gap at 600 |
|---|---|---|
| 20 mm | 8 mm | 41 mm |
| 25 mm | 13 mm | 44 mm |
| 30 mm | 19 mm | 48 mm |

How this is known: the five steps and the 54 messages measured on 2026-12-28 (5779 messages for 107 steps and one stance); the gripper from the [formula of the robot model](frame-and-legs.md#how-the-gripper-moves); the order of the feet and the sign of servo 12 inferred from the maker's files; both stops read from the code and never tried.

## Walking

What remains is what only the floor can show: whether the feet carry the body as far as they should. Use the level hard floor with 4 m free, unplug the charger, stay beside the robot, and keep the stop message ready.

Begin with the feet in place. Send the stance `gait: -2` and lay a level on the body. Then send a posture to `/controller/set_pose_euler` with height 130, and after it the same with pitch 0.1. The body must tilt in 0.4 s by about 6 degrees; 5 to 7 degrees on the level pass (not tried on the robot).
The message is on [walking](../api/walking.md#put-the-body-in-a-posture). Never leave its height out:

<!-- BEGIN GENERATED hazards id=body-height-is-absolute form=short -->
- HAZARD: A message on `/controller/set_pose_euler` whose height is left at 0 lowers the body onto the floor. ([full text](../api/walking.md#put-the-body-in-a-posture))
<!-- END GENERATED -->

For the walk put a mark under the middle of the body, walk, mark again, and measure with the tape. Read the servos afterwards with the programs stopped, as in [Servos](#servos). They go on holding.

| Test | Original | Passes if |
|---|---|---|
| 49 steps of the setting `gait: 2, stride: 40, height: 15, time: 1.0` | 2.74 to 2.81 m, 56 to 57 mm a step | 2.5 to 3.0 m |
| time for them | 57 to 60 s, 1.17 to 1.20 s a step | 55 to 62 s |
| drift of the heading over the 49 steps | 6 to 14 degrees to the right by the lidar | below 15 degrees to either side |
| `stride: 0, rotation: 0.2, steps: 8` | 18 to 20 degrees to the left for each step | 140 to 165 degrees in all |
| battery voltage during the walk | about 0.1 V lower than at rest; 0.4 V lost at the lowest point of 2.5 minutes | below 0.6 V |
| hottest servo right after | 66 degrees C, servo 19; servos 21 to 24 at most 40 | below 75; servos 21 to 24 below 55 |
| `/odom` during a walk | does [not follow the walk](../overview/known-problems.md#the-odometry-topic-does-not-follow-the-walking) | the same fault is expected; not a failure |

If your robot falls short in both distance and turn, change the floor or the foot tips before you search the software. With another walking program the original covered 85 to 92 percent of the ordered way on tiles, but only 72 to 79 on carpet and about half sideways ([specifications](../hardware/specifications.md#the-floor-decides-too)). Feet slip, also those of the original: by its commands it should have gone 60 mm a step. It walked indoors on a floor of smooth wooden planks, with the foot tips it came with, whose material is not known.

How this is known: three recorded walks of 2026-12-28, out and back, with the distance taken from the lidar's scans, not with a tape; the floor seen in the pictures of the robot's own camera. The tilt is the commanded 0.1 rad, read from the code.

## Endurance

Some faults show only after minutes, so give the finished robot these tests last. Do the first on the stand or the floor, the second standing on the floor, and the last on the stand. The third row needs the robot on its belly and a bench supply in place of the battery, because an
emptied lithium pack is damaged.

- **Second row:** read the temperatures every two minutes, by `joints.py state` with the programs stopped; the servos go on holding. End the test as soon as one passes the limit in the table, and lower the body onto a support.
- **Third row:** support the arm, switch the robot off and unplug the pack and the charger. Set the supply to 11.1 V and at most 2 A (advice), prove with a meter which of the robot's battery wires is plus, and only then join plus to it. The robot has no guard against the wrong polarity. Switch off before you change back to the pack.
- **Last row:** keep hands clear at every start, because legs and arm move each time.

<!-- BEGIN GENERATED hazards id=hot-servo-lets-go form=short -->
- HAZARD: A servo that gets too hot, or whose supply leaves its limits, drops its holding force without a command. ([full text](../hardware/servos.md#what-makes-a-servo-let-go))
<!-- END GENERATED -->

| Test | Original | Passes if |
|---|---|---|
| camera program alone, 10 minutes | pictures get fewer after some minutes and stop | pictures keep coming |
| standing still for 10 minutes, servo temperatures | not measured for 10 minutes; [54 degrees C](../hardware/servos-at-work.md#how-warm-a-servo-gets) after 2.5 and 51 after 5.5 minutes | no servo above 70, 21 to 24 above 55 degrees C |
| bench supply lowered from 11.1 to 9.4 V, programs stopped | five beeps of 1900 Hz after about 10 s, again about every 10 s; nothing else | the beeps, if your firmware keeps them |
| ten starts in a row | not measured | the start pose each time, all nodes each time |

In the first row a copy must do better than the original. If your pictures stop too, the cure is on [operations](../software/operations.md#restart-the-camera-program-with-larger-shared-memory).

How this is known: the camera's silence and its cure measured on 2026-12-28; the servo temperatures on 2026-12-31, with [another program than the maker's](../overview/as-examined.md#readings-under-another-system); the alarm from the maker's published firmware file.

## What cannot be compared

For some quantities the spec holds no value of the original, so what you measure is a record of your robot, not a test:

- current at rest, standing and walking; ripple of the supplies; run time on one charge;
- play of the joints; mass of single parts and the center of mass; openings of the real gripper;
- walking speed under velocity commands and with gait 1;
- time from the power switch to the start pose.

## Check your copy

The robot is a faithful copy when three things are true: all rows with "exact" are met, the standing height and the comparison of names pass, and every other row that fails has a reason that you can name.

A copy with firmware or programs of its own may differ in some points without harm to programs written for the original: the rate of the motion packets above 100, camera rates, the beeps, and the time of the start. Three oddities of the original
appear in the tests above and need no copying: the camera that falls silent, `/odom` that does not follow the walk, and the sign of servo 12. The full lists are on
[what a rebuild should not copy, and what it must](rebuild-overview.md#what-a-rebuild-should-not-copy-and-what-it-must).

**Next:** use the robot as [walking](../api/walking.md) says, or read [known problems](../overview/known-problems.md) for the faults that you may now leave out.

## Open questions

Every "not measured" above can be settled on an original robot, which would make these tests sharper for everyone. The ruler matters most, because all heights and widths rest on the model until then.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Shape and size:** on the examined robot in its start pose, measure with a ruler from the floor to the center screw of each upper leg servo. About 95 mm confirms the robot model, about 70 mm the walking code's zero.
- TODO(robot-on): **Shape and size:** the distances between the feet, the height of the lidar's window and of the camera's lens, in the same pose.
- TODO(robot-on): **Motion on the stand:** both stop messages, on a stand: how long until the feet are still.
- TODO(robot-on): **Motion on the stand:** the gripper's opening at 380, 450, 500, 600 and 700 counts, in steps of 10, stopping if the jaws or the linkage push against a stop. Do not go above 700, because by the robot model the gear teeth can part.
- TODO(robot-on): **Walking:** 49 steps measured with a tape, with a note of the floor and the foot tips.
- TODO(robot-on): **Endurance:** temperatures of all servos after ten minutes of standing in the start pose of the maker's programs, with the temperature of the room. Stands of up to 5.5 minutes in another stance have been measured.
- TODO(teardown-measure): **Shape and size:** mass of the robot, of the battery and of one leg.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>13 places cited</summary>

  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions get_bus_servo_state and get_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_read_position and bus_servo_read_and_unpack (and the two functions called that do not exist)
  - src/driver/ros_robot_controller_msgs/msg/BusServoState.msg
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/driver/controller/controller/step_controller.py, function set_step_mode_base
  - src/driver/controller/controller/move_controller.py, function set_pose_euler_callback
  - src/driver/controller/controller/pose_transformer.py, function PoseTransformer (absolutely)
  - src/driver/controller/controller/step_controller.py, org_transform
  - src/driver/controller/controller/build_in_pose.py, DEFAULT_POSE_TRANSFORM

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 2, power input (J8, DC-IN, S1), servo sockets and 3.3 V supply (fuse F1)
  - sheet 1, serial download circuit and buttons
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - section 1.8.2.3
  - section 1.3.1.2 (the plug behind the cover)
- [Hiwonder's manual, chapter 8](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/8_Robotic_Arm_Vision_Applications.html) ([details](../overview/references.md#maker-manual-chapter-8)): section 8.1.1
- [Pull request 3 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/3) ([details](../overview/references.md#maker-code-pull-request-3)): (open, not merged)
- [Hiwonder's PC program](https://drive.google.com/drive/folders/1bSe7b36dKtH4FgoWORtREqIzb5oGVoOl#RoSpider%20Terminal%20Setup%201.0.0.exe) ([details](../overview/references.md#maker-pc-program)): resources/app.asar, rospider.ts
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol)): section 4, command 22 (voltage limits) and command 24 (temperature limit)
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source)): rclpy/rclpy/executors.py, class SingleThreadedExecutor (an error in a service's program is raised again and ends the node)
- [Student project: weighed parts](https://github.com/rospider/rospider-2nd/blob/main/docs/issues/official-urdf-mass-errors.md) ([details](../overview/references.md#rospider-2nd-model-mass-errors))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
