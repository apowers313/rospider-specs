<!--
title: Specifications
description: "The robot's main figures on one page -- size, mass, joints, speed, battery, run time, computer and sensors -- with the maker's stated value beside the value measured on the examined robot."
part: hardware
status: draft
order: 1
group: Whole robot
-->
# Specifications

The ROSpider walks on six legs, sees with a lidar and a depth camera, and grips with an arm, all on one battery. Its size decides where it fits, its
speed how far a program can send it, and its battery when it has to stop. With its middle legs stretched out it is 639 mm wide. At
the settings that were tried with the maker's programs it walks about 48 mm a second. At 10 V you must stop and charge, because as far as is known it does not switch itself off. For single parts, start at
[components](components.md). Most figures here are only the maker's statements, so measure your own robot before you build a doorway or a dock around one.

The stated figures come from the maker's [product page](../overview/references.md#maker-product-page),
[dimension drawing](../overview/references.md#maker-dimension-drawing) and [manual](../overview/references.md#maker-manual).
The figures for walking, for the battery's voltage during the walks and for the computer were read from the [examined robot](../overview/as-examined.md) itself. Nobody has put a ruler or a scale to it yet.

## How the figures belong together

Follow one battery charge. The [battery pack](power.md) starts full at 12.6 V. It feeds the [control board](control-board.md), the maker's board that sits between battery, servos and
computer. That board passes the battery's voltage straight on to the 24 [servos](servos.md), the motors in the joints, and makes a separate supply of 5 V for the computer.

The computer runs the programs, and one of them, the walking program (`/controller`), turns your command into gait steps. In a gait step every foot swings forward once and the body follows. Your
command carries two settings that decide the speed. The stride says how many millimeters a foot swings, and the body is meant to go 1.5 times as far. The time setting says how many seconds a step should take.
At a stride of 40 and a time of 1.0, a step moved the examined robot about 57 mm in about 1.2 s. Eighteen servos in the legs do this work; the other six move the arm and its gripper.

Meanwhile the voltage falls. The maker states a run time of 60 minutes on one charge, and separately tells you to stop and charge when the voltage is below 10 V.

This has three consequences:

- The robot has no single speed. A speed holds only for the stride and time setting it was measured with.
- The run time is a rough guide, because the maker does not say what the robot did in those 60 minutes.
- The voltage, not the clock, tells you when to stop.

How this is known: the way of the current is from [Hiwonder's schematic](../overview/references.md#maker-schematic), the meaning of the settings from its code
([walking](../api/walking.md#choose-the-values-of-a-counted-walk)). The step is measured. The 12.6 V, the 60 minutes and the 10 V are the maker's statements.

## Size and mass

Before any of this movement comes the question whether the robot fits. The drawing shows how much more room it needs when a program stretches its legs or raises its arm than when it just stands.

![Outside size of the robot from above and from the side, standing, with its legs straight out, and with its arm straight up](../images/specifications/room-the-robot-takes.svg)

The table gives the same sizes and those of the body, a leg, the arm and the gripper, in millimeters. The last column names the pose, so pick the row by the pose your robot will take. One row
is not the maker's own figure: the standing pose, marked "inferred", was worked out from the maker's robot model.

<!-- BEGIN GENERATED table file=data/hardware/specifications.yaml columns=item,nominal,conditions notes=no where=group:size -->
| Item | Maker states | Conditions |
|---|---|---|
| Length of the body, front to rear | 223 | Without legs, arm and camera. |
| Length of one leg, from the hip axis to the tip of the foot | 246 | The leg straight out. |
| Width over the two middle legs | 639 | Both legs straight out to the sides. |
| Front to rear over the corner legs | 545 | All legs straight out, the corner legs at an angle that the drawing does not print. |
| Front to rear over the legs, seen from the side | 398 | The lower legs upright. |
| Outside size in the standing pose (front to rear x width x height) | 386 x 442 x 340 (inferred) | The pose that the maker's programs command after start-up, arm folded; angles as commanded, not as reached. |
| Height with the arm straight up | 525 | Standing with the lower legs upright. |
| Length of the arm, from its first tilt joint to the fingertips | 315 | The arm straight. |
| Opening of the gripper | 55 | The gripper open. |
| Width of the gripper | 96 | The gripper open. |
| Size of the package | 387 x 356 x 210 | As shipped. |
<!-- END GENERATED -->

For a passage, plan with 639 mm of width, because the middle legs reach that far when they are straight. Under a shelf, plan with 525 mm of height, because the straight arm reaches up to there.
In the standing pose about 76 mm stay free under the body (inferred), so a taller thing on the floor would touch it.

The maker states a mass of 3.2 kg, but for another kit than the examined one. Its Ultimate kit carries a six-microphone array that the examined robot, an Advanced kit, has not, and the maker does not
say which parts the figure includes. So weigh your own robot if the mass matters. How much the body or the arm may carry is not stated anywhere. Sizes and masses of single parts are on
[mechanical](mechanical.md).

How this is known: the maker's dimension drawing, and its product page for the package and the mass. The standing size and the room under the body are inferred: they were
worked out from the maker's robot model at the joint angles that the robot commanded, not at those it reached.

## Motion

Once the robot fits, the next question is how far and how straight it goes. The maker states no speed, so these are the values measured on the examined robot. They come from six walks
of 49 steps at stride 40, step height 15 and time 1.0. The gait was number 2, the tripod gait, in which three feet swing together and then the other three. Only the turns were made on the spot, in single steps and runs of 8. The first row just counts the joints.

<!-- BEGIN GENERATED table file=data/hardware/specifications.yaml columns=item,measured,unit notes=no where=group:motion,known_by:measured -->
| Item | Measured | Unit |
|---|---|---|
| Joints moved by a servo | 24 | none |
| Distance walked in one gait step at a stride setting of 40 | 56 to 57 | mm |
| Time taken by one gait step at a time setting of 1.0 | 1.17 to 1.20 | s |
| Walking speed at a stride setting of 40 and a time setting of 1.0 | 47 to 48 (inferred) | mm/s |
| Angle turned in one step at a rotation setting of 0.2 | 18 to 20 | degrees |
| Change of heading picked up while walking 49 steps straight ahead | from 0.9 to the left to 13.5 to the right | degrees |
| Surge of the body ahead and back while walking, peak to peak | 1.15 to 1.31 | m/s2 |
| Tilt of the body nose up and down while walking, peak to peak | 2.9 to 3.6 | degrees |
| Tilt of the body from side to side while walking, peak to peak | 1.3 to 2.0 | degrees |
<!-- END GENERATED -->

Do not steer by counting steps alone, because the robot goes neither quite as far nor quite as straight as commanded. It came about 94 percent of the way, and within one walk its heading
drifted by up to 13.5 degrees to the right. So correct a longer walk with the lidar. The body also surges and tilts in every step, which [moves the lidar and the camera](#how-the-body-moves-while-it-walks).

A turn is easy to get wrong too. The rotation setting is in radians, and 0.2 rad is 11.5 degrees, yet the robot turned by 18 to 20 degrees a step. The maker's own code commands about 20.6 degrees for that
setting. So go by the measured angle, not by the number you send. A positive setting turned the robot to the left.

The maker does state how far each setting may go. Your program must keep to the ranges for stride and step height, because the maker's programs do not check them, and the maker warns that beyond
them the robot may catch or trip. The ranges for the body count from the normal standing pose.

<!-- BEGIN GENERATED table file=data/hardware/specifications.yaml columns=item,nominal,unit notes=no where=group:motion,known_by:maker-document -->
| Item | Maker states | Unit |
|---|---|---|
| Range of the stride setting | 0 to 65 | mm |
| Range of the step height setting | 0 to 50 | mm |
| Range for shifting the body forward, backward and sideways | -50 to 50 | mm |
| Range for raising and lowering the body | -30 to 90 | mm |
| Range for tilting the body about each axis | -20 to 20 | degrees |
<!-- END GENERATED -->

How to send these settings is on [walking](../api/walking.md).

How this is known: measured on 2026-12-28, distances with the robot's lidar, angles with its [IMU](imu.md) (the sensor for turning and acceleration), times from the commanded leg angles. The speed
is distance divided by time (inferred). The surge and the tilts of the body are [told below](#how-the-body-moves-while-it-walks). The commanded distance and angle are from the maker's code. The ranges are from the maker's manual, chapter 2, and were not tried at their ends.

### The floor decides too

The 94 percent hold for one floor, smooth wooden planks. How much the floor matters came out on 2026-12-31, when the examined robot walked on polished stone tiles and on a carpet. It was driven by [another walking program than the maker's](../overview/as-examined.md#readings-under-another-system), with a
gait of its own, so the table shows what the floor does and not what your `stride` will give:

<!-- BEGIN GENERATED table file=data/hardware/specifications.yaml columns=item,measured,unit notes=no where=group:motion-other-gait -->
| Item | Measured | Unit |
|---|---|---|
| Share of the ordered way covered on tiles, in all directions | 85 to 92 | percent |
| Share of the ordered way covered on carpet, ahead, back and turning | 72 to 79 | percent |
| Share of the ordered way covered on carpet, sideways | 46 to 49 | percent |
| Fastest walk over the ground so far | about 120 | mm/s |
| Change of heading for each ordered meter ahead, with another walking program | 9 to 11 to the left on tiles, 12 to 15.5 on carpet | degrees |
| Tilt of the body in one piece of walking, lowest to highest, with another walking program | at most 1.7 sideways and 2.7 nose up and down | degrees |
<!-- END GENERATED -->

On tiles the robot lost about a tenth of the way, on the carpet about a quarter, and sideways on the carpet half. Both floors were walked with the same kind of gait. Pieces straight ahead with the same ordered speed and lift (0.075 m/s, 25 mm) gave 88 percent on tiles and 72 to 79 on carpet, so the floor is the likely cause (inferred). But the program was a later version on the carpet. On that carpet less lift of the feet went with less way: 25 mm gave 72 to 79
percent, and two short pieces with 18 mm gave 42 and 56. On tiles lifts of 12, 18 and 25 mm made no clear difference. Swinging feet that brush the pile would explain it (inferred), but the lift was never changed alone. The maker's walks used a height of 15 mm; whether more
helps them on carpet has not been tried.

The heading is the other surprise. With that gait the robot turned to the left on both floors, with the maker's gait mostly to the right. So do not build a fixed correction into a program, neither for the way nor for the heading. Measure the way on the floor in
question with the lidar, and correct the heading too. In the walks of 2026-12-31 the IMU agreed with the lidar about the angle turned to within 1.3 degrees in the single walks. In one long mixed walk with a turn of about 190 degrees they differed by 2.7 ([turn by turn](../evidence/2026-12-31-motion-sensor-tilts-and-turns/turns.csv), [what it means for the IMU](imu.md#how-far-to-trust-the-numbers)).
In the walks with the maker's programs on 2026-12-28 they differed by more than 6 degrees at least once. So check the IMU's heading against the lidar on a longer way.

About 120 mm/s is the fastest walk so far, start and stop included. The 150 mm/s ordered were the limit set in that program, not the limit of the robot.

How this is known: measured on 2026-12-31, on the battery, with the lidar, while the computer ran another system than the maker's ([how it was done](../evidence/2026-12-31-walking-on-two-floors/README.md)). One robot, one carpet, one tiled floor. The kind of floor was reported by its owner.

### How the body moves while it walks

The body does not glide. In the maker's tripod walk it surges ahead and back about four times in each step, because the feet on the floor speed up and slow down with every sixth of a step
([walking program: gaits](../rebuild/walking-program-gaits.md)); that this is the cause is inferred. The surge is 1.15 to 1.31 m/s2 from peak to peak, part of which is gravity, because the body nods at the same time. It nods by 2.9 to 3.6 degrees and rolls by 1.3 to 2.0 degrees from side to side.

Whatever sits on the body moves with it. The [lidar's plane](lidar.md#limits-and-known-problems) tips, the [camera's picture](depth-camera.md#what-it-can-see) jumps, and a loose load can slide. So let a program that needs a steady view wait until the
robot stands, and do not read a tilt of 2 degrees during a walk as a slope.

How this is known: measured with the IMU in the six walks of 2026-12-28, 35 to 39 readings a second ([body-motion.csv](../evidence/2026-12-28-walking-body-and-camera/body-motion.csv)).

## Battery

The battery limits how long all this movement lasts, and watching it is your job. Two hazards come with it:

<!-- BEGIN GENERATED hazards id=charger-while-on form=short -->
- HAZARD: Never switch the robot on while its charger is plugged in. ([full text](power.md#charge))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=low-battery-only-beeps form=short -->
- HAZARD: By the published firmware file the control board only beeps on a low battery; nothing switches off or lowers the robot. ([full text](power.md#voltages-at-which-something-happens))
<!-- END GENERATED -->

While the battery drains, three voltages matter, and only the first is of use to you. At 10 V, stop and charge. At 9.6 V the control board starts to beep. Below 4.5 V the
servos switch their motors off (not tried on the robot), far too late to save the pack. During the recorded walks the battery stood between 10.8 and 11.8 V.
A program can [read the voltage](power.md#reading-the-battery-from-a-program) and stop in time.

How long you have until then depends on the pack. The table gives the maker's figures for it and for its charger.
What was read on the robot after a full charge, and how long one charge took, is under [battery and charger](power.md#battery-and-charger).

<!-- BEGIN GENERATED table file=data/hardware/specifications.yaml columns=item,nominal,unit notes=no where=group:battery,known_by:maker-document -->
| Item | Maker states | Unit |
|---|---|---|
| Nominal voltage of the battery pack | 11.1 | V |
| Voltage of the full battery pack | 12.6 | V |
| Capacity of the battery pack | 6000 | mAh |
| Largest discharge current of the battery pack | 10 | A |
| Charging current of the battery pack, rated and largest | 1000 rated, 2500 largest | mA |
| Run time on one charge | 60 | min |
| Output of the charger | 12.6 V, 2 A | none |
| Time to charge the battery | about 2 to 3 | h |
<!-- END GENERATED -->

Two rows are in doubt. The product page gives 6000 mAh, but the label on the pack in one of the maker's own videos says 3500 mAh. So read the label on yours, and count on less than 60 minutes if it is the smaller one. For the
discharge current the maker's staff name both 10 A and a rate that comes to 18 A. Plan with 10 A, the lower one. The steps for charging and the whole supply are on [power](power.md#charge).

How this is known: the maker's product page and manual, and a [forum answer of its staff](../overview/references.md#maker-forum-topic-348) for the full voltage and the currents, given for
the Ultimate kit without a computer. The walking voltage and the servos' stored limits are measured; what a servo does outside its limits is the maker's statement. The alarm is read from the published firmware file and was most likely heard once (reported by its owner);
the examined board probably runs another version (inferred).

## Computer

The same battery runs the computer, a Jetson Nano. The maker's programs and yours share its processor, memory and card. The table shows what the maker states beside what the running system reports.

<!-- BEGIN GENERATED table file=data/hardware/specifications.yaml columns=item,nominal,measured,unit notes=no where=group:computer -->
| Item | Maker states | Measured | Unit |
|---|---|---|---|
| Processor cores and highest clock rate of the computer | none stated | 4 cores (Cortex-A57), 1479 MHz | none |
| Working memory of the computer | 4 (Hiwonder's document) | 3.87 | GiB |
| Memory card of the computer | 64 (Hiwonder's document) | 62.5 | GB |
| Built-in storage of the computer module | none stated | 15.8 | GB |
| Computing speed of the computer's graphics processor | none stated | 171 | billion operations/s |
| Processor cores that the maker's programs keep busy while the robot is idle | none stated | 2.1 of 4 | none |
| Working memory that the maker's programs hold while the robot is idle | none stated | 772 | MB |
<!-- END GENERATED -->

Look at the memory card first, because the running system is on it, and on the examined robot it was nearly full. While the maker's programs ran, about a third of the working memory was left. Check both
before you install something large; [computer](computer.md#storage-and-working-memory) says how. Of the processor about half is left for your programs, even while the robot is idle
([which program uses what](../software/operations.md#what-the-programs-use-of-the-computer)). Leave the built-in storage alone, because it holds the start-up code.

Do not be surprised by a smaller number on the screen: the system counts in GiB and shows the same card as 58.2 GiB.

How this is known: measured with `lscpu`, `nvpmodel -q`, `free -m` and `lsblk` in the default power mode, MAXN; the load is a [reading of 2026-12-29](../evidence/2026-12-29-system-load-and-graphics/README.md) with the servos without power; the computing speed with a test program under another system than the maker's ([more](computer.md#power-mode)); the stated values are from the product page.

## Sensors

Two sensors show the programs on that computer what is around the robot, and their reach decides what a program can react to.

The lidar turns and measures distances in one flat plane, about ten times a second and up to 12 m by its data sheets. The robot's driver leaves out the third of the circle behind the
robot, so the lidar does not see what the robot backs into. All its figures are on [lidar](lidar.md#specified-performance).

The depth camera on the arm gives color and distance pictures of 640 x 400 pixels. The examined one sent 13.5 a second at rest, but only 10.5 to 10.6 in recordings with walking. It is made for distances up
to 3000 mm, a quarter of the lidar's reach. All its figures are on [depth camera](depth-camera.md#what-it-can-see).

The other sensors are on [sensors](sensors.md). The topics, the named streams on which the readings reach a program, are on [ROS 2 topics](../api/ros2-topics.md).

How this is known: the reach is the part makers' statement; the rates and the gap behind the robot are measured.

## Temperature and storage

The last question is where the robot may work and rest. The maker's documents name no temperature for the whole robot, so go by the limits of its two main sensors. The [lidar](lidar.md#specified-performance)
may work from -10 to 40 degrees Celsius, if it is the stricter of the two models that it can be, and the [depth camera](depth-camera.md) from -10 to 55. The computer watches
[its own temperature](computer.md#temperature-sensors-and-cooling). The servos warm by themselves. In a walk of two minutes on tiles the leg servos
of the examined robot went from 28 to at most 47 degrees, and while it only stood one reached 54 ([servos at work](servos-at-work.md#how-warm-a-servo-gets)).

For long storage the maker wants the battery fully charged, with all cables disconnected, in a cool and dry place ([care of the battery](power.md#care-of-the-battery)).

How this is known: the maker's product page, and its manual, chapter 1; the limits of the sensors from the documents of the part makers; the servo temperatures measured on 2026-12-31 with another program than the maker's.

## Reference

These two tables hold every figure of the sections above except those of the sensors. Open the first to see for which kit the maker stated a figure and in which state it holds; remarks stand below the
table. Open the second before you compare a measurement of your own, because it says what each value was taken with.

<details>
<summary>All figures of the whole robot, stated and measured, with their conditions and remarks</summary>

"Known by" covers every cell that does not carry its own word.

<!-- BEGIN GENERATED table file=data/hardware/specifications.yaml columns=item,nominal,measured,unit,nominal_for,conditions,known_by -->
| Item | Maker states | Measured | Unit | Stated for | Conditions | Known by |
|---|---|---|---|---|---|---|
| Length of the body, front to rear | 223 | unknown (measure it during the teardown) | mm | all | Without legs, arm and camera. | Hiwonder's document |
| Length of one leg, from the hip axis to the tip of the foot | 246 | unknown (measure it during the teardown) | mm | all | The leg straight out. | Hiwonder's document |
| Width over the two middle legs | 639 | unknown (measure it during the teardown) | mm | all | Both legs straight out to the sides. | Hiwonder's document |
| Front to rear over the corner legs | 545 | unknown (measure it during the teardown) | mm | all | All legs straight out, the corner legs at an angle that the drawing does not print. | Hiwonder's document |
| Front to rear over the legs, seen from the side | 398 | unknown (measure it during the teardown) | mm | all | The lower legs upright. | Hiwonder's document |
| Outside size in the standing pose (front to rear x width x height) | 386 x 442 x 340 (inferred) | unknown (measure it during the teardown) | mm | all | The pose that the maker's programs command after start-up, arm folded; angles as commanded, not as reached. | unknown |
| Height with the arm straight up | 525 | unknown (measure it during the teardown) | mm | all | Standing with the lower legs upright. | Hiwonder's document |
| Length of the arm, from its first tilt joint to the fingertips | 315 | unknown (measure it during the teardown) | mm | all | The arm straight. | Hiwonder's document |
| Opening of the gripper | 55 | unknown (measure it during the teardown) | mm | all | The gripper open. | Hiwonder's document |
| Width of the gripper | 96 | unknown (measure it during the teardown) | mm | all | The gripper open. | Hiwonder's document |
| Size of the package | 387 x 356 x 210 | does not apply | mm | all | As shipped. | Hiwonder's document |
| Mass of the robot | 3.2 | unknown (measure it during the teardown) | kg | Ultimate kit; the computer is not named | Which parts are included is not stated. | Hiwonder's document |
| Joints moved by a servo | 24: 18 in the legs, 6 in the arm with its gripper (Hiwonder's document) | 24 | none | all | any | measured |
| Distance walked in one gait step at a stride setting of 40 | none stated | 56 to 57 | mm | does not apply | Gait 2, stride 40, step height 15, time 1.0; six walks of 49 steps while the computer was also recording its sensors. | measured |
| Time taken by one gait step at a time setting of 1.0 | none stated | 1.17 to 1.20 | s | does not apply | Gait 2, stride 40, step height 15, time 1.0; six walks of 49 steps while the computer was also recording its sensors. | measured |
| Walking speed at a stride setting of 40 and a time setting of 1.0 | none stated | 47 to 48 (inferred) | mm/s | does not apply | Gait 2, stride 40, step height 15, time 1.0; six walks of 49 steps while the computer was also recording its sensors. | measured |
| Angle turned in one step at a rotation setting of 0.2 | none stated | 18 to 20 | degrees | does not apply | Turning on the spot, to the left; four single steps and three runs of 8 steps. | measured |
| Change of heading picked up while walking 49 steps straight ahead | none stated | from 0.9 to the left to 13.5 to the right | degrees | does not apply | Gait 2, stride 40, step height 15, time 1.0; six walks of 49 steps while the computer was also recording its sensors. | measured |
| Surge of the body ahead and back while walking, peak to peak | none stated | 1.15 to 1.31 | m/s2 | does not apply | Gait 2, stride 40, step height 15, time 1.0; six walks of 49 steps on a level indoor floor, on 2026-12-28. | measured |
| Tilt of the body nose up and down while walking, peak to peak | none stated | 2.9 to 3.6 | degrees | does not apply | Gait 2, stride 40, step height 15, time 1.0; six walks of 49 steps on a level indoor floor, on 2026-12-28. | measured |
| Tilt of the body from side to side while walking, peak to peak | none stated | 1.3 to 2.0 | degrees | does not apply | Gait 2, stride 40, step height 15, time 1.0; six walks of 49 steps on a level indoor floor, on 2026-12-28. | measured |
| Share of the ordered way covered on tiles, in all directions | none stated | 85 to 92 | percent | does not apply | 2026-12-31, on the battery, polished stone tiles; nine pieces at 0.05 to 0.15 m/s and 0.25 rad/s. The computer ran another system than the maker's, and another walking program with a gait of its own held the control board. | measured |
| Share of the ordered way covered on carpet, ahead, back and turning | none stated | 72 to 79 | percent | does not apply | 2026-12-31, on the battery, one carpet; pieces with the feet lifted 24 to 25 mm, at 0.02 to 0.075 m/s and 0.2 to 0.25 rad/s. The computer ran another system than the maker's, and another walking program with a gait of its own held the control board. | measured |
| Share of the ordered way covered on carpet, sideways | none stated | 46 to 49 | percent | does not apply | 2026-12-31, on the battery, one carpet; one piece of 0.30 m to the left and one of 0.06 m to the right, feet lifted 12 mm. The computer ran another system than the maker's, and another walking program with a gait of its own held the control board. | measured |
| Fastest walk over the ground so far | none stated | about 120 | mm/s | does not apply | 2026-12-31, on the battery, polished stone tiles; 0.89 m in 7.4 s at an ordered 150 mm/s, start and stop included. The computer ran another system than the maker's, and another walking program with a gait of its own held the control board. | measured |
| Change of heading for each ordered meter ahead, with another walking program | none stated | 9 to 11 to the left on tiles, 12 to 15.5 on carpet | degrees | does not apply | 2026-12-31, on the battery, walks of 0.4 m or more, heading not corrected. The computer ran another system than the maker's, and another walking program with a gait of its own held the control board. | measured |
| Tilt of the body in one piece of walking, lowest to highest, with another walking program | none stated | at most 1.7 sideways and 2.7 nose up and down | degrees | does not apply | 2026-12-31, on the battery, tiles and carpet, up to 0.15 m/s. The computer ran another system than the maker's, and another walking program with a gait of its own held the control board. | measured |
| Range of the stride setting | 0 to 65 | does not apply | mm | all | Walking with the maker's example programs. | Hiwonder's document |
| Range of the step height setting | 0 to 50 | does not apply | mm | all | Walking with the maker's example programs. | Hiwonder's document |
| Range for shifting the body forward, backward and sideways | -50 to 50 | does not apply | mm | all | From the normal standing pose. | Hiwonder's document |
| Range for raising and lowering the body | -30 to 90 | does not apply | mm | all | From the normal standing pose. | Hiwonder's document |
| Range for tilting the body about each axis | -20 to 20 | does not apply | degrees | all | From the normal standing pose. | Hiwonder's document |
| Nominal voltage of the battery pack | 11.1 | does not apply | V | all | any | Hiwonder's document |
| Voltage of the full battery pack | 12.6 | 12.43 (measured) | V | the Ultimate kit without computer | Fully charged. | Hiwonder's document |
| Capacity of the battery pack | 6000 | unknown (read it from the robot while it is switched on) | mAh | all | any | Hiwonder's document |
| Largest discharge current of the battery pack | 10 | does not apply | A | the Ultimate kit without computer | any | Hiwonder's document |
| Charging current of the battery pack, rated and largest | 1000 rated, 2500 largest | does not apply | mA | the Ultimate kit without computer | any | Hiwonder's document |
| Run time on one charge | 60 | unknown (read it from the robot while it is switched on) | min | all | The maker does not say what the robot does meanwhile. | Hiwonder's document |
| Battery voltage during the recorded walks | none stated | 10.8 to 11.8 | V | does not apply | Three recordings of about 2.5 minutes each on 2026-12-28 within 35 minutes; standing and walking. | measured |
| Output of the charger | 12.6 V, 2 A | does not apply | none | all | any | Hiwonder's document |
| Time to charge the battery | about 2 to 3 | unknown (read it from the robot while it is switched on) | h | all | From 10 V to about 12.3 V, robot switched off. | Hiwonder's document |
| Processor cores and highest clock rate of the computer | none stated | 4 cores (Cortex-A57), 1479 MHz | none | does not apply | Power mode MAXN, the default. | measured |
| Working memory of the computer | 4 (Hiwonder's document) | 3.87 | GiB | Jetson Nano | any | measured |
| Memory card of the computer | 64 (Hiwonder's document) | 62.5 | GB | Jetson Nano and Raspberry Pi 5 | any | measured |
| Built-in storage of the computer module | none stated | 15.8 | GB | does not apply | any | measured |
| Computing speed of the computer's graphics processor | none stated | 171 | billion operations/s | does not apply | Graphics processor at 921 MHz, its highest clock, the processor without load; multiplying and adding numbers of 32 bits. | measured |
| Processor cores that the maker's programs keep busy while the robot is idle | none stated | 2.1 of 4 | none | does not apply | The maker's programs running, robot not moving, servos without power, power mode MAXN; average over 20 s. | measured |
| Working memory that the maker's programs hold while the robot is idle | none stated | 772 | MB | does not apply | The maker's programs running, robot not moving, servos without power; another 377 MB were in the swap. | measured |
| Temperature in which the robot may be used | none stated | does not apply | degrees Celsius | does not apply | any | Hiwonder's document |
| Conditions for storing the battery | fully charged, all cables disconnected, cool and dry, away from strong static electricity and magnetic fields | does not apply | none | all | Long storage. | Hiwonder's document |
| Battery voltage at which to stop and charge | 10 | does not apply | V | all | Below this, or when the buzzer beeps again and again. | Hiwonder's document |
| Battery voltage at which the buzzer gives its low-battery alarm | 9.6 (Hiwonder's firmware file) | unknown (read it from the robot while it is switched on) | V | all | Below 9.6 V and above 4.9 V for about 10 s without a break; then five beeps, again about every 10 s. | Hiwonder's firmware file |
| Supply voltage of the control board | 9 to 12 | does not apply | V | all | any | Hiwonder's document |
| Supply voltage outside which the servos switch their motors off | does not apply | 4.5 to 14.0 | V | does not apply | The limits stored in all 24 servos. | measured |

- **Outside size in the standing pose (front to rear x width x height):** In the same calculation the underside of the body is 76 mm above the floor.
- **Mass of the robot:** The Ultimate kit has the six-microphone array, which the examined Advanced kit has not. The masses in the maker's robot model are not weights and add up to about half of this.
- **Distance walked in one gait step at a stride setting of 40:** By the maker's walking code such a step is commanded to be 60 mm, 1.5 times the setting; the robot reached about 94 percent of that. To be measured again with a tape.
- **Walking speed at a stride setting of 40 and a time setting of 1.0:** The maker gives no figure for the speed or the top speed of the robot.
- **Angle turned in one step at a rotation setting of 0.2:** The setting is in radians by the maker's code, and 0.2 rad is 11.5 degrees. The maker's leg library commands about 20.6 degrees for it (worked out as if no foot slipped), so the robot turned almost as far as commanded. A positive setting turned it to the left.
- **Change of heading picked up while walking 49 steps straight ahead:** Matching the lidar scans of the same six walks gave 6 to 14 degrees to the right every time, so part of the spread belongs to the IMU.
- **Surge of the body ahead and back while walking, peak to peak:** Strongest about four times in each step in five of the six walks, three times in the sixth. Some of it is gravity, because the body also nods. Peak to peak means the 99th minus the 1st percentile.
- **Tilt of the body nose up and down while walking, peak to peak:** From the orientation in /imu. Standing still before the walks the same measure gave about 0.6 degrees. Some of it can be the surge ahead and back, because the filter takes "down" from the acceleration.
- **Tilt of the body from side to side while walking, peak to peak:** From the orientation in /imu.
- **Share of the ordered way covered on tiles, in all directions; Share of the ordered way covered on carpet, sideways:** The share is the real way divided by the way worked out from the foot places sent. It may not be turned into a stride of the maker's walking program.
- **Share of the ordered way covered on carpet, ahead, back and turning:** The share is the real way divided by the way worked out from the foot places sent. It may not be turned into a stride of the maker's walking program. With 18 mm of lift two short pieces gave 42 and 56 percent; the body stood at another height in them. The walks on carpet were made with a later version of that program than the walks on tiles.
- **Fastest walk over the ground so far:** Not the robot's highest speed: 150 mm/s was the limit set in that program.
- **Change of heading for each ordered meter ahead, with another walking program:** Shorter pieces on carpet gave 8 to 22 degrees a meter. Walking back it turned 6 to 7 degrees a meter to the right. The cause is not known.
- **Tilt of the body in one piece of walking, lowest to highest, with another walking program:** Smoothing hides quick swings, so this cannot be compared one to one with the maker's gait.
- **Range of the stride setting, Range of the step height setting:** The maker warns that beyond this the robot may catch or trip. Its programs do not check the range.
- **Voltage of the full battery pack:** The measured value is no reading of a pack at rest: the computer drew on the battery. How it was read is under "Measured voltages and currents" in hardware/power.md.
- **Capacity of the battery pack:** Another source says: The label of the pack in the maker's wiring video of March 2026 (2:38 to 2:44) says 3500 mAh and 5C. 5C of 3500 mAh is 17.5 A.
- **Largest discharge current of the battery pack:** The same answer, and the product page, also give a discharge rate of 3C, which for 6000 mAh is 18 A. The two do not agree; plan with the lower one.
- **Run time on one charge:** Not measured down to 10 V. In two sessions of about an hour with little walking the examined robot's battery fell from about 12.4 V to about 11.7 V. In another run it began to beep after about an hour (reported by its owner), but how full the battery was at the start is not known.
- **Battery voltage during the recorded walks:** While walking the reading was about 0.1 V lower than a few seconds later at rest.
- **Output of the charger:** Its round plug is 5.5 mm outside and 2.5 mm inside.
- **Time to charge the battery:** On the examined robot one charge from about 11.2 V took at most 2 hours 18 minutes (reported by its owner). It did not begin at 10 V, so it does not test the maker's figure.
- **Working memory of the computer:** The maker's system can use 3963 MiB of it; the rest is set aside for the hardware (inferred). Another kernel, started from the maker's, had 3472 MiB; 400 MiB of the difference is the maker's range for protected video, which it left alone, and the rest was not traced.
- **Memory card of the computer:** The system shows 58.2 GiB.
- **Built-in storage of the computer module:** The system shows 14.7 GiB. The start-up code is on it; the running system is on the memory card.
- **Computing speed of the computer's graphics processor:** Measured on 2026-12-29 under another system than the maker's, for 9 s on a wall supply. With all four processor cores busy too: 146 at 921 MHz, 143 at 768 MHz and 115 at 614 MHz. No result was wrong. The maker's programs do not use the graphics processor for computing (inferred).
- **Working memory that the maker's programs hold while the robot is idle:** The command docker stats showed 1.37 GiB at the same time, because it also counts copies of files that the kernel gives back when memory is needed.
- **Temperature in which the robot may be used:** No figure for the whole robot was found in the maker's documents. Single parts have limits: those of the lidar and the depth camera are among their specifications.
- **Battery voltage at which the buzzer gives its low-battery alarm:** The alarm only sounds; nothing is switched off. It comes later than the 10 V at which the maker's manual says to stop. Read from the published firmware file. On 2026-12-28 the examined robot, on its battery, began to beep by itself about an hour after the start, and its owner switched it off (reported by its owner). That this was the alarm is inferred: neither the voltage nor the number of beeps was noted. The examined board probably runs another version than the published file (inferred).
- **Supply voltage of the control board:** A full battery and the charger are at 12.6 V, above the range in this sentence of the manual, so the upper figure is not exact.
- **Supply voltage outside which the servos switch their motors off:** That a servo switches its motor off outside its limits is the maker's statement in its servo bus protocol; it was not tried. The lower limit is far below what a pack of this voltage may be drained to, so the servos do not protect the battery.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>The instrument or command behind each measured value</summary>

"Not recorded" stands beside the walking speed because it was worked out from two other rows, not measured by itself.

<!-- BEGIN GENERATED table file=data/hardware/specifications.yaml columns=item,group,measured,unit,instrument notes=no where=known_by:measured -->
| Item | Group | Measured | Unit | Instrument |
|---|---|---|---|---|
| Joints moved by a servo | motion | 24 | none | a request to every servo ID through the control board |
| Distance walked in one gait step at a stride setting of 40 | motion | 56 to 57 | mm | the robot's lidar, by matching its scans one to the next |
| Time taken by one gait step at a time setting of 1.0 | motion | 1.17 to 1.20 | s | time from the first to the last change of the commanded leg angles, divided by the steps |
| Walking speed at a stride setting of 40 and a time setting of 1.0 | motion | 47 to 48 (inferred) | mm/s | not recorded |
| Angle turned in one step at a rotation setting of 0.2 | motion | 18 to 20 | degrees | the robot's IMU |
| Change of heading picked up while walking 49 steps straight ahead | motion | from 0.9 to the left to 13.5 to the right | degrees | the robot's IMU |
| Surge of the body ahead and back while walking, peak to peak | motion | 1.15 to 1.31 | m/s2 | the robot's IMU |
| Tilt of the body nose up and down while walking, peak to peak | motion | 2.9 to 3.6 | degrees | the robot's IMU |
| Tilt of the body from side to side while walking, peak to peak | motion | 1.3 to 2.0 | degrees | the robot's IMU |
| Share of the ordered way covered on tiles, in all directions | motion-other-gait | 85 to 92 | percent | the robot's lidar, by matching its scans |
| Share of the ordered way covered on carpet, ahead, back and turning | motion-other-gait | 72 to 79 | percent | the robot's lidar, by matching its scans |
| Share of the ordered way covered on carpet, sideways | motion-other-gait | 46 to 49 | percent | the robot's lidar, by matching its scans |
| Fastest walk over the ground so far | motion-other-gait | about 120 | mm/s | the robot's lidar, by matching its scans, and the program's clock |
| Change of heading for each ordered meter ahead, with another walking program | motion-other-gait | 9 to 11 to the left on tiles, 12 to 15.5 on carpet | degrees | the robot's lidar, by matching its scans |
| Tilt of the body in one piece of walking, lowest to highest, with another walking program | motion-other-gait | at most 1.7 sideways and 2.7 nose up and down | degrees | the robot's IMU, smoothed by that program |
| Battery voltage during the recorded walks | battery | 10.8 to 11.8 | V | the control board's own voltage measurement |
| Processor cores and highest clock rate of the computer | computer | 4 cores (Cortex-A57), 1479 MHz | none | the commands lscpu and nvpmodel -q |
| Working memory of the computer | computer | 3.87 | GiB | the command free -m |
| Memory card of the computer | computer | 62.5 | GB | the command lsblk |
| Built-in storage of the computer module | computer | 15.8 | GB | the command lsblk |
| Computing speed of the computer's graphics processor | computer | 171 | billion operations/s | a test program written for CUDA that checks its own results |
| Processor cores that the maker's programs keep busy while the robot is idle | computer | 2.1 of 4 | none | the container's processor counter (cpuacct.stat), read twice |
| Working memory that the maker's programs hold while the robot is idle | computer | 772 | MB | the container's own memory count (rss in memory.stat) |
| Supply voltage outside which the servos switch their motors off | power-threshold | 4.5 to 14.0 | V | a request to every servo through the control board |
<!-- END GENERATED -->

</details>

**Next:** [components](components.md) for what the robot is made of, or [walking](../api/walking.md) to make it move.

## Open questions

The largest gap is in the sizes: until somebody measures and weighs a robot, they and the mass rest on the maker's drawing, robot model and product page. Top speed, load, climbing ability and true run time are not known at
all, so do not design a task that depends on them without a test of your own.

<details>
<summary>Figures that nobody has measured yet</summary>

<!-- BEGIN GENERATED unknowns files=data/hardware/specifications.yaml -->
**Measure it during the teardown** (12)

- `data/hardware/specifications.yaml` size-body-length, size-leg-length, size-span-middle-legs, size-front-to-rear-legs-out, size-front-to-rear-standing, size-standing-from-model, size-height-arm-up, size-arm-length, size-gripper-opening, size-gripper-width, mass-robot, measured
- `data/hardware/specifications.yaml` size-standing-from-model: In the same calculation the underside of the body is 76 mm above the floor.

**Read it from the robot while it is switched on** (4)

- `data/hardware/specifications.yaml` battery-capacity, battery-run-time, charging-time, measured
- `data/hardware/specifications.yaml` threshold-low-battery-alarm, measured: the voltage reported when the first alarm sounds
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-measure): **Size and mass:** measure the drawing's dimensions of the body, and of a leg and the arm laid out straight.
- TODO(robot-on): **Size and mass:** with the robot standing in its default stance, measure its outside length, width and height, the clearance under the body, and the height of the lidar and of the camera.
- TODO(teardown-measure): **Size and mass:** weigh the whole robot with its battery on a kitchen scale, then without it.
- TODO(ask-maker): **Size and mass:** the heaviest load the body and the arm may carry. The maker states none.
- TODO(robot-on): **Motion:** measure the highest walking speed (the fastest so far is about 120 mm/s on tiles, with another program than the maker's), the highest step the robot can climb and the steepest slope it can walk, each with floor and gait. The robot can tip over: use counted walks only, raise step and slope a little at a time, put something soft around it, and have somebody ready to catch the body.
- TODO(robot-on): **Battery:** measure the run time from a full battery to the maker's stopping voltage of 10 V, once standing and once walking in counted walks with somebody beside the robot. Read voltage and servo temperatures every few minutes, and rest the robot on its belly as soon as one of the servos 1 to 20 passes 70 degrees C or one of 21 to 24 passes 55.
- TODO(robot-on): **Battery:** measure the charging time from 10 V until the charger's light turns green, with the robot switched off, and note both moments.
- TODO(robot-on): **Temperature and storage:** measure the temperatures the servos and the computer reach after a walk of a stated length with the maker's programs, with the room temperature. For the servos, walks of about two minutes with another program have been measured, without the room temperature.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code)): src/simulations/rospider_description
- [Hiwonder's manual](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/) ([details](../overview/references.md#maker-manual))
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic)): sheet 2, power input
- [Hiwonder's product page](https://www.hiwonder.com/products/rospider) ([details](../overview/references.md#maker-product-page))
  - section "Specifications"
  - the choice of computer
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))

  <details>
  <summary>6 places cited</summary>

  - section 1.3.1
  - section 1.3.1.1
  - section 1.1.2
  - section 1.8.2.7
  - sections 1.1 to 1.9
  - section 1.6.1

  </details>

- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2))
  - section 2.1.4
  - page 81
  - pages 81 and 82
  - pages 81 and 85
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware)): address 0x0800F16E
- [Hiwonder's dimension drawing](https://cdn.shopify.com/s/files/1/0084/2799/5187/files/23_9e091d6f-2760-4c2a-b608-6fb70c047dba.jpg?v=1769676007) ([details](../overview/references.md#maker-dimension-drawing))
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol)): page 7
- [Forum topic 348: battery ratings](https://forum.hiwonder.com/t/rospider-jetson-orin-nx-recommended-bench-power-supply-for-development/348) ([details](../overview/references.md#maker-forum-topic-348))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
