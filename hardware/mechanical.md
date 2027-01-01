<!--
title: Mechanical
description: "The robot's body, legs and arm -- joint axes and limits, link lengths, masses, sensor positions, sizes of the parts, fasteners -- and how the maker's robot model compares with the examined robot."
part: hardware
status: draft
order: 12
group: Servos and mechanics
-->
# Mechanical

The body, the six legs and the arm carry every servo, board and sensor of the robot. Their shape decides where a foot, the gripper or the camera ends up when a joint turns, so programs
that walk, grip or place what a sensor saw must know the distances between the joints. Each joint is moved by one of the [servos](servos.md), and the lidar and the camera report what they
see from the places given here. Remember one thing: the maker's walking program reckons with a leg of slightly different shape than the real one. So the robot stands about 25 to 30 mm
higher than the program is told.

Almost every number here comes from [the maker's robot model](#the-makers-robot-model), a description of the robot for simulation, or from the maker's walking and arm programs. Nothing on
the examined robot was measured with a ruler or weighed. That is also why the 25 to 30 mm are inferred, though [four things speak for them](#why-the-model-is-most-likely-right).

Which servo sits in which joint, seen from above, is in the drawing at the top of [servos](servos.md). The drawings on this page show one [leg](#legs) and the [arm](#arm-and-gripper) from the side, with
the distances between their joints.

## How a foot gets to its place

Follow the left front foot while the robot takes its normal stance. A stance is a stored set of six foot places. In this one the walking program (`/controller`) wants the foot 163.6 mm
ahead of the center of the body, 140.8 mm to the left and 70 mm below the hip axes. It works outward from the body. First comes the hip axis, which swings the leg forward and back. About
45 mm further out is the upper leg axis, which lifts the leg. Another 77 mm on is the knee, and the tip of the foot is about 125 mm from there.

With these three lengths, the place of the foot fixes the three angles. The program turns each angle into a count, here for servos 5, 3 and 1. A count is a servo's unit of position; it runs from 0 to 1000, so 500 is the middle
([the calculation](../rebuild/walking-program-leg-geometry.md#how-one-foot-place-becomes-three-servo-positions)). The servos then turn the real parts. By the robot model these have the same
lengths, but at angle zero the knee hangs lower than the program thinks. The foot therefore ends 95 mm below the upper leg axis, not 70. The floor is in the way, so the body rises instead.

The arm is built the same way: five joints in a row, starting above the front of the body, with the gripper at the end. The depth camera sits before the last of the five.

This has three consequences:

- Heights that you give to the walking program are not heights above the floor. [Where angle zero is](#where-angle-zero-is) gives the correction.
- The camera moves with the arm, so its place must be worked out from the arm's angles. The lidar and the motion sensor stay put on the body.
- A part that you make again must keep the distances between the axes. Its outline may differ.

How this is known: foot places, lengths and angle zero of the walking program from Hiwonder's code; the 95 mm worked out from the robot model.
That the real robot follows the model is inferred, for the reasons given [below](#why-the-model-is-most-likely-right).

## Axes and reference point

To say where a foot is, you need a point to count from, and the maker's programs use three different points on or under the body. In all of them x points forward, y to the left
and z up ([conventions](../overview/conventions.md#units-axes-and-number-formats)). The two with a name in code type are frames: points with three axes that programs refer to by
name. The table tells the three apart.

| Point | Where it is on the body |
|---|---|
| `base_link`, from which the model measures | on the center line, 1.5 mm above the underside of the body's shell and 122 mm behind its front face |
| the walking program's body center | 11 mm ahead of `base_link`, on the line between the two middle hips |
| `base_footprint` | 116.1 mm straight under `base_link`, always |

**`base_footprint` is not at the floor,** although its name suggests it. In the normal stance it lies about 38 mm below the floor, by the model.
So do not use it as height zero for a map or a grip.

The legs have numbers as well as names. The maker's walking lessons count from the left front, going to the left and round the back: 1 left front,
2 left middle, 3 left rear, 4 right rear, 5 right middle, 6 right front. The walking program's stances follow the same order. The list `LEG_LIST` in the
maker's file `kinematics/config.py` has another order; do not use it.

How this is known: the points worked out from the model's shapes and the constants in the maker's compiled leg library; the leg numbers
from the [manual, chapter 2](../overview/references.md#maker-manual-chapter-2) page 5.

## Legs

All six legs are built alike, so what follows for the left front leg holds for the others. The drawing shows it twice with all three servos at 500. The
walking program takes this for a level upper leg and an upright lower leg. In the robot model the knee hangs lower, so the foot ends 30 mm lower.

The red arrows show which way each joint turns when its angle grows. That is the same on all six legs, though the counts of left and right servos [run opposite ways](servos.md#which-way-a-joint-moves-and-where-it-stands).

![One leg from the side with all angles at zero, in the walking program and in the robot model: joint names, link lengths, directions of positive angle](../images/mechanical/leg-from-the-side.svg)

A joint's name puts the part before the leg. `coxa` is the hip, `femur` the upper leg and `tibla` the lower leg, spelled this way by the maker. `LF` is left front, `RM` right
middle, `LR` left rear, and so on. The table says what each part does and how long the model and the walking program take it to be.

| Part of the leg | From | To | How it moves | Model (mm) | Walking program (mm) |
|---|---|---|---|---|---|
| hip link, `coxa` | hip axis | upper leg axis | swings the leg forward and back | 45.04 or 45.05 | 45.05 |
| upper leg, `femur` | upper leg axis | knee axis | lifts and lowers the leg | 77.11 | 77.03 |
| lower leg, `tibla` | knee axis | tip of the foot | moves the foot in and out | 124.6 | 123.5 |

The two agree to about a millimeter, so either set will do for the lengths. Only the far end needs care: the model has no
point at the tip of the foot. Its foot frame `end_LF`, and likewise on the other legs, lies near the middle of the round foot, 9 mm short of the tip and 115.6 mm from the knee. The
right middle leg is the exception, because its foot frame is [misplaced](#the-foot-frame-of-the-right-middle-leg-is-misplaced-in-the-robot-model).

How far a joint may turn is set in several places. The walking program allows every leg joint 2.094 rad (120 degrees) each way. The model allows less: -1.0 to 1.5 rad for a left
hip, -1.75 to 1.75 for an upper leg, and -1.75 to 1.35 or 1.375 for a lower leg. But the walking program does not read the model, and the leg servos themselves accept
[every count from 0 to 1000](servos.md#servo-map). So nothing stops a leg at the model's limits. The angles at which the drawn parts touch are on [frame and legs](../rebuild/frame-and-legs.md#move-every-joint-by-hand).

How this is known: Hiwonder's code, both the model and the motion programs; the 124.6 mm worked out from the drawn lower leg. The complete tables are under
[joints of the legs](#joints-of-the-legs).

### Where angle zero is

The lengths agree, but the shape does not, and that is where the wrong height comes from. **A height that you give to the walking program is about 25 to 30 mm less than
the height at which the robot stands.** Both the walking program and the model take count 500 for angle zero, but they mean different shapes by it, as the two halves of the drawing show:

| At angle zero | Walking program | Robot model |
|---|---|---|
| Line from the upper leg axis to the knee axis | level | 22 degrees below level, going outward |
| Line from the knee axis to the foot tip | straight down | leans outward by 5 degrees |
| Housing of the servo in the upper leg | not in the program | long sides level |
| Housing of the servo in the lower leg | not in the program | long sides upright |

The next table shows what the difference does to three of the maker's
[stances](../api/walking.md#other-interfaces-of-the-walking-node). Read across a row to see what you ask for and what you get:

| Stance | Foot below the hip, as the program asks | Foot below the upper leg axis, by the model |
|---|---|---|
| `DEFAULT_POSE`, normal standing | 70 mm | 95 mm |
| `DEFAULT_POSE_M` | 95 mm | 126 mm |
| `SLAM_POSE`, for mapping | 100 mm | 131 mm |

So for positions of feet and body use the model's angles, or measure. If you write a leg calculation that must fit the maker's programs, copy the
walking program's zero instead: its hip places, angles and formulas are on
[walking program: leg geometry](../rebuild/walking-program-leg-geometry.md#axes-legs-and-lengths).

### Why the model is most likely right

Nobody has put a ruler to the examined robot, but four things speak for the model's shape.

The first is the maker's own standard for a calibrated robot. With all servos at 500 the leg forms a right angle, and the maker's picture draws that
angle along the housings of the two servos. The knee axis lies well below the level line through the upper leg axis there. That is the model's shape,
in which the knee axis lies 29 mm lower; the walking program reckons as if it lay on that line.

The second is the shape of the parts. The holes around each horn, the disc on the servo's shaft, lie in line with the servo's housing. At count 500 the
housing of the upper leg servo is to be level and that of the knee servo upright ([how to set it](../rebuild/servo-setup.md#trim-the-zero)).
With these brackets the line between the two axes then falls by 22 degrees, as in the model
([drawing](../rebuild/frame-leg-parts.md#how-one-leg-goes-together)).

The third is a measurement with the camera. From depth pictures of the floor, taken while the examined robot stood, its height above the floor was worked out before
two walks. The model fits it, and the walking program's zero does not:

| Height of the camera above the floor | Before one walk | Before another |
|---|---|---|
| from the depth pictures | 360 mm | 339 mm |
| by the model | 358 mm | 335 mm |
| by the walking program's zero | 333 mm | 310 mm |

This rests on one camera and two recordings, and the place of the lens in its housing is not known. The steps of the same walks fit the walking program a
little better, so a ruler has to decide.

The fourth is a ruler, used on another ROSpider. It found 60 mm of room under the body with the servos near 290 (upper leg), 696 (lower leg) and 500 (hip), as
counted on the left side. For those counts the model gives 68 mm and the walking program's zero 45 mm. A standing robot also gives way a little under its weight.
On the examined robot this was [up to about 4 mm at a leg](servos-at-work.md#how-closely-a-joint-follows-its-target) in the median, calculated from the servo readings. So it is far too little to decide between the two.

How this is known: inferred from these four. The standard is in the [manual, chapter 8](../overview/references.md#maker-manual-chapter-8) section 8.1.1; the depth
pictures are of 2026-12-28; the giving way of 2026-12-31, with [another program than the maker's](../overview/as-examined.md#readings-under-another-system); the other robot is in the [second team's measurements](../overview/references.md#cosmo0511-rospider-measurements) section 2, with the heights for its counts
worked out.

## Arm and gripper

The arm carries the gripper and the depth camera, so its lengths decide both where the robot grips and from where it looks. The drawing shows the arm straight up, as it stands with
servos 19 to 23 at 500. The lengths that the arm calculation uses are on the left, those of the robot model on the right, and the red arrows show which way each
joint turns when its angle grows.

![The arm from the side, straight up at angle zero, with its five joints, link lengths, camera and gripper](../images/mechanical/arm-from-the-side.svg)

`joint1` turns the whole arm, `joint2`, `joint3` and `joint4` tilt it, and `joint5` rolls the wrist. The arm calculation is the maker's program `/arm_kinematics`, which turns a
wanted place of the gripper into joint angles. Between the tilting joints it and the model agree to less than a millimeter.

In two other points they differ. The arm calculation counts its heights from a point 195 mm below the axis of `joint2`, not from `base_link`. It also counts the three tilts the other way round
([its angles](../rebuild/manipulator-kinematics-program.md#angles-and-their-ranges)), so do not mix its angles with those of the model.

How far a joint may turn is again set twice. The table gives both limits as angles of the model:

<!-- BEGIN GENERATED table file=data/hardware/joints.yaml columns=joint,limit_low_rad,limit_high_rad,limit_low_code_rad,limit_high_code_rad where=group:arm notes=no -->
| Joint | Lowest angle, model (rad) | Highest angle, model (rad) | Lowest angle, motion code (rad) | Highest angle, motion code (rad) |
|---|---|---|---|---|
| joint1 | -3.142 | 3.142 | -2.098 (Hiwonder's code) | 2.098 (Hiwonder's code) |
| joint2 | -2.09 | 2.09 | -1.574 (Hiwonder's code) | 1.574 (Hiwonder's code) |
| joint3 | -2.09 | 2.09 | -2.098 (Hiwonder's code) | 2.098 (Hiwonder's code) |
| joint4 | -2.09 | 2.09 | -1.923 (Hiwonder's code) | 1.923 (Hiwonder's code) |
| joint5 | -2.09 | 2.09 | -2.098 (Hiwonder's code) | 2.098 (Hiwonder's code) |
<!-- END GENERATED -->

Two rows matter. For `joint1` the model allows a half turn each way, but the servo covers only 2.094 rad to either side. For `joint2` the arm calculation stops at a
quarter turn, long before the model does. Never go beyond that quarter turn, because by the drawn shapes the straight arm [meets the top plate](../rebuild/frame-and-legs.md#move-every-joint-by-hand)
at about 1.68 rad to the rear. If the robot has the six-microphone array, stop at 1.42 rad, because the arm meets its housing at about 1.5 rad. The limits stored in the servos are narrower at some joints; they are on [servos](servos.md#servo-map).

How this is known: Hiwonder's code; the services `/arm_kinematics/get_link` and `/arm_kinematics/get_joint_range`, which report the values in use, were not
asked. The complete tables are under [joints of the arm](#joints-of-the-arm).

### Where the arm ends

The arm calculation and the model also mean different points by the end of the arm. The point of the arm calculation lies about 37 mm beyond the
model's frame `end_effector_link` and about 6 mm beyond the closed fingertips. So a target that you take from the model's frame and give to the
arm calculation is off by those 37 mm.

How far the fingers reach depends on the opening of the gripper. The maker's drawing prints 315 mm from the shoulder axis, that of `joint2`, to the fingertip. By the model that
holds with the jaws 36 mm apart, which is angle 0 of the gripper's joint `r_joint`. Closed jaws reach 7 mm further.

How this is known: worked out from the model and Hiwonder's code; 315 mm from the [maker's drawing](../overview/references.md#maker-dimension-drawing).

### Opening of the gripper

One servo, number 24, moves the gripper. It turns `r_joint`, and the other five joints of the linkage follow through gear teeth and links. All six may turn
from -0.66 to 0.75 rad in the model. The table gives the gap between the jaws at five positions of the servo, by the model.

| Position of servo 24 | Gap between the jaws |
|---|---|
| 380, the lower limit stored in the servo | 9 mm |
| 450 | 26 mm |
| 500 | 36 mm |
| 600 | 51 mm |
| 679, where the model's joint ends | 57 mm |

Do not grip to the millimeter by this table, because the maker's own figures do not quite fit it. Its calibration standard wants the jaws 2 to 3 cm apart at 500, not 36 mm, and its drawing
prints 55 mm for the open gripper. The openings of the real gripper have not been measured. Do not go much beyond the last row either: the servo accepts counts up to 800, but by the model
[the gear teeth part before that](../rebuild/frame-arm-parts.md#how-far-you-may-open-it).

How this is known: the gaps worked out from the model's shapes; the standard from the [manual, chapter 8](../overview/references.md#maker-manual-chapter-8) section 8.1.1;
55 mm from the [maker's drawing](../overview/references.md#maker-dimension-drawing). The joints are listed under [joints of the gripper](#joints-of-the-gripper).

### Where the camera looks

The camera tilts with the arm, so its direction of view follows from three joints. With all of them at zero it looks straight up along the arm. In any pose, add up the angles of `joint2`,
`joint3` and `joint4` and add 91 degrees: that is how far above level it looks. A negative result means down. In the pose that the arm takes after a start, it looks about 29 degrees down.

How this is known: worked out from the model; the frames that the robot published on 2026-12-29 say the same.

## Sensor positions

A reading of a sensor only becomes a place in the room if you know where the sensor sits. Each table gives the place and the rotation of one sensor in its parent frame, the
part that carries it, as drawn in the model. The lidar and the motion sensor (IMU) are fixed to the body, and the depth camera sits on `link4` of the arm. None of the
places has been measured on the robot.

<!-- BEGIN GENERATED table file=data/hardware/sensors.yaml columns=name,parent_frame,position_mm,rotation_deg notes=no where=page:hardware/lidar.md -->
| Sensor | Parent frame | Position x, y, z (mm) | Rotation roll, pitch, yaw (degrees) |
|---|---|---|---|
| Lidar | base_link (Hiwonder's code) | 101.6, 0.2, 35.2 (Hiwonder's code) | 0, -0.06, 0.04 (Hiwonder's code) |
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/sensors.yaml columns=name,parent_frame,position_mm,rotation_deg notes=no where=page:hardware/depth-camera.md -->
| Sensor | Parent frame | Position x, y, z (mm) | Rotation roll, pitch, yaw (degrees) |
|---|---|---|---|
| Depth camera | link4 (Hiwonder's code) | -41.7, 0, 59.3 (Hiwonder's code) | 0, -90, 0 (Hiwonder's code) |
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/sensors.yaml columns=name,parent_frame,position_mm,rotation_deg notes=no where=page:hardware/imu.md -->
| Sensor | Parent frame | Position x, y, z (mm) | Rotation roll, pitch, yaw (degrees) |
|---|---|---|---|
| IMU (inertial sensor) | base_link (Hiwonder's code) | 4.8, 11.2, -5.7 (Hiwonder's code) | 0, 0, -90 (Hiwonder's code) |
<!-- END GENERATED -->

Use the rotation of the motion sensor but not its place: the model puts it below the body, where the real sensor is not
([fixed joints](../rebuild/frame-and-legs.md#the-joint-tree)). How the frames hang together is on
[sensor interfaces](../api/sensor-interfaces.md#coordinate-frames), and what is still to be measured is on the page of each [sensor](sensors.md).

How this is known: Hiwonder's code. For the lidar and the camera the frames that the robot itself published on 2026-12-29 agree.

## Outside size

To see whether the robot fits somewhere, take the measures that the maker prints in its [drawing](../overview/references.md#maker-dimension-drawing); they are listed on
[specifications](specifications.md#size-and-mass). The robot model agrees with the drawing to about 2 mm for the body, a leg, the span of
the middle legs and the arm. The height with the arm straight up differs, because the two show the legs in different poses.

In the normal stance there is about 76 mm of room under the body. That is by the model, for the joint angles that the robot published on 2026-12-29; it was not measured with a ruler.

The sizes of the single parts, from the legs down to the horns of the servos, are in the [reference part](#size-and-mounting-of-boards-and-parts) of this page.

## Masses

**Do not use the model's masses or inertias for dynamics.** Its links add up to 1.66 kg, while the maker states 3.2 kg for the robot with
the Ultimate kit. There are two reasons.

The body, the legs and the lidar weigh exactly what their drawn shapes would weigh in water (1 g per cubic centimeter), whatever they are
made of. That is a default of a drawing program, not a weight, and servos, battery and boards have no mass of their own. Besides, 618 g are counted
twice: the links `leg_center_...` hold the mass of a whole leg again, and the links `end_...` that of the lower leg.

For a simulation take the [weights and estimates on frame and legs](../rebuild/frame-and-legs.md#masses) instead. They include the weights of a student team that took
its own robot apart.

How this is known: the model's masses from Hiwonder's code, listed under [mass of each link](#mass-of-each-link-in-the-model); 3.2 kg from the [product page](../overview/references.md#maker-product-page);
the student team's list from [student project: weighed parts](../overview/references.md#rospider-2nd-model-mass-errors).

## Plates, bearings and fasteners

To take a part off you need to know what holds it. These are the screws that the maker's
[manual, chapter 1](../overview/references.md#maker-manual-chapter-1) names for the robot with a Jetson Nano. They were not checked against the examined robot.

| Where | Screws | Page |
|---|---|---|
| top plate of the body | four black M3 x 6 | 8 |
| computer on its carrier plate | two M2.5 and two M2.5 copper standoffs | 9 |
| antenna plate on these standoffs | two M2.5 | 10 |
| depth camera and its bracket | four black M3 x 6 | 18 |
| arm on the body | four black M3 x 6 | 20 |
| six-microphone array on the top plate | four M4 x 16, outer holes | 24 |
| WonderEcho Pro on the top plate | four M4 x 10, inner holes | 26 |
| cover under the battery | two, size not named | 33 |

Every plate with its thickness, bends and holes, the one bearing under the arm and all other screw joints are on
[frame and legs](../rebuild/frame-and-legs.md#what-is-screwed-to-what), as the robot model draws them. The order of removal, with the screws of each step, is on
[teardown record](../teardown/teardown-record.md); the order of assembly for a robot made from parts is on
[commissioning](../rebuild/commissioning.md#6-assemble-the-robot).

## The maker's robot model

Most numbers above come from one source, so it helps to know what that source is. The robot model is a description of links (rigid parts), joints, masses and shapes. It is written in
URDF, the format that ROS programs read, as xacro files (templates for URDF) with STL files for the shapes. It has 51 links and 50 joints, 29 of which
turn; the 21 fixed joints are listed on [frame and legs](../rebuild/frame-and-legs.md#the-joint-tree). Every link and joint with all digits
is on [robot description](../rebuild/robot-description.md).

Three copies exist, and no number differs between them, so take the one that is easiest to reach:

| Copy | Where |
|---|---|
| public | [Hiwonder's code](../overview/references.md#maker-code), folder `src/simulations/rospider_description` |
| for simulation | the maker's [simulation package](../overview/references.md#maker-simulation-package), which adds a Gazebo world and plug-ins |
| on the robot | the same folder of its workspace; the robot publishes it on `/robot_description` |

How to use it in a simulation is the subject of [chapter 10 of the maker's manual](../overview/references.md#maker-manual-chapter-10).

**The maker publishes no design files of the robot,** no STEP file and no drawing of a plate, only the shapes in this model. They hold each plate as a body of its own, and
[drawings with all holes](../rebuild/frame-and-legs.md#the-parts-and-their-drawings) were measured from them. For the
three servo models the maker offers STEP files; they are linked on [servos](servos.md#models).

### Faults in the model

The model is good for lengths, but not every value in it is right. Besides the [masses](#masses) and one
[misplaced foot frame](#the-foot-frame-of-the-right-middle-leg-is-misplaced-in-the-robot-model) these are its faults:

| Fault | What it does |
|---|---|
| Hip limits are mirrored for the right front leg only | The right middle and right rear hips carry the limits of the left legs |
| The lower legs' upper limits differ: 1.35 on two legs, 1.375 on four | Small; no reason is known |
| Two of the maker's settings files give the right middle hip (`coxa_RM_joint`, servo 12) opposite signs | The published angle of that hip, and the leg's frames in `/tf` (the topic that carries the moving frames), should turn the wrong way when it moves (inferred; not tried on the robot) |

The last one lies in the settings beside the model, not in the model itself. [Servos](servos.md#servo-12-has-two-signs) has the detail.

How this is known: Hiwonder's code. Others reported the misplaced foot frame and the hip limits too: [issue 1 on Hiwonder's code](../overview/references.md#maker-code-issue-1) and a
[student project's check](../overview/references.md#rospider-2nd-model-audit), in Korean. The hip sign was seen on
[another owner's robot](../overview/references.md#cosmo0511-rospider-measurements).

### What the model does not tell

Some things you cannot take from the model at all, so measure them on your robot when you need them:

- the place of the control board, the computer and the camera's lens (battery block and display are drawn, see
  [frame and legs](../rebuild/frame-and-legs.md#room-for-battery-boards-and-cables))
- the height of the lidar's scan plane
- torque, speed, friction and play of the joints, and how far the arm sags under a load (how closely a [leg](servos-at-work.md#how-closely-a-joint-follows-its-target) and the
  [empty arm](../api/manipulator.md#how-closely-the-arm-reaches-a-position) reach their targets has been measured)
- cables, screws and materials

## Known limits

The limit that surprises most is the height error of the walking program, described under [where angle zero is](#where-angle-zero-is). Three more concern
anyone who sends joint angles or uses the published frames:

- **Every leg joint is limited to 120 degrees each way** in the walking program. A larger angle raises an error there instead of being
  cut to the limit.
- **`base_footprint` is not the floor,** see [axes and reference point](#axes-and-reference-point).
- **Nothing in the walking program knows when parts touch.** The angles at which a leg or the arm meets another part were worked out from the drawn shapes and
  stand on [frame and legs](../rebuild/frame-and-legs.md#check-your-copy). How far the joints of the examined robot really turned is on [first movements](../rebuild/commissioning-joints.md#how-far-a-joint-may-go). Neighboring legs meet when both hips turn 0.55 to 0.65 rad toward each other ([table](../rebuild/frame-and-legs.md#move-every-joint-by-hand)). Poses in which a part covers a sensor are not entered yet.

<!-- BEGIN GENERATED problems page=hardware/mechanical.md -->
### The foot frame of the right middle leg is misplaced in the robot model

- **Affects:** frame of the foot `end_RM`
- **What you see:** In the robot model the foot point of the right middle leg lies about 16 mm to one side and 4.5 mm nearer to the knee than those of the other right legs.
- **What to do:** Use the values of the right front or right rear leg for it.
- **Reported to Hiwonder:** https://github.com/Hiwonder/ROSpider/issues/1
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/simulations/rospider_description/urdf/rospider_description.csv, rows end_RM and end_RR; [maker-code-issue-1](../overview/references.md#maker-code-issue-1)
<!-- END GENERATED -->

## Reference

These are the complete tables behind the sections above, for looking up an exact name or number. All values of the joint tables are from Hiwonder's code, and no length or mass
in them has been measured on the robot.

### Joints of the legs

This table gives the chain of joints of each leg, for a program that computes where a foot is. Every leg repeats the same three steps, with mirrored signs on the right: the hip on the body, the upper leg
axis 45 mm out, and the knee 71 mm further out and 29 mm down. Only the places and directions of the hips really differ. The last number of a `tibla` position differs too, but it only says
[where on the knee axis](../rebuild/frame-and-legs.md#small-offsets-that-look-odd) the origin was put.

The position is measured in the parent link, with one exception: that of the six hip joints (`coxa`) is measured in `base_link`. Their parent links `leg_center_...` are fixed to the body
at just these places. All digits are on [robot description](../rebuild/robot-description.md#joints).

<!-- BEGIN GENERATED table file=data/hardware/joints.yaml columns=joint,parent_link,child_link,position_mm,rotation_rad,axis where=group:leg notes=no -->
| Joint | Parent link | Child link | Position x, y, z (mm) | Rotation r, p, y (rad) | Axis x, y, z |
|---|---|---|---|---|---|
| coxa_LF_joint | leg_center_LF | coxa_LF | 104.63, 50.63, 16.55 (Hiwonder's code) | -0.0011, -0.0011, 0.7861 | 0.001, -0.001, 1 |
| femur_LF_joint | coxa_LF | femur_LF | 45.04, -0.53, 1.13 | -1.5708, 0, 0 | 0, 0, -1 |
| tibla_LF_joint | femur_LF | tibla_LF | 71.32, 29.33, 0.87 | 0.0005, -0.0012, 1.5707 | 0, 0, -1 |
| coxa_LM_joint | leg_center_LM | coxa_LM | 11.33, 73.54, 16.55 (Hiwonder's code) | 0.0011, 0, 1.5701 | 0, 0, 1 |
| femur_LM_joint | coxa_LM | femur_LM | 45.04, -0.39, 1.18 | -1.5719, 0, 0.0007 | 0, 0, -1 |
| tibla_LM_joint | femur_LM | tibla_LM | 71.32, 29.32, 4.05 | 0.0004, -0.0011, 1.5707 | 0, 0, -1 |
| coxa_LR_joint | leg_center_LR | coxa_LR | -82.13, 50.98, 16.55 (Hiwonder's code) | 0.0008, -0.0008, 2.356 | 0, 0, 1 |
| femur_LR_joint | coxa_LR | femur_LR | 45.04, 0.15, 1.18 | -1.5718, 0.001, 0 | 0, 0, -1 |
| tibla_LR_joint | femur_LR | tibla_LR | 71.35, 29.25, 3.14 | 0.0002, -0.001, 1.5707 | 0, 0, -1 |
| coxa_RF_joint | leg_center_RF | coxa_RF | 104.63, -50.62, 16.55 (Hiwonder's code) | 0, 0, -0.7861 | 0, 0, 1 |
| femur_RF_joint | coxa_RF | femur_RF | 45.04, 0.53, 1.18 | 1.5719, 0, 0 | 0, 0, 1 |
| tibla_RF_joint | femur_RF | tibla_RF | 71.32, -29.33, 0.97 | -0.0005, -0.0011, -1.5707 | 0, 0, 1 |
| coxa_RM_joint | leg_center_RM | coxa_RM | 11.33, -73.53, 16.55 (Hiwonder's code) | -0.0011, 0, -1.5708 | 0, 0, 1 |
| femur_RM_joint | coxa_RM | femur_RM | 45.04, 0.28, 1.18 | 1.5719, 0, 0 | 0, 0, 1 |
| tibla_RM_joint | femur_RM | tibla_RM | 71.32, -29.33, 0.62 | -0.0005, -0.0011, -1.5707 | 0, 0, 1 |
| coxa_RR_joint | leg_center_RR | coxa_RR | -82.13, -50.98, 16.55 (Hiwonder's code) | -0.0008, -0.0008, -2.356 | 0, 0, 1 |
| femur_RR_joint | coxa_RR | femur_RR | 45.04, -0.25, 1.18 | 1.5718, 0, 0 | 0, 0, 1 |
| tibla_RR_joint | femur_RR | tibla_RR | 71.32, -29.32, 1.71 | -0.0003, -0.001, -1.5707 | 0, 0, 1 |
<!-- END GENERATED -->

<details>
<summary>Link lengths, model limits and model masses of the 18 leg joints, with notes</summary>

A link length is the distance from the joint before.

<!-- BEGIN GENERATED table file=data/hardware/joints.yaml columns=joint,distance_model_mm,distance_code_mm,limit_low_rad,limit_high_rad,mass_model_g,known_by where=group:leg -->
| Joint | Link length, model (mm) | Link length, motion code (mm) | Lowest angle, model (rad) | Highest angle, model (rad) | Mass, model (g) | Known by |
|---|---|---|---|---|---|---|
| coxa_LF_joint | does not apply | does not apply | -1.0 | 1.5 | 8.01 | Hiwonder's code |
| femur_LF_joint | 45.05 | 45.05 (Hiwonder's code) | -1.75 | 1.75 | 30.41 | Hiwonder's code |
| tibla_LF_joint | 77.11 | 77.03 (Hiwonder's code) | -1.75 | 1.35 | 32.29 | Hiwonder's code |
| coxa_LM_joint | does not apply | does not apply | -1.0 | 1.5 | 8.01 | Hiwonder's code |
| femur_LM_joint | 45.04 | 45.05 (Hiwonder's code) | -1.75 | 1.75 | 30.41 | Hiwonder's code |
| tibla_LM_joint | 77.11 | 77.03 (Hiwonder's code) | -1.75 | 1.35 | 32.29 | Hiwonder's code |
| coxa_LR_joint | does not apply | does not apply | -1.0 | 1.5 | 8.01 | Hiwonder's code |
| femur_LR_joint | 45.04 | 45.05 (Hiwonder's code) | -1.75 | 1.75 | 30.41 | Hiwonder's code |
| tibla_LR_joint | 77.11 | 77.03 (Hiwonder's code) | -1.75 | 1.375 | 32.29 | Hiwonder's code |
| coxa_RF_joint | does not apply | does not apply | -1.5 | 1.0 | 8.01 | Hiwonder's code |
| femur_RF_joint | 45.04 | 45.05 (Hiwonder's code) | -1.75 | 1.75 | 30.41 | Hiwonder's code |
| tibla_RF_joint | 77.11 | 77.03 (Hiwonder's code) | -1.75 | 1.375 | 32.29 | Hiwonder's code |
| coxa_RM_joint | does not apply | does not apply | -1.0 | 1.5 | 8.01 | Hiwonder's code |
| femur_RM_joint | 45.04 | 45.05 (Hiwonder's code) | -1.75 | 1.75 | 30.41 | Hiwonder's code |
| tibla_RM_joint | 77.11 | 77.03 (Hiwonder's code) | -1.75 | 1.375 | 32.29 | Hiwonder's code |
| coxa_RR_joint | does not apply | does not apply | -1.0 | 1.5 | 8.01 | Hiwonder's code |
| femur_RR_joint | 45.04 | 45.05 (Hiwonder's code) | -1.75 | 1.75 | 30.41 | Hiwonder's code |
| tibla_RR_joint | 77.11 | 77.03 (Hiwonder's code) | -1.75 | 1.375 | 32.29 | Hiwonder's code |

- **coxa_LF_joint:** The masses that the model gives to the legs, body, lidar and wrist are the volume of the drawn part times 1.00 gram per cubic centimeter, whatever the part is made of. They are not weights; do not use them to work out forces or balance. The hip limits of the model are not mirrored between left and right legs.
- **femur_LF_joint:** At angle zero the line from this axis to the knee axis points 22.35 degrees below level in the model (worked out). In the maker's walking code it is level at the same servo counts, so a height asked of the walking code is not the height that the model gives. Depth pictures taken while the examined robot stood fit the model and not the walking code (inferred; not measured with a ruler). The other upper legs are alike.
- **coxa_RF_joint:** The only right leg whose hip limits are the mirror image of the left legs'; the other two right legs have the limits of a left leg.
- **coxa_RM_joint:** Hip limits as for a left leg although the leg is on the right. The maker's servo program also turns this joint's angle into counts with the opposite sign from its walking code; see servo 12.
- **coxa_RR_joint:** Hip limits as for a left leg although the leg is on the right.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>Limits of the 18 leg joints in the walking program, and measured lengths</summary>

<!-- BEGIN GENERATED table file=data/hardware/joints.yaml columns=joint,driven_by,limit_low_code_rad,limit_high_code_rad,distance_measured_mm,known_by where=group:leg notes=no -->
| Joint | Driven by | Lowest angle, motion code (rad) | Highest angle, motion code (rad) | Link length, measured (mm) | Known by |
|---|---|---|---|---|---|
| coxa_LF_joint | servo | -2.094 (Hiwonder's code) | 2.094 (Hiwonder's code) | not recorded | Hiwonder's code |
| femur_LF_joint | servo | -2.094 (Hiwonder's code) | 2.094 (Hiwonder's code) | not recorded | Hiwonder's code |
| tibla_LF_joint | servo | -2.094 (Hiwonder's code) | 2.094 (Hiwonder's code) | not recorded | Hiwonder's code |
| coxa_LM_joint | servo | -2.094 (Hiwonder's code) | 2.094 (Hiwonder's code) | not recorded | Hiwonder's code |
| femur_LM_joint | servo | -2.094 (Hiwonder's code) | 2.094 (Hiwonder's code) | not recorded | Hiwonder's code |
| tibla_LM_joint | servo | -2.094 (Hiwonder's code) | 2.094 (Hiwonder's code) | not recorded | Hiwonder's code |
| coxa_LR_joint | servo | -2.094 (Hiwonder's code) | 2.094 (Hiwonder's code) | not recorded | Hiwonder's code |
| femur_LR_joint | servo | -2.094 (Hiwonder's code) | 2.094 (Hiwonder's code) | not recorded | Hiwonder's code |
| tibla_LR_joint | servo | -2.094 (Hiwonder's code) | 2.094 (Hiwonder's code) | not recorded | Hiwonder's code |
| coxa_RF_joint | servo | -2.094 (Hiwonder's code) | 2.094 (Hiwonder's code) | not recorded | Hiwonder's code |
| femur_RF_joint | servo | -2.094 (Hiwonder's code) | 2.094 (Hiwonder's code) | not recorded | Hiwonder's code |
| tibla_RF_joint | servo | -2.094 (Hiwonder's code) | 2.094 (Hiwonder's code) | not recorded | Hiwonder's code |
| coxa_RM_joint | servo | -2.094 (Hiwonder's code) | 2.094 (Hiwonder's code) | not recorded | Hiwonder's code |
| femur_RM_joint | servo | -2.094 (Hiwonder's code) | 2.094 (Hiwonder's code) | not recorded | Hiwonder's code |
| tibla_RM_joint | servo | -2.094 (Hiwonder's code) | 2.094 (Hiwonder's code) | not recorded | Hiwonder's code |
| coxa_RR_joint | servo | -2.094 (Hiwonder's code) | 2.094 (Hiwonder's code) | not recorded | Hiwonder's code |
| femur_RR_joint | servo | -2.094 (Hiwonder's code) | 2.094 (Hiwonder's code) | not recorded | Hiwonder's code |
| tibla_RR_joint | servo | -2.094 (Hiwonder's code) | 2.094 (Hiwonder's code) | not recorded | Hiwonder's code |
<!-- END GENERATED -->

</details>

<details>
<summary>The six foot frames, near the points where the legs meet the floor</summary>

The length of the walking program counts to the tip of the foot, not to this frame.

<!-- BEGIN GENERATED table file=data/hardware/joints.yaml columns=joint,parent_link,position_mm,distance_model_mm,distance_code_mm,mass_model_g,known_by where=group:foot -->
| Joint | Parent link | Position x, y, z (mm) | Link length, model (mm) | Link length, motion code (mm) | Mass, model (g) | Known by |
|---|---|---|---|---|---|---|
| end_LF_joint | tibla_LF | 115.19, -9.73, 1.17 | 115.6 | 123.5 (Hiwonder's code) | 32.29 | Hiwonder's code |
| end_LM_joint | tibla_LM | 115.19, -9.75, -2.1 | 115.6 | 123.5 (Hiwonder's code) | 32.29 | Hiwonder's code |
| end_LR_joint | tibla_LR | 115.19, -9.75, -0.4 | 115.6 | 123.5 (Hiwonder's code) | 32.29 | Hiwonder's code |
| end_RF_joint | tibla_RF | 115.19, 9.75, 1.09 | 115.6 | 123.5 (Hiwonder's code) | 32.29 | Hiwonder's code |
| end_RM_joint | tibla_RM | 110.7, 11.38, 16.94 | 111.28 | 123.5 (Hiwonder's code) | 32.29 | Hiwonder's code |
| end_RR_joint | tibla_RR | 115.19, 9.75, 0.94 | 115.6 | 123.5 (Hiwonder's code) | 32.29 | Hiwonder's code |

- **end_LF_joint:** This frame lies near the center of the round foot, not at its lowest point. In the model the tip of the foot is 124.6 mm from the knee axis on all six legs (worked out from the drawn part). The masses repeat those of the lower legs: the model counts each lower leg twice.
- **end_RM_joint:** This frame is out of place in the model: 111.3 mm from the knee axis and about 16 mm to the side, where the other right legs have 115.6 mm and about 1 mm. The drawn lower leg itself is the same as the others.
<!-- END GENERATED -->

</details>

### Joints of the arm

The same chain for the arm, from the body to the wrist. Each of the five joints is moved by a servo of its own, 19 to 23 in this order.

<!-- BEGIN GENERATED table file=data/hardware/joints.yaml columns=joint,parent_link,child_link,position_mm,rotation_rad,axis where=group:arm notes=no -->
| Joint | Parent link | Child link | Position x, y, z (mm) | Rotation r, p, y (rad) | Axis x, y, z |
|---|---|---|---|---|---|
| joint1 | base_link | link1 | 65.01, 0, 82.58 | 0, 0, 0 | 0, 0, 1 |
| joint2 | link1 | link2 | -0.03, 0.45, 43.03 | 0, 0, 0 | 0, -1, 0 |
| joint3 | link2 | link3 | 0, -0.15, 80 | 0, 0, 0 | 0, -1, 0 |
| joint4 | link3 | link4 | 0.36, 1, 80.56 | 0, -0.0144, 0 | 0, -1, 0 |
| joint5 | link4 | link5 | -1.05, 2.78, 49.55 | 0, 0, 0 | 0, 0, 1 |
<!-- END GENERATED -->

<details>
<summary>Link lengths of the five arm joints, model and arm calculation, with notes</summary>

A link length is the distance from the joint before.

<!-- BEGIN GENERATED table file=data/hardware/joints.yaml columns=joint,driven_by,distance_model_mm,distance_code_mm,limit_low_rad,limit_high_rad,known_by where=group:arm -->
| Joint | Driven by | Link length, model (mm) | Link length, motion code (mm) | Lowest angle, model (rad) | Highest angle, model (rad) | Known by |
|---|---|---|---|---|---|---|
| joint1 | servo | does not apply | does not apply | -3.142 | 3.142 | Hiwonder's code |
| joint2 | servo | 43.03 | does not apply | -2.09 | 2.09 | Hiwonder's code |
| joint3 | servo | 80.0 | 80 (Hiwonder's code) | -2.09 | 2.09 | Hiwonder's code |
| joint4 | servo | 80.56 | 80 (Hiwonder's code) | -2.09 | 2.09 | Hiwonder's code |
| joint5 | servo | 49.64 | 51.86 (Hiwonder's code) | -2.09 | 2.09 | Hiwonder's code |

- **joint1:** The model allows more than the servo can do: its counts from 0 to 1000 cover only 2.094 rad to either side, and the maker's servo program cuts off there.
- **joint4:** The tilt of 0.0144 rad between this joint and the one before is in the model; no drawing explains it.
<!-- END GENERATED -->

</details>

### Joints of the gripper

The gripper's linkage hangs on one servo, so the column "Driven by" matters most here: it says which way each joint follows `r_joint`. The last row is the model's end point of the arm.

<!-- BEGIN GENERATED table file=data/hardware/joints.yaml columns=joint,driven_by,parent_link,child_link,position_mm,rotation_rad,axis where=group:gripper -->
| Joint | Driven by | Parent link | Child link | Position x, y, z (mm) | Rotation r, p, y (rad) | Axis x, y, z |
|---|---|---|---|---|---|---|
| r_joint | servo | gripper_link | r_link | -6.67, -14, 33.62 | 0.6981, -0.0135, 0.0002 | 1, -0.005, -0.007 |
| l_joint | follows r_joint, ratio -1 | gripper_link | l_link | -6.67, 14.01, 33.62 | -0.6981, -0.0135, 0.0002 | 1, 0.006, -0.006 |
| r_in_joint | follows r_joint, ratio -1 | gripper_link | r_in_link | -6.92, -4.98, 52.57 | 0.7016, -0.0135, 0.0002 | -1, 0.005, 0.007 |
| r_out_joint | follows r_joint, ratio 1 | r_in_link | r_out_link | 3, 0.14, 30.07 | -1.5721, -0.8692, 1.5723 | 0.009, -0.001, 1 |
| l_in_joint | follows r_joint, ratio -1 | gripper_link | l_in_link | -6.92, 5, 52.59 | -0.7035, -0.0135, 0.0002 | 1, 0.005, -0.007 |
| l_out_joint | follows r_joint, ratio -1 | l_in_link | l_out_link | 3, -0.17, 30 | 0.7035, -0.0006, -0.0007 | -1, 0, 0 |
| end_effector_joint | fixed | link5 | end_effector_link | 0, 0, 80 | 0, 0, 0 | does not apply |

- **r_joint:** The one gripper joint to which the model ties a servo; the other five follow it. In the drawn parts the horn of servo 24 lies on the axis of the left link, l_joint, and gear teeth pass the motion to this one. In the model the gap between the fingers is about 53 mm at 0.507 rad (the state open of the maker's motion planning settings) and about 1 mm at -0.629 rad (closed); worked out from the drawn fingers, not measured.
- **end_effector_joint:** A point in front of the wrist that the maker's motion planning uses as the tip of the arm. The maker's arm code works with another point: 166.9 mm from joint4 against 129.6 mm here.
<!-- END GENERATED -->

<details>
<summary>Limits and lengths of the seven gripper joints</summary>

<!-- BEGIN GENERATED table file=data/hardware/joints.yaml columns=joint,limit_low_rad,limit_high_rad,distance_model_mm,distance_measured_mm,known_by where=group:gripper notes=no -->
| Joint | Lowest angle, model (rad) | Highest angle, model (rad) | Link length, model (mm) | Link length, measured (mm) | Known by |
|---|---|---|---|---|---|
| r_joint | -0.66 | 0.75 | does not apply | not recorded | Hiwonder's code |
| l_joint | -0.66 | 0.75 | does not apply | not recorded | Hiwonder's code |
| r_in_joint | -0.66 | 0.75 | does not apply | not recorded | Hiwonder's code |
| r_out_joint | -0.66 | 0.75 | does not apply | not recorded | Hiwonder's code |
| l_in_joint | -0.66 | 0.75 | does not apply | not recorded | Hiwonder's code |
| l_out_joint | -0.66 | 0.75 | does not apply | not recorded | Hiwonder's code |
| end_effector_joint | does not apply | does not apply | 80.0 | not recorded | Hiwonder's code |
<!-- END GENERATED -->

</details>

### Size and mounting of boards and parts

Look here when you make a bracket or want to know whether a spare part fits. The table gives the outside size of each part and what was on it; "Hiwonder's code" means read from the
shapes of the robot model, not measured. Holes, mass and material, with the notes on each part, are in the folded table below it. Three rows stand for the lidar, because its label has not been
read. The microphone array and the USB camera are not part of the examined robot's kit.

<!-- BEGIN GENERATED table file=data/hardware/part-dimensions.yaml columns=part,size_mm,includes,known_by notes=no -->
| Part | Size (mm) | Includes | Known by |
|---|---|---|---|
| HX-35H | 45.2 x 24.7 x 36.3 | the bare servo without horns | Hiwonder's document |
| HTS-20H | 40 x 20 x 40.5 | the bare servo without horn | Hiwonder's document |
| HX-12H | 35.19 x 26.19 x 28.20 | the bare servo without horns | Hiwonder's document |
| Body | 222.8 x 167.3 x 118.6 | the hip servos, the servo under the turntable, the clamp ring of its bearing and the housing of the six-microphone array on the top plate; not the lidar, the arm or the legs | Hiwonder's code |
| Hip part of a leg | 66.1 x 41.1 x 43.6 | no servo | Hiwonder's code |
| Upper part of a leg | 91.3 x 53.0 x 43.6 | the servo that raises the leg | Hiwonder's code |
| Lower part of a leg, with the foot | 134.3 x 37.5 x 36.4 | the servo of the knee | Hiwonder's code |
| Arm, part 1 from the body | 48.0 x 48.0 x 53.1 | the servo of joint 2 | Hiwonder's code |
| Arm, part 2 from the body | 28.4 x 43.0 x 102.0 | the servo of joint 3 | Hiwonder's code |
| Arm, part 3 from the body | 28.4 x 41.0 x 101.7 | the servo of joint 4 | Hiwonder's code |
| Arm, part 4 from the body | 48.4 x 41.0 x 61.3 | the servo of joint 5; not the camera | Hiwonder's code |
| Gripper without its fingers | 33.9 x 52.9 x 56.2 | the servo of the gripper | Hiwonder's code |
| Lidar, if it is an LD19 | 38.59 x 38.59 x 33.50 | no cable | part maker's document |
| Lidar of the shape that the robot model draws: LD06 | 38.59 x 38.59 x 33.30 | no cable | part maker's document |
| Lidar, if it is an STL-19P | 54.00 x 46.29 x 35.0 | no cable | part maker's document |
| Depth camera | 76.5 x 20.7 x 21.8 | the maker's housing | Hiwonder's document |
| Bracket of the depth camera | 55.5 x 33.8 x 2.0 | the bare plate | Hiwonder's code |
| Computer module | 69.6 x 45 | the bare module without heat sink | part maker's document |
| Control board | 99.5 x 77 (64 wide at the front end); thickness not known (inferred) | not recorded | inferred |
| Processing board of the six-microphone array | 90 x 50 x 1.2 | the bare board | Hiwonder's document |
| Color camera without depth (USB) | 30 x 25 x 14 to 25 | the camera with its lens | Hiwonder's document |
| Battery pack | 70.0 x 57.0 x 19.0 (Hiwonder's code) | the bare block as drawn, without leads and plug | Hiwonder's code |
| Box under the deck, most likely a loudspeaker | 43.4 x 98.7 x 17.0 | four ears 2.6 mm thick | Hiwonder's code |
| Horn on the driven shaft, servos 5, 6, 11, 12, 17 to 23 | 19.0 diameter x 5.5 | the bare horn | Hiwonder's code |
| Horn on the support shaft, servos 5, 6, 11, 12, 17, 18 and 20 | 20.0 diameter x 5.8 | the bare horn | Hiwonder's code |
| Horn on the driven shaft, upper and lower leg servos (1 to 4, 7 to 10, 13 to 16) | 19.5 diameter x 5.0 | the bare horn | Hiwonder's code |
| Horn on the support shaft, upper and lower leg servos (1 to 4, 7 to 10, 13 to 16) | 19.5 diameter x 3.5 | the bare horn | Hiwonder's code |
| Horn on the support shaft, servos 21 and 22 | 19.4 diameter x 4.5 | the bare horn, without its ball bearing of 8 mm outer diameter | Hiwonder's code |
| Horn on the driven shaft of servo 24 | 19.2 diameter x 5.0 | the bare horn | Hiwonder's code |
| Display module | 50.0 x 20.0 x 1.7 | the bare board; the glass on it is 27.0 x 11.5 and 2 thick | Hiwonder's code |
| Housing of the six-microphone array | 109.0 x 89.8 x 22.8 | the housing with both boards | Hiwonder's code |
| Ring board of the six-microphone array | 80.0 outer and 60.0 inner diameter x 1.0 | the bare board | Hiwonder's code |
| Expansion board of the computer | 78.5 x 21.5 (14.5 wide at the end with the buttons) | the board without its header socket, whose height is not known | inferred |
<!-- END GENERATED -->

Read the row "Body" with care: its height includes the housing of the microphone array, which only the Ultimate kit has. Without it, as on the examined robot, the top plate is the highest part of the body.

<details>
<summary>Mounting holes, mass and material of the same parts, with notes</summary>

<!-- BEGIN GENERATED table file=data/hardware/part-dimensions.yaml columns=part,size_mm,mass_g,includes,mounting_holes,material,known_by -->
| Part | Size (mm) | Mass (g) | Includes | Mounting holes | Material | Known by |
|---|---|---|---|---|---|---|
| HX-35H | 45.2 x 24.7 x 36.3 | 52 (Hiwonder's document) | the bare servo without horns | four on the front and four on the back, 24.5 apart along and 20.5 apart across; 1.6 in diameter and about 5 deep, for self-tapping M2. The front pair far from the shaft differs: 20.0 apart, 2.2 wide and through the housing, for M2 x 28 (Hiwonder's document) | unknown (ask Hiwonder) | Hiwonder's document |
| HTS-20H | 40 x 20 x 40.5 | 60 | the bare servo without horn | four open slots in the ears, 10.0 apart across and 49.5 apart along, 4.5 wide (Hiwonder's document) | unknown (ask Hiwonder) | Hiwonder's document |
| HX-12H | 35.19 x 26.19 x 28.20 | 36.3 | the bare servo without horns | four, 23.0 apart across and 13.3 apart along, on the front and on the back; 1.6 in diameter (Hiwonder's document) | unknown (ask Hiwonder) | Hiwonder's document |
| Body | 222.8 x 167.3 x 118.6 | does not apply | the hip servos, the servo under the turntable, the clamp ring of its bearing and the housing of the six-microphone array on the top plate; not the lidar, the arm or the legs | does not apply | anodized aluminum alloy (Hiwonder's document) | Hiwonder's code |
| Hip part of a leg | 66.1 x 41.1 x 43.6 | does not apply | no servo | does not apply | anodized aluminum alloy (Hiwonder's document) | Hiwonder's code |
| Upper part of a leg | 91.3 x 53.0 x 43.6 | does not apply | the servo that raises the leg | does not apply | anodized aluminum alloy (Hiwonder's document) | Hiwonder's code |
| Lower part of a leg, with the foot | 134.3 x 37.5 x 36.4 | does not apply | the servo of the knee | does not apply | anodized aluminum alloy; the foot is not stated (Hiwonder's document) | Hiwonder's code |
| Arm, part 1 from the body | 48.0 x 48.0 x 53.1 | does not apply | the servo of joint 2 | does not apply | unknown (ask Hiwonder) | Hiwonder's code |
| Arm, part 2 from the body | 28.4 x 43.0 x 102.0 | does not apply | the servo of joint 3 | does not apply | unknown (ask Hiwonder) | Hiwonder's code |
| Arm, part 3 from the body | 28.4 x 41.0 x 101.7 | does not apply | the servo of joint 4 | does not apply | unknown (ask Hiwonder) | Hiwonder's code |
| Arm, part 4 from the body | 48.4 x 41.0 x 61.3 | does not apply | the servo of joint 5; not the camera | does not apply | unknown (ask Hiwonder) | Hiwonder's code |
| Gripper without its fingers | 33.9 x 52.9 x 56.2 | does not apply | the servo of the gripper | does not apply | unknown (ask Hiwonder) | Hiwonder's code |
| Lidar, if it is an LD19 | 38.59 x 38.59 x 33.50 | 47 | no cable | three through-holes of 2.5 mm in three ears, countersunk 4.46 mm wide and 2 mm deep; two of them 46.80 apart, the third midway between these and 31.92 beside their line, at the places given for the STL-19P; the version drawn in the robot model has no ears (part maker's document) | does not apply | part maker's document |
| Lidar of the shape that the robot model draws: LD06 | 38.59 x 38.59 x 33.30 | 42 | no cable | two of 2.5 mm on a diagonal of a 28.20 mm square, each at the top of a round well 4.8 wide and 11.8 deep in the underside; one blind hole of 2.5 mm, 5.8 deep, 15.70 from both middle lines, in a third corner; no ears (part maker's document) | does not apply | part maker's document |
| Lidar, if it is an STL-19P | 54.00 x 46.29 x 35.0 | 45 | no cable | three through-holes of 2.5 mm in three ears, countersunk 4.46 mm wide and 2 mm deep; two of them 46.80 apart, the third midway between these and 31.92 beside their line (part maker's document) | does not apply | part maker's document |
| Depth camera | 76.5 x 20.7 x 21.8 | unknown (measure it during the teardown) | the maker's housing | two of 3.0 mm in the rear, 45.0 apart, for the bracket; two more, 65.6 apart, hold the housing together (inferred) | does not apply | Hiwonder's document |
| Bracket of the depth camera | 55.5 x 33.8 x 2.0 | unknown (measure it during the teardown) | the bare plate | two of 3.05 mm, 45.0 apart, for the camera; two of 3.0 mm, 16.2 apart and 21.5 above the line of the others, for the arm | unknown (photograph it during the teardown) | Hiwonder's code |
| Computer module | 69.6 x 45 | unknown (measure it during the teardown) | the bare module without heat sink | does not apply | does not apply | part maker's document |
| Control board | 99.5 x 77 (64 wide at the front end); thickness not known (inferred) | unknown (measure it during the teardown) | not recorded | four of 3.2 mm at the corners of the wide part, 91.5 x 37.0 apart; two of 3.0 mm, 29.0 apart, 18.0 in front of the front pair (inferred) | does not apply | inferred |
| Processing board of the six-microphone array | 90 x 50 x 1.2 | unknown (ask Hiwonder) | the bare board | four, 2.5 in diameter, 80 x 40 apart (Hiwonder's code) | does not apply | Hiwonder's document |
| Color camera without depth (USB) | 30 x 25 x 14 to 25 | unknown (ask Hiwonder) | the camera with its lens | unknown (ask Hiwonder) | does not apply | Hiwonder's document |
| Battery pack | 70.0 x 57.0 x 19.0 (Hiwonder's code) | unknown (measure it during the teardown) | the bare block as drawn, without leads and plug | none | does not apply | Hiwonder's code |
| Box under the deck, most likely a loudspeaker | 43.4 x 98.7 x 17.0 | unknown (measure it during the teardown) | four ears 2.6 mm thick | four of 3.2 mm in the ears, 24.5 x 88.6 apart | unknown (photograph it during the teardown) | Hiwonder's code |
| Horn on the driven shaft, servos 5, 6, 11, 12, 17 to 23 | 19.0 diameter x 5.5 | does not apply | the bare horn | four on a circle of 14.0, 90 apart, 1.6 in diameter; one in the middle for the M3 screw | unknown (photograph it during the teardown) | Hiwonder's code |
| Horn on the support shaft, servos 5, 6, 11, 12, 17, 18 and 20 | 20.0 diameter x 5.8 | does not apply | the bare horn | four on a circle of 14.0, 90 apart, 1.6 in diameter; one of 6.0 in the middle for the support shaft | unknown (photograph it during the teardown) | Hiwonder's code |
| Horn on the driven shaft, upper and lower leg servos (1 to 4, 7 to 10, 13 to 16) | 19.5 diameter x 5.0 | does not apply | the bare horn | eight on a circle of 14.0, 45 apart, 1.8 in diameter, widened to 3.8; one in the middle for the M3 screw | unknown (photograph it during the teardown) | Hiwonder's code |
| Horn on the support shaft, upper and lower leg servos (1 to 4, 7 to 10, 13 to 16) | 19.5 diameter x 3.5 | does not apply | the bare horn | eight on a circle of 14.0, 45 apart, 1.8 in diameter, widened to 3.8; one of 6.3 in the middle | unknown (photograph it during the teardown) | Hiwonder's code |
| Horn on the support shaft, servos 21 and 22 | 19.4 diameter x 4.5 | does not apply | the bare horn, without its ball bearing of 8 mm outer diameter | eight on a circle of 14.0, 45 apart, 1.6 in diameter; one of 7.9 in the middle for the ball bearing | unknown (photograph it during the teardown) | Hiwonder's code |
| Horn on the driven shaft of servo 24 | 19.2 diameter x 5.0 | does not apply | the bare horn | four on a circle of 14.0, 90 apart, 2.5 in diameter; one in the middle for the M3 screw | unknown (photograph it during the teardown) | Hiwonder's code |
| Display module | 50.0 x 20.0 x 1.7 | unknown (measure it during the teardown) | the bare board; the glass on it is 27.0 x 11.5 and 2 thick | three, 4.2 in diameter, in a row 8.15 apart, 4.0 above the lower edge; the middle one is in the middle of the length | does not apply | Hiwonder's code |
| Housing of the six-microphone array | 109.0 x 89.8 x 22.8 | unknown (ask Hiwonder) | the housing with both boards | four, 4.2 in diameter, 100.0 x 48.1 apart, for M4 x 16 screws | unknown (ask Hiwonder) | Hiwonder's code |
| Ring board of the six-microphone array | 80.0 outer and 60.0 inner diameter x 1.0 | unknown (ask Hiwonder) | the bare board | six, 2.4 in diameter, on a circle of 71.4 | does not apply | Hiwonder's code |
| Expansion board of the computer | 78.5 x 21.5 (14.5 wide at the end with the buttons) | unknown (measure it during the teardown) | the board without its header socket, whose height is not known | two, 2.8 in diameter, 58 apart, in line with the header | does not apply | inferred |

- **HX-35H:** Another source says: The length 45.2 is that of the maker's 3-D model, to which the leg parts are drawn; the product page rounds it to 45.0. The user manual prints 15.2 x 24.7 x 35 mm, where 15.2 is a misprint for 45.2.
- **HTS-20H:** The ears reach 54.4 mm from end to end in the maker's 3-D model. The product page gives a mass of 58 g.
- **Body:** Worked out from the drawing of the part in the maker's robot model; not measured. Length is front to rear. It reaches 122.3 mm to the front and 100.6 mm to the rear of the origin of base_link. The maker's drawing prints 223 mm for the length. Its height runs from z -1.5 to 117.1 in base_link and ends at the housing of the microphone array, which the Advanced kit does not have: without it the top plate is the highest part, at z 94.2, and the clamp ring under the arm is at 84.6. Each plate has its own record in frame-parts.yaml.
- **Hip part of a leg, Upper part of a leg:** Worked out from the drawing of the part in the maker's robot model; not measured. The six legs are alike to about 0.1 mm.
- **Lower part of a leg, with the foot:** Worked out from the drawing of the part in the maker's robot model; not measured. From the axis of the knee to the tip of the foot it is 124.6 mm. The foot is half a ball of 18.0 mm diameter on a flat back.
- **Arm, part 1 from the body; Arm, part 2 from the body; Arm, part 3 from the body; Arm, part 4 from the body; Horn on the support shaft, servos 21 and 22; Horn on the driven shaft of servo 24:** Worked out from the drawing of the part in the maker's robot model; not measured.
- **Gripper without its fingers:** Worked out from the drawing of the part in the maker's robot model; not measured. The maker's drawing prints 96 mm for the width of the whole gripper and 55 mm for its opening.
- **Lidar, if it is an LD19:** The model of the examined lidar has not been read from its label. The size is that of the housing without ears; the drawing in the same data sheet has ears and is 54.00 x 46.29 x 34.80 mm, the same outline and the same holes as the STL-19P. The robot model draws the lidar 37.7 x 37.5 x 33.0 mm, without ears.
- **Lidar of the shape that the robot model draws: LD06:** Nobody has said that the robot carries an LD06. It stands here because the lidar drawn in the robot model has the same wells at the same places, and the deck has holes for this pattern only.
- **Lidar, if it is an STL-19P:** The holes seen from above with the front mark ahead, from the turning center: front 23.4 ahead and 8.5 to the right, rear 23.4 behind and 8.5 to the right, third 23.4 to the left. Worked out from the outline, which is drawn symmetric about the turning center. A housing with ears does not fit the robot's deck (rebuild/lidar-and-camera-integration.md).
- **Depth camera:** The camera's manufacturer gives 61 x 18 x 14.3 mm for its module without mounting wings; 69.2 mm with them; the housing that the maker sells is larger and has the module inside.
- **Bracket of the depth camera:** Read from the drawing of the part in the maker's robot model; a bracket has not been measured. How to make it is on rebuild/lidar-and-camera-integration.md.
- **Computer module:** The data sheet states these as the largest sizes.
- **Control board:** The plate of 63.0 x 90.0 mm that the robot model draws under the name of the motion sensor is not this board: its four holes, 49 x 58 mm apart, are those of the maker's general control board. Outline and places of the parts are on rebuild/control-board-circuit.md. Reasoning: Taken from the maker's photograph; the examined board has not been measured.
- **Processing board of the six-microphone array:** Not part of the examined robot's kit. The holes are worked out from the board drawn in the maker's robot model. The array has a second, ring-shaped board that carries the microphones.
- **Color camera without depth (USB):** Not part of the examined robot's kit. The maker's sheet covers three lenses, and the height depends on the lens; which one comes with the Starter kit is not stated.
- **Battery pack:** Read from the drawing in the maker's robot model; the pack itself has not been measured. The long edges are rounded with 9.5 mm. That is the shape of three round cells of 18 mm side by side. The maker's wiring video (video 3, 2:34 to 2:44) shows such a pack going in; its label says 3500 mAh. A pack of 6000 mAh may be larger. The bay would take a pack of up to 71 x 63 x 27 mm: between the flaps, in the opening of the bottom plate, and under servo 19, whose housing hangs down to z 27.4. Leads and plug need room beside it.
- **Box under the deck, most likely a loudspeaker:** Drawn in the maker's robot model, which shows the robot of the Ultimate kit with the six-microphone array. That it is a loudspeaker is concluded from the slots above it. Whether the examined robot, an Advanced kit, has one has not been checked; its voice device has a loudspeaker of its own.
- **Horn on the driven shaft, servos 5, 6, 11, 12, 17 to 23:** Worked out from the drawing of the part in the maker's robot model; not measured. The maker sells a like horn, 20.0 in diameter with holes of 2.0, with the HX-35H.
- **Horn on the support shaft, servos 5, 6, 11, 12, 17, 18 and 20:** Worked out from the drawing of the part in the maker's robot model; not measured. The maker sells one of 3.0 mm thickness with the HX-35H.
- **Horn on the driven shaft, upper and lower leg servos (1 to 4, 7 to 10, 13 to 16):** Worked out from the drawing of the part in the maker's robot model; not measured. No shop page shows a horn with eight holes for the HX-35H. The 5.0 are its whole height: the bracket lies 0.5 lower, around a raised rim of 7.1 in the middle. The holes are widened from the servo's side, so only 1.0 of metal is left around the 1.8.
- **Horn on the support shaft, upper and lower leg servos (1 to 4, 7 to 10, 13 to 16):** Worked out from the drawing of the part in the maker's robot model; not measured. The 3.5 are its whole height: the bracket lies 0.5 lower, around a raised rim of 7.3 in the middle.
- **Display module:** Worked out from the drawing of the part in the maker's robot model; not measured. The maker's display module is stated as 50 x 20 mm too.
- **Housing of the six-microphone array:** Worked out from the drawing of the part in the maker's robot model; not measured. The robot model always shows this housing, although only the Ultimate kit has it.
- **Ring board of the six-microphone array:** Worked out from the drawing of the part in the maker's robot model; not measured. Another source says: The table on page 10 of the maker's microphone lesson gives 115 x 12 x 1.2 mm, which fits a straight bar; the drawing in the same lesson shows a ring of 79.5 mm.
- **Expansion board of the computer:** Reasoning: Worked out from the maker's photograph of the board JetsonAdapter V1.0, with the 40 contacts of the header, 2.54 mm apart, as the ruler; within about 0.5 mm. That the examined robot carries this board has not been seen.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>Where each part is mounted, and the page that describes it</summary>

<!-- BEGIN GENERATED table file=data/hardware/part-dimensions.yaml columns=part,mounted,component,page,known_by notes=no -->
| Part | Where it is mounted | Component | Page | Known by |
|---|---|---|---|---|
| HX-35H | does not apply | bus-servos | [hardware/servos.md](servos.md) | Hiwonder's document |
| HTS-20H | does not apply | bus-servos | [hardware/servos.md](servos.md) | Hiwonder's document |
| HX-12H | does not apply | bus-servos | [hardware/servos.md](servos.md) | Hiwonder's document |
| Body | does not apply | body-and-legs | [hardware/mechanical.md](mechanical.md) | Hiwonder's code |
| Hip part of a leg | does not apply | body-and-legs | [hardware/mechanical.md](mechanical.md) | Hiwonder's code |
| Upper part of a leg | does not apply | body-and-legs | [hardware/mechanical.md](mechanical.md) | Hiwonder's code |
| Lower part of a leg, with the foot | does not apply | body-and-legs | [hardware/mechanical.md](mechanical.md) | Hiwonder's code |
| Arm, part 1 from the body | does not apply | arm | [hardware/mechanical.md](mechanical.md) | Hiwonder's code |
| Arm, part 2 from the body | does not apply | arm | [hardware/mechanical.md](mechanical.md) | Hiwonder's code |
| Arm, part 3 from the body | does not apply | arm | [hardware/mechanical.md](mechanical.md) | Hiwonder's code |
| Arm, part 4 from the body | does not apply | arm | [hardware/mechanical.md](mechanical.md) | Hiwonder's code |
| Gripper without its fingers | does not apply | arm | [hardware/mechanical.md](mechanical.md) | Hiwonder's code |
| Lidar, if it is an LD19 | does not apply | lidar | [hardware/lidar.md](lidar.md) | part maker's document |
| Lidar of the shape that the robot model draws: LD06 | does not apply | lidar | [hardware/lidar.md](lidar.md) | part maker's document |
| Lidar, if it is an STL-19P | does not apply | lidar | [hardware/lidar.md](lidar.md) | part maker's document |
| Depth camera | does not apply | depth-camera | [hardware/depth-camera.md](depth-camera.md) | Hiwonder's document |
| Bracket of the depth camera | does not apply | arm | [hardware/depth-camera.md](depth-camera.md) | Hiwonder's code |
| Computer module | unknown (measure it during the teardown) | computer-module | [hardware/computer.md](computer.md) | part maker's document |
| Control board | On the deck, on four standoffs of about 6 mm (4 to 9), its narrow part ahead and its battery terminal to the robot's right; in base_link the middles of its corner holes lie at x -6 and -43, y -46 and 46. (inferred) | control-board | [hardware/control-board.md](control-board.md) | inferred |
| Processing board of the six-microphone array | does not apply | six-microphone-array | [hardware/sound.md](sound.md) | Hiwonder's document |
| Color camera without depth (USB) | does not apply | usb-camera | [hardware/components.md](components.md) | Hiwonder's document |
| Battery pack | in the bay under the front half of the body, on the battery cover, between its two flaps; in base_link x -0.8 to 69.2, y -28.5 to 28.5, z 2.9 to 21.9 | battery | [hardware/power.md](power.md) | Hiwonder's code |
| Box under the deck, most likely a loudspeaker | hangs under the deck behind the battery, below its eight slots; in base_link x -48.3 to -4.9, y -49.3 to 49.3, z 16.5 to 33.5 | body-and-legs | [hardware/mechanical.md](mechanical.md) | Hiwonder's code |
| Horn on the driven shaft, servos 5, 6, 11, 12, 17 to 23 | does not apply | bus-servos | [hardware/servos.md](servos.md) | Hiwonder's code |
| Horn on the support shaft, servos 5, 6, 11, 12, 17, 18 and 20 | does not apply | bus-servos | [hardware/servos.md](servos.md) | Hiwonder's code |
| Horn on the driven shaft, upper and lower leg servos (1 to 4, 7 to 10, 13 to 16) | does not apply | bus-servos | [hardware/servos.md](servos.md) | Hiwonder's code |
| Horn on the support shaft, upper and lower leg servos (1 to 4, 7 to 10, 13 to 16) | does not apply | bus-servos | [hardware/servos.md](servos.md) | Hiwonder's code |
| Horn on the support shaft, servos 21 and 22 | does not apply | bus-servos | [hardware/servos.md](servos.md) | Hiwonder's code |
| Horn on the driven shaft of servo 24 | does not apply | bus-servos | [hardware/servos.md](servos.md) | Hiwonder's code |
| Display module | Inside the front plate, between the front legs, its long side level. Its middle is 114.4 mm ahead of, 0.2 mm to the left of and 17.6 mm above the origin of base_link. | display | [hardware/display-and-controls.md](display-and-controls.md) | Hiwonder's code |
| Housing of the six-microphone array | On the top plate, whose upper face is 94.2 mm above the origin of base_link; the middle of the ring is 38.4 mm behind that origin. | six-microphone-array | [hardware/sound.md](sound.md) | Hiwonder's code |
| Ring board of the six-microphone array | does not apply | six-microphone-array | [hardware/sound.md](sound.md) | Hiwonder's code |
| Expansion board of the computer | on the 40-pin header of the computer | expansion-board | [hardware/expansion-board.md](expansion-board.md) | inferred |
<!-- END GENERATED -->

</details>

### Mass of each link in the model

These masses are [not weights](#masses). They are listed so that you can recognize them in a program that reads the model.

<details>
<summary>Model mass of all 50 child links</summary>

<!-- BEGIN GENERATED table file=data/hardware/joints.yaml columns=joint,child_link,mass_model_g,mass_measured_g,known_by notes=no -->
| Joint | Child link | Mass, model (g) | Mass, measured (g) | Known by |
|---|---|---|---|---|
| coxa_LF_joint | coxa_LF | 8.01 | not recorded | Hiwonder's code |
| femur_LF_joint | femur_LF | 30.41 | not recorded | Hiwonder's code |
| tibla_LF_joint | tibla_LF | 32.29 | not recorded | Hiwonder's code |
| coxa_LM_joint | coxa_LM | 8.01 | not recorded | Hiwonder's code |
| femur_LM_joint | femur_LM | 30.41 | not recorded | Hiwonder's code |
| tibla_LM_joint | tibla_LM | 32.29 | not recorded | Hiwonder's code |
| coxa_LR_joint | coxa_LR | 8.01 | not recorded | Hiwonder's code |
| femur_LR_joint | femur_LR | 30.41 | not recorded | Hiwonder's code |
| tibla_LR_joint | tibla_LR | 32.29 | not recorded | Hiwonder's code |
| coxa_RF_joint | coxa_RF | 8.01 | not recorded | Hiwonder's code |
| femur_RF_joint | femur_RF | 30.41 | not recorded | Hiwonder's code |
| tibla_RF_joint | tibla_RF | 32.29 | not recorded | Hiwonder's code |
| coxa_RM_joint | coxa_RM | 8.01 | not recorded | Hiwonder's code |
| femur_RM_joint | femur_RM | 30.41 | not recorded | Hiwonder's code |
| tibla_RM_joint | tibla_RM | 32.29 | not recorded | Hiwonder's code |
| coxa_RR_joint | coxa_RR | 8.01 | not recorded | Hiwonder's code |
| femur_RR_joint | femur_RR | 30.41 | not recorded | Hiwonder's code |
| tibla_RR_joint | tibla_RR | 32.29 | not recorded | Hiwonder's code |
| end_LF_joint | end_LF | 32.29 | not recorded | Hiwonder's code |
| end_LM_joint | end_LM | 32.29 | not recorded | Hiwonder's code |
| end_LR_joint | end_LR | 32.29 | not recorded | Hiwonder's code |
| end_RF_joint | end_RF | 32.29 | not recorded | Hiwonder's code |
| end_RM_joint | end_RM | 32.29 | not recorded | Hiwonder's code |
| end_RR_joint | end_RR | 32.29 | not recorded | Hiwonder's code |
| joint1 | link1 | 19.0 | not recorded | Hiwonder's code |
| joint2 | link2 | 32.93 | not recorded | Hiwonder's code |
| joint3 | link3 | 32.93 | not recorded | Hiwonder's code |
| joint4 | link4 | 9.59 | not recorded | Hiwonder's code |
| joint5 | link5 | 1.02 | not recorded | Hiwonder's code |
| r_joint | r_link | 2.06 | not recorded | Hiwonder's code |
| l_joint | l_link | 2.19 | not recorded | Hiwonder's code |
| r_in_joint | r_in_link | 0.78 | not recorded | Hiwonder's code |
| r_out_joint | r_out_link | 3.85 | not recorded | Hiwonder's code |
| l_in_joint | l_in_link | 0.78 | not recorded | Hiwonder's code |
| l_out_joint | l_out_link | 3.85 | not recorded | Hiwonder's code |
| end_effector_joint | end_effector_link | does not apply | not recorded | Hiwonder's code |
| base_joint | base_link | 427.11 | not recorded | Hiwonder's code |
| leg_center_LF_joint | leg_center_LF | 70.7 | not recorded | Hiwonder's code |
| leg_center_LM_joint | leg_center_LM | 70.7 | not recorded | Hiwonder's code |
| leg_center_LR_joint | leg_center_LR | 70.7 | not recorded | Hiwonder's code |
| leg_center_RF_joint | leg_center_RF | 70.7 | not recorded | Hiwonder's code |
| leg_center_RM_joint | leg_center_RM | 70.7 | not recorded | Hiwonder's code |
| leg_center_RR_joint | leg_center_RR | 70.7 | not recorded | Hiwonder's code |
| lidar_link_joint | lidar_link | 38.56 | not recorded | Hiwonder's code |
| lidar_frame_joint | lidar_frame | does not apply | not recorded | Hiwonder's code |
| imu_joint | imu_link | 9.01 | not recorded | Hiwonder's code |
| camera_connect_joint | camera_connect_link | 2.9 | not recorded | Hiwonder's code |
| depth_cam_joint | depth_cam_link | 15.43 | not recorded | Hiwonder's code |
| depth_cam_joint_sim | depth_cam_frame | does not apply | not recorded | Hiwonder's code |
| gripper_joint | gripper_link | 17.5 | not recorded | Hiwonder's code |
<!-- END GENERATED -->

</details>

### Off the shelf or custom

Body, legs, arm and gripper are Hiwonder's own parts, so there is no catalog to buy them from. The maker publishes their shape in the robot model only; the table has one row for the body with its legs and one
for the arm.

<details>
<summary>Origin of the body and the arm</summary>

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,made_by,model,origin,public_design,known_by where=page:hardware/mechanical.md -->
| Name | Made by | Model | Origin | Source or design public | Known by |
|---|---|---|---|---|---|
| Body and six legs | Hiwonder | does not apply | custom (Hiwonder) | partly | Hiwonder's document |
| Arm with its gripper | Hiwonder | does not apply | custom (Hiwonder) | partly | Hiwonder's document |

- **Body and six legs:** The maker publishes the outer shape of the parts as the surface drawings of its robot model. No construction drawing or CAD file of the robot was found.
- **Arm with its gripper:** Shape published in the robot model only, as for the body.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

**Next:** [sensors](sensors.md), for what the robot perceives from the places given here, or [frame and legs](../rebuild/frame-and-legs.md), to make a part again.

## Open questions

The gap that matters most is the missing ruler: until someone measures a standing robot, the height correction and all lengths rest on the model. Materials, most weights and the place of
the boards wait for the robot to be taken apart.

<!-- BEGIN GENERATED unknowns files=data/hardware/joints.yaml,data/hardware/part-dimensions.yaml -->
**Photograph it during the teardown** (8)

- `data/hardware/part-dimensions.yaml` depth-camera-bracket, box-under-the-deck, horn-driven-hip-and-arm, horn-support-hip, horn-driven-leg, horn-support-leg, horn-support-arm, horn-gripper, material

**Measure it during the teardown** (9)

- `data/hardware/part-dimensions.yaml` depth-camera, depth-camera-bracket, computer-module, control-board, battery-pack, box-under-the-deck, display-module, expansion-board, mass g
- `data/hardware/part-dimensions.yaml` computer-module, mounted

**Ask Hiwonder** (14)

- `data/hardware/part-dimensions.yaml` hx-35h, hts-20h, hx-12h, material: of the housing; the gears are metal
- `data/hardware/part-dimensions.yaml` arm-link-1, arm-link-2, arm-link-3, arm-link-4, gripper-base, microphone-array-housing, material
- `data/hardware/part-dimensions.yaml` microphone-ring-board, usb-camera, microphone-array-housing, microphone-ring, mass g
- `data/hardware/part-dimensions.yaml` usb-camera, mounting holes
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **Off the shelf or custom:** find out which of the plates, foot tips, brackets and bearings are catalog parts; the body and the arm have one row each so far.
- TODO(teardown-photo): **Photographs and drawings:** the robot from six sides with a ruler; name the pose.
- TODO(teardown-photo): **Photographs and drawings:** one leg and the arm laid flat, straight on, with every joint axis marked and named.
- TODO(teardown-measure): **Legs:** measure the link lengths of one leg, axis to axis, and the distance from the model's foot point to the real tip.
- TODO(teardown-measure): **Arm and gripper:** measure the arm's link lengths, axis to axis.
- TODO(robot-on): **Arm and gripper:** measure the gap between the fingers with a caliper at three commanded positions of servo 24 between 450 and 700, hands out of the jaws while they move. This gives the relation between position and opening.
- TODO(teardown-measure): **Masses:** weigh one leg and the arm, whole and then in the parts that the robot model counts as links.
- TODO(teardown-measure): **Masses:** find the center of mass of the assembled robot without its battery, by balancing it on a straight edge in two directions; state the pose, and add the battery's share from its mass and position.
- TODO(teardown-measure): **Size and mounting of boards and parts:** enter in `data/hardware/part-dimensions.yaml` size, thickness, mass and mounting holes with their spacing of the control board.
- TODO(teardown-measure): **Size and mounting of boards and parts:** enter in `data/hardware/part-dimensions.yaml` size, thickness, mass and mounting holes with their spacing of the computer's carrier board, with its height including the heat sink.
- TODO(teardown-measure): **Size and mounting of boards and parts:** enter in `data/hardware/part-dimensions.yaml` measured size, thickness and mass of the expansion board (its size and holes stand there from a photograph), with its height above the header it is plugged onto.
- TODO(teardown-measure): **Size and mounting of boards and parts:** enter size, mass and mounting holes of the battery pack, the lidar, the depth camera and one servo of each model.
- TODO(teardown-measure): **Size and mounting of boards and parts:** before any board is unscrewed, measure its distances from two named edges of the body and its height, and note which way its printed text faces.
- TODO(teardown-measure): **Size and mounting of boards and parts:** enter thickness and material of each plate and of the foot tips, and the size of each kind of bearing.
- TODO(teardown-photo): **Plates, bearings and fasteners:** photograph and count the fasteners of each step, with thread, length and head.
- TODO(teardown-measure): **Plates, bearings and fasteners:** measure the diameter and spacing of the free mounting holes, from two named edges of their plate.
- TODO(saved-files): **Known limits:** enter each pose in the recordings in which parts of the robot touch each other or cover a sensor.
- TODO(teardown-measure): **Known limits:** with the battery out, move each leg joint slowly by hand, without force, and measure the angle at which it meets another part. It lies beyond the counts that the servos [have reached so far](../rebuild/commissioning-joints.md#how-far-a-joint-may-go).
- TODO(ask-maker): **The maker's robot model:** whether the STEP files or drawings of the robot's plates are available. The model was exported from them, but they are not published.
- TODO(robot-on): **Where angle zero is:** with the robot still in its default stance, measure with a ruler from the floor to the center of an upper leg servo's axis. About 95 mm means that the model's zero holds, about 70 mm the walking code's.
- TODO(robot-on): **Faults in the model:** with the robot on a stand and its feet clear, command servo 12, which drives `coxa_RM_joint`, to 0.2 rad in 2 seconds on `/servo_controller` (unit `rad`), and watch the right middle foot. Do not use the topic `/joint_controller`, which ends the servo program. Forward means that the published sign is right, rearward confirms the fault.
- TODO(robot-on): **Arm and gripper:** ask the services `/arm_kinematics/get_link` and `/arm_kinematics/get_joint_range` for the link lengths and joint ranges in use. They only read.
- TODO(teardown-measure): **Size and mounting of boards and parts:** measure the control board's outline, thickness and holes. The figures in the table are worked out from the maker's photograph. The plate that the model calls `imu_link` (63 x 90 mm, four holes 49 x 58 mm apart) is not this board.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>41 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>80 places cited</summary>

  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint joint1
  - src/driver/arm_kinematics/arm_kinematics/transform.py joint1 and joint1_map
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint joint2
  - src/driver/arm_kinematics/arm_kinematics/transform.py joint2 and joint2_map
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint joint3
  - src/driver/arm_kinematics/arm_kinematics/transform.py joint3 and joint3_map
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint joint4
  - src/driver/arm_kinematics/arm_kinematics/transform.py joint4 and joint4_map
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint joint5
  - src/driver/arm_kinematics/arm_kinematics/transform.py joint5 and joint5_map
  - src/peripherals/launch/include/ld19.launch.py product_name
  - src/simulations/rospider_description/urdf/lidar.urdf.xacro
  - src/simulations/rospider_description/urdf/lidar.urdf.xacro joint lidar_link_joint
  - src/peripherals/launch/include/aurora930.launch.py static_transform_publisher
  - src/simulations/rospider_description/urdf/depth_camera.urdf.xacro
  - src/simulations/rospider_description/urdf/depth_camera.urdf.xacro joints camera_connect_joint and depth_cam_joint
  - src/simulations/rospider_description/urdf/imu.urdf.xacro
  - src/simulations/rospider_description/urdf/imu.urdf.xacro joint imu_joint
  - src/simulations/rospider_description/urdf/rospider_description.csv, rows end_RM and end_RR
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_LF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint leg_center_LF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_LF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_LF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_LM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint leg_center_LM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_LM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_LM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_LR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint leg_center_LR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_LR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_LR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_RF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint leg_center_RF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_RF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_RF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_RM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint leg_center_RM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_RM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_RM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_RR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint leg_center_RR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_RR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_RR_joint
  - src/driver/kinematics/kinematics/kinematics.so constant at 0x48DF0
  - src/driver/kinematics/kinematics/kinematics.so constant at 0x48E00, which holds its square
  - src/driver/kinematics/kinematics/x_joint_control.py set_joint and set_multi_joints; config.py max_radians
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint end_LF_joint
  - src/driver/kinematics/kinematics/kinematics.so constant at 0x48DF8, which holds the sum of upper and lower leg, 200.53
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint end_LM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint end_LR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint end_RF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint end_RM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint end_RR_joint
  - src/driver/arm_kinematics/arm_kinematics/transform.py link1
  - src/driver/arm_kinematics/arm_kinematics/transform.py link2
  - src/driver/arm_kinematics/arm_kinematics/transform.py link3
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro joint r_joint
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro joint l_joint
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro joint r_in_joint
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro joint r_out_joint
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro joint l_in_joint
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro joint l_out_joint
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint end_effector_joint
  - src/simulations/rospider_description/meshes/body/base_link.STL
  - src/simulations/rospider_description/meshes/body/coxa_LF.STL
  - src/simulations/rospider_description/meshes/body/femur_LF.STL
  - src/simulations/rospider_description/meshes/body/tibla_LF.STL
  - src/simulations/rospider_description/meshes/arm/link1.STL
  - src/simulations/rospider_description/meshes/arm/link2.STL
  - src/simulations/rospider_description/meshes/arm/link3.STL
  - src/simulations/rospider_description/meshes/arm/link4.STL
  - src/simulations/rospider_description/meshes/arm/gripper_link.STL
  - src/simulations/rospider_description/meshes/arm/camera_connect_link.STL
  - src/simulations/rospider_description/meshes/arm/depth_cam_link.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint base_joint
  - src/simulations/rospider_description/urdf/lidar.urdf.xacro joint lidar_frame_joint
  - src/simulations/rospider_description/urdf/depth_camera.urdf.xacro joint camera_connect_joint
  - src/simulations/rospider_description/urdf/depth_camera.urdf.xacro joint depth_cam_joint
  - src/simulations/rospider_description/urdf/depth_camera.urdf.xacro joint depth_cam_joint_sim
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint gripper_joint

  </details>

- [Hiwonder's product page](https://www.hiwonder.com/products/rospider) ([details](../overview/references.md#maker-product-page)): section "Specifications"
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))

  <details>
  <summary>7 places cited</summary>

  - section 1.8.2.4, page 98
  - section 1.2.2.4, page 32
  - section 1.8.2.3
  - section 1.2.2.4, photograph of the control board
  - page 24
  - section 1.8.2.3, page 97
  - section 1.1.2

  </details>

- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2))
  - page 5
  - page 64
- [Hiwonder's manual, chapter 3](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/3_LiDAR_Course.html) ([details](../overview/references.md#maker-manual-chapter-3))
- [Hiwonder's manual, chapter 8](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/8_Robotic_Arm_Vision_Applications.html) ([details](../overview/references.md#maker-manual-chapter-8)): section 8.1.1
- [Hiwonder's manual, chapter 10](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/10_Movelt_&_Gazebo_Simulation.html) ([details](../overview/references.md#maker-manual-chapter-10))
- [Issue 1 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/issues/1) ([details](../overview/references.md#maker-code-issue-1))
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))
- [Hiwonder's computer installation guide](https://drive.google.com/drive/folders/1HM3E9xxl7PZJHqrnvMKtVOu6GwA3-yYU#ROSpider%20Controller%20Installation%20Guide.pdf) ([details](../overview/references.md#maker-control-board-installation-guide)): page 3
- [Hiwonder's simulation package](https://drive.google.com/drive/folders/14vpqxGBRmrJOEMnqXS1iwp8ipDndMqwE#simulations.zip) ([details](../overview/references.md#maker-simulation-package))
- [Hiwonder's six-microphone lesson](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#Voice%20Control%20Basic%20Lesson%20%28Ring%20Microphone%20Array%29.pdf) ([details](../overview/references.md#maker-ring-microphone-lesson))
  - page 7
  - page 10
- [Hiwonder's depth camera introduction](https://drive.google.com/drive/folders/1bd7zg2JFq-uzFDHSLXaKPBB5euOoWMF-#1%20Introduction%20to%20Deptrum%20Depth%20Camera.pdf) ([details](../overview/references.md#maker-depth-camera-introduction))
- [Hiwonder's USB camera introduction](https://drive.google.com/drive/folders/11e-FhxtnCvKmplEkv_zn7u1UKFz-VsZ3#1.%20Monocular%20Camera%20Introduction.pdf) ([details](../overview/references.md#maker-usb-camera-introduction)): page 2
- [Hiwonder's dimension drawing](https://cdn.shopify.com/s/files/1/0084/2799/5187/files/23_9e091d6f-2760-4c2a-b608-6fb70c047dba.jpg?v=1769676007) ([details](../overview/references.md#maker-dimension-drawing))
- [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([details](../overview/references.md#maker-hx-35h-user-manual)): page 4
- [HTS-20H manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view) ([details](../overview/references.md#maker-hts-20h-user-manual)): page 5
- [HX-12H manual](https://drive.google.com/file/d/1r_L8-aj1H0S94IMv0RAg3v7i0OkexT0r/view) ([details](../overview/references.md#maker-hx-12h-user-manual)): page 5
- [HX-35H product page](https://www.hiwonder.com/products/hx-35h) ([details](../overview/references.md#maker-hx-35h-product-page)): section "Specifications"
- [HX-35H 3-D model](https://drive.google.com/drive/folders/1_tpJxnGVpeM9kDzE4QAY48hutJIl4CJP#HX-35H.stp) ([details](../overview/references.md#maker-hx-35h-3d-model))
- [HTS-20H 3-D model](https://drive.google.com/drive/folders/1Jg3rr1bHqlsrXCy77NkF_iNH-kvabgvT#HTS-20H.stp) ([details](../overview/references.md#maker-hts-20h-3d-model))
- [HX-12H 3-D model](https://drive.google.com/drive/folders/18tfe3FYh8atPqspz2GA8Oftxx52cNQA0#0_DS-LH8A_stp.stp) ([details](../overview/references.md#maker-hx-12h-3d-model))
- [Hiwonder's page on the depth camera](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/1.Introduction_to_Depth_Camera.html) ([details](../overview/references.md#maker-aurora-930-introduction)): section 1.3
- [Hiwonder's guide to the camera driver](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/2.Configuration_and_Usage_in_ROS.html) ([details](../overview/references.md#maker-aurora-930-ros-guide))
- [Sister board: 3-D model](https://drive.google.com/drive/folders/1g5qMTyI8g89oh4g0G07QECDzxdjJ-Bx-#STM32.stp) ([details](../overview/references.md#maker-rrc-3d-model))
- [Hiwonder's display module manual](https://wiki.hiwonder.com/projects/OLED-Display-Module/en/latest/docs/1_OLED_Display_Module_Manual.html) ([details](../overview/references.md#maker-oled-module-manual))
- [Hiwonder's expansion board course](https://github.com/Hiwonder-docs/Jetson-Orin-Nano/blob/Offical-Version/source/docs/5_Hardware_Control_Course.md) ([details](../overview/references.md#maker-jetson-orin-nano-hardware-course)): section 5.2, photograph of the expansion board
- [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([details](../overview/references.md#nvidia-jetson-nano-module-data-sheet)): page 38
- [QMI8658A data sheet](https://www.qstcorp.com/upload/pdf/202512/13-52-25%20QMI8658A%20Datasheet%20Rev%20D.pdf) ([details](../overview/references.md#qst-qmi8658a-data-sheet))
- [SensorLib](https://github.com/lewisxhe/SensorLib/tree/v0.2.1) ([details](../overview/references.md#lewisxhe-sensorlib-source))
- [LD19 development manual](https://elecrow.com/download/product/SLD06360F/LD19_Development%20Manual_V2.3.pdf) ([details](../overview/references.md#ldrobot-ld19-development-manual))
- [LD19 data sheet](https://ws.dfrobot.com.cn/Fi2C_5ICX6v1yCkN1mJls6WYbLvt) ([details](../overview/references.md#ldrobot-ld19-data-sheet))
  - section 2.1
  - page 7
- [STL-19P data sheet](https://files.waveshare.com/wiki/D500-LiDAR-Kit/LDROBOT_STL-19P_Datasheet_EN_v1.0%281%29.pdf) ([details](../overview/references.md#ldrobot-stl-19p-data-sheet))
  - section 4.2
  - section 5.1
  - section 5.5
- [LD06 data sheet](https://www.inno-maker.com/wp-content/uploads/2020/11/LDROBOT_LD06_Datasheet.pdf) ([details](../overview/references.md#ldrobot-ld06-data-sheet))
  - page 3
  - page 6
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](../overview/references.md#ldrobot-ldlidar-ros2-source))
- [Aurora 930 specification](https://www.deptrum.com/uploads/website/2026/10/d5ca0db15257d5bbcfced93d8b3a7d96.pdf) ([details](../overview/references.md#deptrum-aurora-930-data-sheet))
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-ros2-driver-source)): src/camera_parameters.cc function PublishDepthToRgbTf
- [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([details](../overview/references.md#deptrum-aurora-900-sdk-guide))
- [Student project: robot model check](https://github.com/rospider/rospider-2nd/blob/main/docs/issues/urdf-audit.md) ([details](../overview/references.md#rospider-2nd-model-audit))
- [Student project: weighed parts](https://github.com/rospider/rospider-2nd/blob/main/docs/issues/official-urdf-mass-errors.md) ([details](../overview/references.md#rospider-2nd-model-mass-errors))
- [Second team's measurements](https://github.com/cosmo0511/hiwonder-rospider/blob/main/tasks/obstacle_rl/real/MEASURE.md) ([details](../overview/references.md#cosmo0511-rospider-measurements))
  - section 2
  - line 146

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
