<!--
title: Hazards
description: "Every known way to hurt someone or damage the robot -- also those that leave it moving out of control, each with what to do instead and how to recover."
part: overview
status: draft
order: 3
-->
# Hazards

The robot carries out a command without judging whether it is safe, and only its powered servos hold it up. A mistake
can therefore hurt someone, damage the robot or leave it walking with nobody in control. The page about a part shows
the hazards of that part; here all of them stand together, sorted by what you are about to do. Remember one thing:
a walk that was given no end goes on when your program crashes or the Wi-Fi link is lost, because nothing on the robot
stops it. Whenever a program can move the robot, put it on a stand or on the floor with room around it, and stay
within reach.

Most hazards were read from the maker's code, schematic and documents, and few were ever seen to happen. Each full text ends
with how it is known. The stop command on this page has not been tried on the robot.

If the robot is walking now, go to [if it has gone wrong](#if-it-has-gone-wrong). Know these three before you switch the
robot on for the first time:

<!-- BEGIN GENERATED hazards id=charger-while-on form=short -->
- HAZARD: Never switch the robot on while its charger is plugged in. ([full text](../hardware/power.md#charge))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

## How a command turns into a hazard

A walking command passes three programs and the control board before a leg moves, and the battery's current goes through the same
board. The [system overview](system-overview.md#how-a-walking-command-reaches-the-feet) tells what each of them does; here the question is what can
go wrong at each. In the drawing, the thick arrows are the way of the command and of the current; the dotted ones lead to the
fault or danger at that place.

```mermaid
flowchart TB
  battery[Battery] -.-> f[Short circuit or wrong plug: no fuse]
  battery == current ==> board[Control board]
  you[Your program] == command ==> walk[Walking program]
  walk == leg positions ==> servo[Servo program]
  servo == servo positions ==> driver[Board driver]
  driver ==> board
  board == commands and current ==> servos[24 servos]
  you -.-> a[It crashes: a walk without end goes on]
  driver -.-> c[A number does not fit: the driver ends, no servo obeys]
  board -.-> d[Low battery: it only beeps]
  servos -.-> e[No power, or released: the robot drops]
```

Follow one walking command. Your program sends it to the walking program (`/controller`). If the command holds a number of steps, the walk ends by itself. If it holds a velocity, or 0 steps, the walk goes on until
another command ends it, also when your program is gone.

The positions go to the servo program (`/controller_manager`), which keeps them within the range of a servo. Then the board
driver (`/ros_robot_controller`) passes them on unchecked to the control board, the maker's circuit board between the computer and the
servos. No program looks at balance, floor, obstacles or legs that hit each other. If you send a command straight to the board
driver, you skip the checks before it, and a number that does not fit ends the driver.

The control board hands the positions to the servos. They keep their last position when commands stop, but they need power to
hold it. That power comes from the battery through the same board, and by the schematic there is no fuse on its way.

This has four consequences:

- The stop is your job, so prepare it before the walk.
- A robot that stands and ignores you may have lost its board driver.
- Whatever takes away power or holding force lets the robot fall.
- No fuse limits a short circuit or a wrong plug, so take care before you touch a cable.

How this is known: Hiwonder's code and firmware file; [control layers](../api/control-layers.md#how-a-command-reaches-the-servos) has the source for
each link. The way of the current is Hiwonder's schematic; [power](../hardware/power.md#what-is-protected-and-what-is-not) has the details. That
the servos keep holding when the programs end was measured. That the robot falls without power is inferred.

## What the robot does by itself, and what it does not

So the robot protects itself very little, and it can also move without an order from your program. The table answers what happens when you do nothing; do
not count on more than it says.

| Situation | What happens by itself | Known by |
|---|---|---|
| The robot's programs start, also at every switch-on | Legs and arm move to the start pose within one second, from wherever they are. | Hiwonder's code; the motion was also observed on 2026-12-28 |
| Button `K2` of the control board is held for about 2 seconds | On the examined robot the legs then moved for about 7 seconds, although no program had ordered it: see [what the board does by itself](../software/control-board-firmware.md#what-the-board-does-by-itself). | measured, one press on 2026-12-30 |
| The battery runs low | The control board beeps, again and again, once the voltage has stayed below 9.6 V for about 10 seconds. It lowers nothing and the power stays on. The maker says to stop already below 10 V. | Hiwonder's firmware file; the 10 V are Hiwonder's document |
| A servo gets too hot, or its supply leaves the limits stored in it | That servo lets go by itself, and its joint can give way although no program told it to. After heat it works again once it has cooled below its limit. | Hiwonder's document |
| The robot's programs end | The servos keep holding: with the programs stopped, all 24 still reported their holding force on. | measured |
| Velocity commands stop arriving | Nothing. The robot walks on with the last velocity. | Hiwonder's code |
| A velocity of zero arrives | It does not end the walk: the code has no case for zero. End a walk with a `Traveling` message with `gait` 0. | Hiwonder's code |

The last two rows matter most for a program of your own. A `Traveling` message is the walking program's command for a walk, a stop or a
stance. Its field `gait` names the order in which the feet lift, but the values 0 and -2 stop the robot instead.

How this is known: the marks in the table, from the [firmware file](references.md#maker-control-board-firmware) (addresses 0x0800EFE8 to 0x0800F1FC),
[Hiwonder's manual, chapter 1](references.md#maker-manual-chapter-1) section 1.3.1.1, the
[servo bus protocol](references.md#maker-servo-bus-protocol) pages 7 and 8, two readings of all servos on 2026-12-28, and
the functions `cmd_vel` and `CmdVelGenerator` in `src/driver/controller/controller/` of
[Hiwonder's code](references.md#maker-code). The first row is `src/bringup/launch/bringup.launch.py` of the same code, and the second rests on the [joint angles recorded after `K2`](../evidence/2026-12-30-button-k2/README.md).
Except for the first row, the rows from the firmware file and the code have not been tried on the robot, and the board probably carries another version than the published file ([as examined](as-examined.md#the-control-boards-firmware-cannot-be-compared)).

## Protection you can add

What the robot does not do for you, you can do yourself. Nothing here ships with the robot. That a counted walk ends by itself was
seen on the examined robot; the rest has not been tested for this spec.

- Have the stop ready before you start, because there is no time to type once the robot walks. Type the stop command of the
  [quick start](quick-start.md#walk) into a second shell and leave it there without pressing Enter.
- Walk a counted number of steps in place of a velocity whenever you can, because such a walk ends by itself: see [walking](../api/walking.md#walk-a-few-steps).
- Test on a stand first, with the feet clear of the floor and the arm folded, because there a walk without end carries the robot nowhere.
- Watch the battery voltage in your own program and stop below 10 V. Do not wait for the beeps, because they start only below 9.6 V.

## If it has gone wrong

If something happens in spite of this, act first and look for the cause later. When the robot walks and does not stop, end the
program that sends the velocities, because its next command would start the walk again. Then send the stop in
[a shell in the container](../api/ros2-basics.md#get-a-shell), the Docker container in which the robot's programs run (not tried
on the robot):

```sh
ros2 topic pub --once /controller/traveling kinematics_msgs/msg/Traveling "{gait: 0, time: 1.0}"
```

By the code the robot finishes its step and then stands. If it walks on, the power switch is the last resort; the robot
then drops. For the other cases find what you see on the left:

| What you see | Do this first | More |
|---|---|---|
| It walks after a touch on the gamepad | Press START alone, without SELECT. Keep clear of the arm, which moves too | [gamepad](../api/using-display-and-controls.md#gamepad) |
| It walks in a mode of the phone app | Call the mode's `exit` service, then send the stop above with `gait: -2` | [start and leave a mode](../api/maker-applications.md#start-and-leave-a-mode) |
| The body went down after a posture message (topic `/controller/set_pose_euler`), and `gait` 0 does nothing | Send the stop above with `gait: -2` | [posture topic](../api/walking.md#controllerset_pose_euler-topic) |
| A joint pushes against a stop | Use the power switch at once; the robot then drops | [recover from a fault](../software/operations.md#recover-from-a-fault) |
| The robot stands but obeys nothing | Rest the body and the arm on a support, not in your hands, then start the robot's programs again. Legs and arm move to the start pose within one second | [recover from a fault](../software/operations.md#recover-from-a-fault) |
| A joint has gone limp | Support the body and the arm, and keep fingers away from the joint | [holding force](../api/servo-control.md#holding-force), [what makes a servo let go](../hardware/servos.md#what-makes-a-servo-let-go) |
| Something gets hot or smells | Unplug the charger, switch off with the body supported, and unplug the battery behind the cover on the underside | [what is protected](../hardware/power.md#what-is-protected-and-what-is-not) |

How this is known: Hiwonder's code and schematic; the full texts below name the source of each. These cases were not
provoked on the robot.

## Which hazards concern you

To avoid all this, find what you are about to do and read that section first. A critical hazard can injure someone,
damage the robot or leave it moving with nobody in control, so it stands there in full. All others are marked caution. They follow
in one line each, with their full text in a fold.

| You are about to | What is at stake |
|---|---|
| [Charge, or plug in a cable](#before-you-charge-or-plug-in-a-cable) | A destroyed computer or board, or a fire |
| [Switch off, or leave the robot standing](#before-you-switch-off-or-leave-the-robot-standing) | The robot falls |
| [Send a walk, a posture or a stored motion](#before-you-send-a-walk-a-posture-or-a-stored-motion) | A walk without end, or a sudden jump of all joints |
| [Use the maker's programs, the gamepad or spoken orders](#before-you-use-the-makers-programs-the-gamepad-or-spoken-orders) | Motion that you did not ask for |
| [Talk to the servos or the control board](#before-you-talk-to-the-servos-or-the-control-board) | Limp joints, or no servo that obeys |
| [Write firmware or a memory card](#before-you-write-firmware-or-a-memory-card) | A control board or a camera that no longer works, or a PC whose disk is erased |

## Before you charge or plug in a cable

You charge the robot before you use it, and here the danger is the wrong socket. Sockets that look alike, or may take
the same plug, carry different voltages, and by the schematic nothing on the battery side has a fuse. So charge only with the robot
switched off, and only through the round jack DC-IN on the side of the control board.

<!-- BEGIN GENERATED hazards id=charger-while-on -->
- HAZARD: **Never run the robot from its charger.** Do not switch the robot on, or leave it switched on, while the charger is plugged in. By the schematic the charger jack is joined directly to the battery and no charge control is drawn, so with the robot on the charger would also feed the servos and the computer. The maker's manual forbids use while charging. Charge with the robot switched off, unplug the charger when its light turns green, then switch on. (Known by: Hiwonder's document.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=charger-in-computer-socket -->
- HAZARD: **The battery charger may fit the computer's supply socket.** Do not plug the battery charger into the round supply socket of the computer, or into any other socket than the charger jack DC-IN of the control board. The charger gives 12.6 V. NVIDIA's data sheet allows the supply of the Jetson Nano module 5.5 V at most, so the charger can destroy the computer. By the maker's manual the charger's round plug is 5.5 mm outside, the size that the supply socket of NVIDIA's own carrier board takes. Charge only through DC-IN on the side of the control board. Feed the computer from the control board's socket 5V5A-OUT, or from a 5 V supply. To recover: If it happened, pull the plug at once and do not use the computer until its supply has been checked. Inferred from the sizes of the plugs; not tried, and the socket of this robot's computer has not been measured. (Known by: inferred.)
<!-- END GENERATED -->

The battery pack itself is a danger too, above all while it charges:

<!-- BEGIN GENERATED hazards id=lithium-pack-can-burn -->
- HAZARD: **A lithium battery pack can burn.** Do not charge or use a pack that is swollen, dented, pierced, wet, hot or below 9 V (3.0 V for each cell), do not solder to it or open it, never let its two contacts touch each other or the same piece of metal, and never leave it alone while it charges. The cells hold enough energy to burn, and a fire in them is hard to put out. By the schematic nothing in the robot limits the current of a short circuit or ends a charge, and whether the pack itself holds a protection circuit is not known. Charge it on a surface that cannot burn, away from anything that can, with the charger of the kit or one for three lithium cells in series that gives 12.6 V and ends the charge by itself, and with no more current than the maker of the pack allows. Keep a pack that is not in use in a box that cannot burn, with its contacts covered. Take a spent or damaged pack to a battery collection point, never into the household waste. To recover: If the pack smells, or gets hot while it still looks sound, pull the charger from the wall, switch the robot off with the body supported, and unplug the pack if you can do it without touching anything hot. If it hisses, smokes or swells, do not touch it: leave the room, close the door and call the fire service. (Known by: inferred.)
<!-- END GENERATED -->

The others concern the wiring of the control board. The power switch alone does not make the board dead, so unplug the battery and
the USB cable to the computer before you work on it. The socket 5V5A-OUT, named below, is the one that feeds the computer.

<!-- BEGIN GENERATED hazards id=battery-side-unprotected form=short -->
- HAZARD: By the schematic battery input, charger jack and servo sockets have no fuse, and the charger jack always carries battery voltage. ([full text](../hardware/power.md#what-is-protected-and-what-is-not))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=servo-sockets-carry-battery-voltage form=short -->
- HAZARD: By the schematic the servo sockets carry the battery's voltage, up to 12.6 V; never feed a Jetson Nano or a 5 V part from them. ([full text](../hardware/power.md#what-is-protected-and-what-is-not))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=computer-supply-socket form=short -->
- HAZARD: Plug nothing but the computer's supply cable into the socket 5V5A-OUT. ([full text](../hardware/power.md#the-computers-supply-can-rise-above-5-v))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=usb-cable-keeps-board-live form=short -->
- HAZARD: While the computer has its own supply, the USB cable keeps the control board and its servo sockets under voltage. ([full text](../hardware/power.md#what-the-data-cable-keeps-alive))
<!-- END GENERATED -->

<details>
<summary>Full text of these four hazards of the wiring</summary>

<!-- BEGIN GENERATED hazards id=battery-side-unprotected -->
- HAZARD: **The schematic shows no fuse and no polarity protection on the battery side.** Do not connect the battery the wrong way round, do not plug anything but the 12.6 V charger of the kit into the charger jack, and keep metal out of the jack and the servo sockets. In the schematic the charger jack is joined straight to the battery input, ahead of the power switch, so it is live even with the switch off. It shows no fuse and no diode between the battery and these connectors; the board's only fuse is in the 3.3 V supply. A short or a reversed battery can destroy the board or start a fire. Leave the battery's own plug as delivered. If you ever connect the leads to the board's terminal yourself, find plus with a meter first. By the schematic pin 1 of the terminal is plus and pin 2 ground; in the maker's photograph the board prints a plus sign beside the screw next to the charger jack. Unplug the battery before you work on the wiring; the power switch does not cut the battery input and the charger jack off. To recover: If something gets hot or smells, unplug the charger, switch off with the body supported, and unplug the battery. Its plug is behind the cover on the underside, held by two screws, so keep the screwdriver at hand when you work on this. Read from the schematic; the board was not opened or measured. (Known by: Hiwonder's schematic.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=servo-sockets-carry-battery-voltage -->
- HAZARD: **The servo sockets carry battery voltage.** Do not connect a Jetson Nano, a hobby servo or any other part made for 5 V to a servo socket of the control board. By the schematic the middle pin of each servo socket is the switched battery voltage. The maker's manual uses one of these sockets to supply a Jetson Orin computer, so a wiring picture for that robot must not be followed on one with a Jetson Nano. Supply the Jetson Nano from the USB-C socket marked 5V5A-OUT. (Known by: Hiwonder's schematic.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=computer-supply-socket -->
- HAZARD: **The 5 V socket for the computer may give more than 5 V to other devices.** Do not plug a phone, a power bank, a laptop or a USB-C test plug into the socket 5V5A-OUT, and do not feed power into it. By the schematic the socket's chip is one that can agree on higher voltages with a USB-C device, and it is connected to the converter it would need to raise. The socket is joined directly to the supply of the computer, and is live whenever the robot is on. It lies beside the data socket (marked UART) and looks the same. Use it only for the supply cable that came with the robot, and read the print before you plug. (Known by: inferred.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=usb-cable-keeps-board-live -->
- HAZARD: **With the switch off, the USB cable still powers the control board.** Do not work on the wiring of the servos or the control board with the USB cable to the computer plugged in, even with the power switch off. By the schematic the cable supplies the board's 5 V and 3.3 V parts. With the battery not feeding it, the board still reported 3.41 to 3.48 V on the net of the servo sockets. Switch off, unplug the battery and pull the USB cable between computer and control board. The board can also send nothing at all in this state, as it did from the evening of 2026-12-29 on. So do not take a silent board for one without voltage. (Known by: inferred.)
<!-- END GENERATED -->

</details>

## Before you switch off, or leave the robot standing

Once the charger is out and the robot is on, a standing robot is held up by its servos alone. They let go when the power goes, so
support the body and the arm before you touch the switch.

<!-- BEGIN GENERATED hazards id=servos-go-limp -->
- HAZARD: **Servos without power or holding force let the robot fall.** Do not switch the robot off, or tell a servo to release its holding force, while the robot stands unsupported or the arm is raised. Without power or holding force the joints go limp, so the body drops and the arm falls with the camera on it. Lower the robot onto a stand, or hold the body and the arm, first. Ending the robot's programs did not release the servos: with the programs stopped, all 24 servos still reported their holding force on (two readings on 2026-12-28). Legs in the air moved by at most 2 counts, half a degree, when they were released, and in the folded start pose of the arm the elbow sank by 4 to 7 degrees; neither says anything about a standing robot or a raised arm. (Known by: inferred.)
<!-- END GENERATED -->

Heat and an empty battery can have the same effect while you do nothing at all:

<!-- BEGIN GENERATED hazards id=hot-servo-lets-go form=short -->
- HAZARD: A servo that gets too hot, or whose supply leaves its limits, drops its holding force without a command. ([full text](../hardware/servos.md#what-makes-a-servo-let-go))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=low-battery-only-beeps form=short -->
- HAZARD: By the published firmware file the control board only beeps on a low battery; nothing switches off or lowers the robot. ([full text](../hardware/power.md#voltages-at-which-something-happens))
<!-- END GENERATED -->

A joint that cannot reach its place draws the most current of all, and its cable suffers first:

<!-- BEGIN GENERATED hazards id=held-joint-overheats-plug form=short -->
- HAZARD: A leg or arm joint that is held against its command can overheat its plug and wire; no fuse stops that. ([full text](../hardware/wiring.md#limits))
<!-- END GENERATED -->

<details>
<summary>Full text of these three hazards of a standing robot</summary>

<!-- BEGIN GENERATED hazards id=held-joint-overheats-plug -->
- HAZARD: **A joint that is held fast can overheat its cable.** Do not hold a joint against its command, and do not let a leg, the arm or the gripper go on pressing against a stop. By the maker's figures a blocked HX-35H or HTS-20H servo draws 3 A and a blocked leg about 9 A, while the first plug of a leg is made for about 3 A and that of the arm for about 2 A. Plug and wire get hot long before the fuse of 15 A that this spec advises would open, and the original shows no fuse at all. Move new or refitted joints one at a time and slowly, and send a joint back as soon as it no longer follows. To recover: Send the joint to a position that it can reach. If you cannot, support the body and the arm and switch the robot off. Let the plug cool, and look at it before you go on. (Known by: inferred.)
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=hot-servo-lets-go -->
- HAZARD: **A servo that is too hot or outside its voltage limits lets go.** Do not leave the robot standing for long, block a joint or keep a load on the arm without watching the servo temperatures. By the maker's protocol a servo switches its motor off when its inside is hotter than its limit, and again when its supply voltage is outside its limits. The joint then goes limp, and one leg that lets go can make a standing robot sag. Let the robot rest on its belly or on a support between runs, and read the temperatures now and then. To recover: Support the body and the arm and let the servo cool; by the protocol it works again below its limit. On 2026-12-28 the hottest servo, 19, read 66 degrees C shortly after a walk, against a stored limit of 85; servos 21 to 24 have a limit of 70. On 2026-12-31 leg servo 3 warmed from 32 to 54 in 2.5 minutes of standing. No servo was seen to let go. (Known by: Hiwonder's document.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=low-battery-only-beeps -->
- HAZARD: **By the published firmware a low battery only makes the board beep.** Do not go on when the control board beeps again and again, and do not leave the robot on without watching the battery voltage. The published firmware beeps five times when the battery has been below 9.6 V for about 10 seconds and does nothing else. The servos' own lower limit is stored as 4.5 V, far below the 10 V at which the maker's manual says to stop. A lithium battery that is emptied too far is damaged, and a robot whose supply fails drops. Stop at 10 V, as the manual says; the topic `/ros_robot_controller/battery` gives the voltage in millivolts. To recover: Set the robot on a support, switch it off and charge the battery. On 2026-12-28 the examined robot, on its battery, began to beep by itself about an hour after the start, and its owner switched it off (reported by its owner). That this was the alarm is inferred: neither the voltage nor the number of beeps was noted. The examined board probably runs another version than the published file (inferred). Do not rely on being warned. (Known by: Hiwonder's firmware file.)
<!-- END GENERATED -->

</details>

## Before you send a walk, a posture or a stored motion

When the robot moves on your command, the first danger is that it does not stop. Two commands walk without end: a velocity, even a velocity
of zero, and a walk whose number of steps is 0 or was left out.

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends -->
- HAZARD: **A velocity command makes the robot walk without end.** Do not publish to `/controller/cmd_vel` from a program that can crash or lose its connection, and do not use a velocity of zero to stop. The robot keeps walking at the last velocity it was given; nothing on the robot stops it when commands stop arriving. A message with all velocities zero is treated like any other - it keeps the walking program running, and sent to a standing robot it starts it. Walk a counted number of steps by publishing a `kinematics_msgs/msg/Traveling` message on `/controller/traveling` with `steps` above 0; that ends by itself. To recover: End the program that sends the velocity commands, then publish a `Traveling` message with `gait` 0 and `time` 1.0; by the code the robot finishes the step it is taking and then stands; `gait` -2 takes the default stance at once. A velocity command that arrives after the stop makes it walk again. Read from the code; neither the velocity command nor this stop has been tried on the robot. By the compiled leg library a velocity of zero lifts the feet in place, so the robot should step on the spot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=zero-steps-means-forever -->
- HAZARD: **Zero steps means walk until told to stop.** Do not send a `Traveling` message with a gait of 1 or 2 and `steps` 0 unless your program is certain to send the stop. `steps` 0 is the maker's value for walking without end. A message that leaves `steps` out has 0 in it. Always write `steps` in the message, with the number of steps you want; a counted command ends by itself. To recover: Publish a `Traveling` message with `gait` 0 and `time` 1.0. Read from the code; not tried on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

The others are single values or names that the robot accepts although they can tip it, lower it or make it jump. A stored motion is a
file of servo positions that the robot plays when you send its name.

<!-- BEGIN GENERATED hazards id=body-height-is-absolute form=short -->
- HAZARD: A message on `/controller/set_pose_euler` whose height is left at 0 lowers the body onto the floor. ([full text](../api/walking.md#put-the-body-in-a-posture))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=gait-3-can-tip form=short -->
- HAZARD: The undocumented gait 3 leaves the robot on two feet for part of every step. ([full text](../api/walking.md#how-the-feet-take-turns))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=stored-motion-stop-jumps form=short -->
- HAZARD: The name `stop` on `/controller/run_actionset` makes all legs and the arm jump to the start pose within 0.2 seconds. ([full text](../api/walking.md#play-a-stored-motion))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=stored-motion-of-another-robot form=short -->
- HAZARD: The stored motion `wave_and_grip` sends legs and arm to positions meant for another robot. ([full text](../api/walking.md#play-a-stored-motion))
<!-- END GENERATED -->

<details>
<summary>Full text of these four hazards of postures, gaits and stored motions</summary>

<!-- BEGIN GENERATED hazards id=body-height-is-absolute -->
- HAZARD: **A posture message without a height lowers the body to the floor.** Do not publish on `/controller/set_pose_euler` with `position.z` left at 0, and keep hands from under the body. The values are absolute, not changes, and the move takes 0.4 seconds. The standing height counts as 120 after the start and as 130 after the default stance was asked for, so 0 means about 12 cm lower. By calculation the leg program carries out about half of it, enough to set the body down, and then refuses the rest. The maker's PC program can send such a message too: it starts with a height of 0 in its memory and sends it with the first posture slider you move. Always send the full posture with the present height (120 or 130), and change the height in small steps. In the PC program move the height slider first. To recover: Send a `Traveling` message with `gait` -2 and `time` 1.0. If the robot was standing, the same message with `position.z` 120 works too; if it was walking, every posture, walk and `gait` 0 is refused until `gait` -2 comes. Read from the code and calculated; not tried on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=gait-3-can-tip -->
- HAZARD: **Gait 3 can tip the robot over.** Do not send a `Traveling` message with `gait` 3. The walking program passes the number on without a check, and in the leg library gait 3 has four of the six feet off the floor for a sixth of its cycle. Use gait 1 (ripple, four feet on the floor) or gait 2 (tripod, three feet on the floor). To recover: Publish a `Traveling` message with `gait` 0 and `time` 1.0. (Known by: inferred.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=stored-motion-stop-jumps -->
- HAZARD: **Stopping a stored motion makes all servos jump.** Do not send `stop` on `/controller/run_actionset` while a hand or an object is near the legs or the arm, or while the robot stands on a table. About half a second after the stop the program plays the stored motion `init_pose`, a single step of 0.2 seconds for all 24 servos, from wherever the joints are. Let a stored motion play to its end; look up its length before you start it, and start it only with free space around the robot. To recover: Keep clear until the robot stands still. Read from the code and the stored file; not tried on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=stored-motion-of-another-robot -->
- HAZARD: **The stored motion wave_and_grip is made for another robot.** Do not play `wave_and_grip` on `/controller/run_actionset` or in the maker's programs. The file is the same, byte for byte, as in the maker's code for the SpiderPi Pro, whose servos are numbered in another way. On the ROSpider its positions go to the wrong joints of the legs and the arm, in 41 steps over 18 seconds. Use another stored motion. To recover: Support the body and keep clear of the joints, then send the name `stop`; all servos then jump to the start pose. Read from the file; not tried on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

</details>

## Before you use the maker's programs, the gamepad or spoken orders

The maker's own programs send the same commands, and some of them move the robot as soon as they start. A launch file is a
file that starts several programs at once. An app mode is a program that the maker's phone app switches on, such as line following.

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot -->
- HAZARD: **Starting a launch file can move the robot at once.** Do not start `bringup.launch.py`, a walking example or another launch file that you have not read, while the robot stands on a table, is held in the hand or has something in reach of its legs and arm. `bringup.launch.py` also starts `init_pose`, which plays a stored motion on all servos; the walking examples begin to walk without being asked; `self_balancing_node.launch.py` with `debug:=true` takes a stance and begins to balance after about 2 seconds; the mapping launch files start the gamepad program with `slam` true, which moves the legs into another stance at once. Most of these files also start the servo and walking programs, a second time if the robot's own programs are still running. Read what the file starts, put the robot on the floor or on a support with its legs free, stop the robot's programs if the file starts them itself, and only then start it. To recover: If the robot walks, publish a `Traveling` message on `/controller/traveling` with `gait` 0 and `time` 1.0 before you end the programs. Ctrl+C ends only the programs that this launch file started, and some of the walking examples send no stop when they end that way: if the robot's own programs run as well, the robot walks on until it gets the stop. A servo keeps its last commanded position when the programs end. Read from the code. The stored motion at the start of `bringup.launch.py` was also observed on 2026-12-28; the other files were not started. (Known by: Hiwonder's code.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=app-mode-keeps-walking -->
- HAZARD: **A phone app mode can go on walking without its client.** Do not start an app mode through its `enter` and `set_running` services and then leave it without a client that watches it. The time limit of 5 seconds that ends a mode is off until the first `heartbeat` call with `true`. Line following sends no stop either when it loses the line or when the lidar sees something nearer than 0.4 m; it only stops sending new velocities, and the last one goes on. The same follows from a key pressed in its picture window during a walk: the program ends without a stop. In the hand gesture mode a second hand movement during a walk ends the timer that would have stopped the first. In the ball kicking mode one more velocity can follow the stop of `set_running` with `false`, and the `exit` after it is what ends that walk. Call the mode's `heartbeat` service with `true` at least every 2 seconds from the start, so that the mode ends by itself about 5 seconds after your program stops, and call `set_running` with `false` (`/lidar_app/set_running` takes a number instead, 0 for off) and then `exit` when you are done. `/hand_trajectory` has neither `heartbeat` nor `set_running`. To recover: Call the mode's `exit` service, then publish a `Traveling` message on `/controller/traveling` with `gait` -2 and `time` 1.0. Read from the code; not tried on the robot. That the last velocity goes on follows from the walking program, see the hazard on velocity commands. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

The gamepad and the maker's voice device, which plugs into the computer, move the robot without any program of yours. The last three
lines concern examples of the maker, which move the robot at once or can walk on when their pictures fail:

<!-- BEGIN GENERATED hazards id=gamepad-moves-robot form=short -->
- HAZARD: The gamepad is live whenever the robot's programs run; a touched stick makes the robot walk. ([full text](../api/using-display-and-controls.md#gamepad))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=voice-device-moves-robot form=short -->
- HAZARD: If the maker's voice device is plugged in, every start of the robot also starts a program that walks on spoken words. ([full text](../api/using-display-and-controls.md#spoken-orders))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=spoken-walk-loses-its-stop form=short -->
- HAZARD: With the WonderEcho Pro, the order "come here" during a spoken walk leaves the robot walking without end. ([full text](../rebuild/voice-programs.md#turning-to-the-voice))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=automatic-transport-moves-legs form=short -->
- HAZARD: The robot's copy of the example `automatic_transport` sends arm positions to leg servos as soon as it starts. ([full text](../api/maker-applications.md#examples))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=edge-examples-old-floor-distance form=short -->
- HAZARD: The examples `prevent_falling` and `cross_bridge` walk as soon as they start, and may use an old floor distance. ([full text](../api/walking.md#examples-of-the-maker-that-walk-by-themselves))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=picking-examples-blind-grip form=short -->
- HAZARD: The examples that carry a block can push the arm against the body, or walk on, when the depth picture has gaps. ([full text](../rebuild/example-programs-transport-picking.md))
<!-- END GENERATED -->

<details>
<summary>Full text of these six hazards of the gamepad, the voice and the examples</summary>

<!-- BEGIN GENERATED hazards id=gamepad-moves-robot -->
- HAZARD: **Touching the gamepad moves the robot.** Do not handle the gamepad, or leave it where something can press it, while the robot stands on a table or somebody works on it. The program `/joystick_control` starts with the robot. The left stick, and the right stick to the sides, make it walk or turn, in the arm mode too; the right stick up and down changes the body height, and the buttons walk, turn and tilt the body or move the arm. Letting go of the stick sends a velocity of zero, which by the code does not end the walk; the robot goes on stepping. Keep the gamepad switched off while you work on the robot, and put the robot on the floor before you use it. To recover: Press START alone, without SELECT. By the code it sends the default stance and also moves the arm to its start position within a second, so keep hands clear of the arm. Read from the code; the sticks and buttons were not tried on the examined robot. The maker's manual (chapter 1, section 1.3.5) describes the controls. (Known by: Hiwonder's code.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=voice-device-moves-robot -->
- HAZARD: **With a voice device plugged in the robot walks on spoken words.** Do not leave the maker's voice device plugged in while the robot stands on a table or somebody works on it. The start-up program looks for the device `/dev/ring_mic` and, if it is there, starts the voice control for walking. An order makes the robot walk or turn for about 4 seconds, or dance. With the English firmware that the maker publishes for the WonderEcho Pro the words may not match: by the maker's table "stop tracking" sends the number that this program takes for "move right". Unplug the voice device when you do not use it. Try each word first with free floor on all sides. To recover: Unplug the device. By the code a walk ends by itself after about 4 seconds; a `Traveling` message on `/controller/traveling` with `gait` -2 and `time` 1.0 ends it sooner. Read from the code and the maker's table; the examined robot has no voice device. Which voice programs start depends on the setting `MIC_TYPE`. Which firmware a delivered WonderEcho Pro holds is not known. (Known by: Hiwonder's code.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=spoken-walk-loses-its-stop -->
- HAZARD: **A spoken walk can lose its stop.** Do not say "come here" to a robot with the WonderEcho Pro, and do not end the program `voice_control_move.py` while the robot walks on a spoken order. The WonderEcho Pro reports no direction. The order "come here" needs one, so the part of the program that obeys and stops ends with an error, while the program itself seems to run on. A walk begun less than 4 seconds before is then never stopped, and later orders do nothing. Ending the program during a walk has the same effect, because it sends no stop. Use the other seven orders, and wait for the end of a walk before you end the program. To recover: End the voice programs, then publish a `Traveling` message on `/controller/traveling` with `gait` -2 and `time` 1.0. Then start the voice programs again. Read from the code; not tried. (Known by: Hiwonder's code.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=automatic-transport-moves-legs -->
- HAZARD: **The example automatic_transport moves leg servos as if they were an arm.** Do not start `automatic_transport.launch.py`, `transport_dietitianl.launch.py` or `vllm_transport_dietitianl.launch.py` as delivered on the examined robot. Its program was written for another of the maker's robots, whose arm has servos 1 to 5 and 10. On the ROSpider these are leg servos, and it moves them at the start without being asked, so a standing robot can fall over. It also sends a velocity of zero at the start, which by the walking code sets the legs stepping. Use the version in the maker's public code, which moves servos 19 to 24. It too moves the arm at once when it starts, and it drives the robot by velocity commands; it was not run either. To recover: End the program, support the body, then publish a `Traveling` message on `/controller/traveling` with `gait` -2 and `time` 2.0. Read from the code; not tried on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=edge-examples-old-floor-distance -->
- HAZARD: **The examples for edges and bridges walk at once and may misjudge the edge.** Do not start `prevent_falling.launch.py` or `cross_bridge.launch.py` near a real edge before you have compared the floor distance they load with the real one. Both take a floor that differs by more than 4 cm from their stored distance for an edge, and walk by velocity commands without being asked. A calibration with `debug:=true` holds only until the program ends, because it is saved in a file that the next start does not load. If the camera's pictures stop arriving, the programs send nothing new and the last velocity goes on. Try them first on a floor without an edge, with somebody beside the robot. Copy the measured distance into the file that is loaded (see the known problem on floor calibrations), and restart the camera program if pictures get fewer. To recover: End the example with Ctrl+C, because it sends new velocities as long as it runs. If the robot still walks, publish a `Traveling` message on `/controller/traveling` with `gait` 0 and `time` 1.0. Read from the code; neither example was run on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=picking-examples-blind-grip -->
- HAZARD: **The picking examples can grip into the robot itself or walk on blindly.** Do not start `automatic_pick.launch.py`, `intelligent_pick.launch.py` or the transport launch files of the package example unattended, near an edge, or with fingers near the arm. If no distance is measured at the wanted pixel, the arm is sent to the last place, which before the first grip is its own foot. If the depth pictures stop for a second, the part that steers the robot ends and the legs go on at the last velocity. They also go on when the color pictures stop. Stay beside the robot on a clear floor, and check first that the depth picture shows values at the block. To recover: Press Ctrl+C in the terminal of the launch file, which ends the walking and servo programs too, and support the robot. If the arm presses against the body, hold the robot and switch it off. Read from the code; not tried. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

</details>

## Before you talk to the servos or the control board

A program of yours can also go past the walking and servo programs, but there nearly all checks end. One request can end the board
driver, through which all 24 servos are commanded; the texts below also call it the servo driver, or the program that drives every
servo. And one setting does the opposite of its name.

<!-- BEGIN GENERATED hazards id=servo-state-request-ends-driver -->
- HAZARD: **Requests for servo state can end the program that drives every servo.** Do not call the service `/ros_robot_controller/pwm_servo/get_state` at all, and do not call `/ros_robot_controller/bus_servo/get_state` with `get_voltage` or `get_torque_state` set. Each of these raises an error that nothing catches, and the error ends the node through which all 24 servos are commanded. The robot's other programs run on, and nothing starts the node again. Read servos through the control board with the robot's programs stopped: support the body and the arm, stop the programs, then open the control board's port only with RTS and DTR off. If you must ask through ROS, ask `bus_servo/get_state` only for ID, position, offset, temperature and limits, one servo at a time: by the code even these can end the node (a position below 0, which a limp leg of the examined robot did report, does not fit the reply's unsigned field) or block it for good (it waits for each servo's reply without a time limit). For the supply voltage use the battery report. To recover: Rest the body and the arm on a support, not in your hands, then start the robot's programs again or switch the robot off and on; legs and arm then move to the start pose within one second. Read from the code; deliberately not tried on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=enable-torque-releases-servo -->
- HAZARD: **Asking to enable the holding force releases the servo.** Do not send `enable_torque` with the value 1 (`[1, 1]`) on `/ros_robot_controller/bus_servo/set_state`, or call `bus_servo_enable_torque(id, True)`, for a servo that carries weight. The maker's library sends command 0x0B for "enable", and on the examined robot 0x0B released every servo that got it. A leg or arm joint goes limp, and the robot or the arm drops. The value 0 (command 0x0C) makes a servo hold. In the message that is `[1, 0]`: the first number says that the field is to be used, the second is the value; `[0, 0]` does nothing. Before you rely on the message, try both values on the empty gripper, servo 24, with the robot resting on a support. To recover: Support the body and the arm, keep fingers away from the joint, then send the value 0 (`[1, 0]`) to the same servo. Two servos that had hardly moved since their release stayed where they were; whether one that was turned away jumps back to its last commanded position is not known. What 0x0B and 0x0C do was measured on 2026-12-30, with packets that another program than the maker's sent to the control board. That the ROS field and the library call send them is read from the code; neither was run. The published firmware file and the maker's protocol documents agree with the measurement. One of the maker's files says the opposite: in the program `servo_tool` the function that is to free a servo sends the value 0. Nothing in that program calls it; the same function in the program `actionset_editor`, which is called, sends 1. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

Of the others, the first two end the board driver in the same way. The third can stop the control board itself, and the
fourth changes what the servos store. The fifth concerns one single position, which a servo accepts although it can spoil the gripper:

<!-- BEGIN GENERATED hazards id=servo-message-out-of-range form=short -->
- HAZARD: A servo number above 255, an offset outside -128 to 127 or a list that is too short ends the program that drives every servo. ([full text](../api/servo-control.md#settings-that-a-servo-keeps))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=beep-time-out-of-range form=short -->
- HAZARD: A time below 0 or above 65.535 seconds sent to the buzzer or the light ends the program that drives every servo. ([full text](../api/using-display-and-controls.md#buzzer))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=serial-port-reset-lines form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](../api/control-board-serial-protocol.md#link-settings))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=servo-id-write-reaches-all form=short -->
- HAZARD: Writing a servo ID to the broadcast address 254 gives every connected servo that ID. ([full text](../hardware/servos.md#replace-a-servo))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=gripper-opens-too-far form=short -->
- HAZARD: Do not send the gripper, servo 24, above 700 counts, although the servo accepts 800. ([full text](../api/manipulator.md#opening-and-closing-the-gripper))
<!-- END GENERATED -->

<details>
<summary>Full text of these five hazards of the board driver, the serial port, the servo IDs and the gripper</summary>

<!-- BEGIN GENERATED hazards id=gripper-opens-too-far -->
- HAZARD: **The gripper can open so far that its gears part.** Do not command servo 24 to more than 700 counts, neither in a test nor to find its end. By the robot model the last teeth of the two gear links leave each other when the links stand about 100 degrees from straight ahead. The servo's own upper limit of 800 can turn them that far, and on the examined robot nothing in the gripper stopped the servo before it, so neither protects the gripper. The right finger is then no longer driven, and the teeth can meet again in a wrong place. Stay between 450 and 700, the positions that the maker's programs use. To find the closed end go down in steps of 10 and stop when the servo no longer follows. To recover: Rest the body and the arm on a support, switch the robot off, and turn both gear links by hand to the same angle before their teeth meet again. The parting of the teeth is worked out from the robot model. On the examined robot servo 24 went to 799 counts once and to 791 twice on 2026-12-31, with empty jaws and under another program than the maker's, and followed its orders back. Whether both fingers moved together up there was not looked at. (Known by: inferred.)
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servo-message-out-of-range -->
- HAZARD: **A servo message with a value out of range can end the servo driver.** Do not publish on `/ros_robot_controller/bus_servo/set_position` or `/ros_robot_controller/bus_servo/set_state` with a servo number above 255, and on `set_state` not with an `offset` outside -128 to 127, a `max_temperature_limit` above 127 or a list that holds fewer numbers than its field needs (such as a single 1 for `position`). Nothing checks the values. One that does not fit its byte, or that is missing, raises an error that nothing catches, and the error ends the node through which all 24 servos are commanded. Move servos through `/servo_controller`. If you must use these two topics, check every number and the length of every list in your own program before you publish. To recover: Rest the body and the arm on a support, not in your hands, then start the robot's programs again; legs and arm then move to the start pose within one second. Read from the code; not tried on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=beep-time-out-of-range -->
- HAZARD: **A beep or light time out of range can end the servo driver.** Do not publish on `/ros_robot_controller/set_buzzer` or `/ros_robot_controller/set_led` with an `on_time` or `off_time` below 0 or above 65.535. The time is packed as milliseconds into two bytes; a number that does not fit raises an error that nothing catches, and the error ends the node through which all 24 servos are commanded. Keep both times between 0 and 65 seconds. For a longer signal send `repeat` with a larger count. To recover: Rest the body and the arm on a support, not in your hands, then start the robot's programs again; legs and arm then move to the start pose within one second. Read from the code; not tried on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=serial-port-reset-lines -->
- HAZARD: **Opening the control board's serial port carelessly can stop the board.** Do not open `/dev/rrc` with the RTS line switched on, and do not read from it while the maker's driver node is running. By the schematic, RTS switched on while DTR is off holds the microcontroller in reset and selects its bootloader, so its firmware may not start again; and two programs that read one port take bytes from each other. Stop the robot's programs first, then set RTS off and DTR off before opening the port, as the maker's library does. After a normal start a second program holds the port too: `button_scan.service` on the computer, which the container's stop script does not end. By its code it only writes (the beep of KEY1 and KEY2), so it does not take replies away; stop it as well if you need the port alone. KEY1 and KEY2 do nothing until it runs again. To recover: Support the body and the arm, then press the button RST on the control board, or switch the robot off, pull the USB cable between computer and control board, and switch on again. Pull the cable too, because it alone can keep the board under power. Look for the board's reports with the switch on, because on USB power alone it can stay silent. Read from the schematic; the failure was not provoked on the robot. On 2026-12-30 another program than the maker's opened the port 100 times while all servos held, and switched both lines off with one call directly after each opening: no reset, and no servo let go. RTS on with DTR off was not tried while the servos had power. (Known by: Hiwonder's schematic.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=servo-id-write-reaches-all -->
- HAZARD: **One wrong ID write can give many servos the same ID.** Do not write an ID to address 254, and do not press "Default" in the maker's program `servo_tool`, while more than one servo is connected. All servos share one bus and every one that is addressed obeys and stores the ID. The button "Default" writes ID 1 to address 254 and asks for the ID. If the answer is 1, it stores for ID 1 an offset of 0, position limits of 0 to 1000, voltage limits of 4.5 to 14 V and a temperature limit of 85, and moves to 500 at full speed; every servo that took ID 1 obeys. With several servos their answers may collide, and then the program stops after the ID. Every servo of the examined robot has an offset of its own, servo 19 and servos 21 to 24 have narrower position limits (the gripper, 24, has 380 to 800), and 21 to 24 a temperature limit of 70. Servos with equal IDs cannot be told apart again without unplugging them. Connect only the one servo whose ID you want to change, with the robot supported, and address it by its present ID. To recover: Connect the servos one at a time and write each its own ID, offset and limits again. Note them down before you change anything. Read from the code; not tried on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

</details>

## Before you write firmware or a memory card

A program that writes a memory card can hit the wrong disk, so read this before you write one:

<!-- BEGIN GENERATED hazards id=disk-program-erases-wrong-disk -->
- HAZARD: **A program that writes a disk erases the disk you name.** Do not start a program that writes an image, changes a partition or enlarges a file system before you have proved which device name belongs to the memory card. Such a program asks for a device name such as `/dev/sdb` and does not know which disk you meant. The names can change each time a disk is plugged in, and what was overwritten cannot be brought back. Do it on a PC and never on the robot, whose system runs from its card. Unplug every other external disk. Run `lsblk -o NAME,SIZE,MODEL,TRAN,MOUNTPOINT` without the card and again with it: the device that is new and has the size of the card is the right one. Unmount its partitions, and look once more just before you press Enter. To recover: Stop the program at once with Ctrl+C and do not restart that computer. What was written over is lost and must come from a backup; the rest can sometimes be saved. A card can simply be written again. (Known by: inferred.)
<!-- END GENERATED -->

Deepest of all lies the firmware, the program inside a part. A wrong file or a write that fails can take the part out of use, and you do
not need new firmware to program the robot. So leave both of these alone:

<!-- BEGIN GENERATED hazards id=flashing-control-board form=short -->
- HAZARD: Do not write firmware to the control board, not even the file that the maker publishes for the ROSpider. ([full text](../hardware/control-board.md#firmware-start-up-mode-and-recovery))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=camera-firmware-parameter form=short -->
- HAZARD: The depth camera's parameter `update_file_path` makes its driver write that file into the camera as firmware. ([full text](../hardware/depth-camera.md#settings))
<!-- END GENERATED -->

<details>
<summary>Full text of these two hazards of firmware</summary>

<!-- BEGIN GENERATED hazards id=flashing-control-board -->
- HAZARD: **Writing firmware to the control board can leave the robot without servo control.** Do not write any firmware file to the ROSpider's control board, neither the published ROSpiderControllerM4.hex nor a file from the maker's control board tutorial or for another of its robots. The published file is probably not the version that the examined board runs. It reads the fields of a move command in other places than the maker's library on the robot writes them, so with that file the robot's own programs could send servos to wrong positions. The files for the sister boards use another serial port to the computer. A write replaces what the board holds now, and while the board restarts, or if writing fails, nothing commands the servos. Leave the firmware as it is. If it must be written, support the body and the arm, read out the chip's present content, keep that copy, and write back only that. The chip may be protected against reading, and taking the protection off erases its content; if it cannot be read out, write nothing and ask Hiwonder which file fits your board. To recover: The microcontroller's own bootloader should stay usable after a failed write (hold BOOT, press and release RST); write back the copy that you saved. Without a copy ask Hiwonder for the file that fits your board; the published file is no safe substitute. How sure this is: that the examined board runs another version is inferred from its answers on 2026-12-28. Reading out and writing back were not tried on it, and whether it is protected against reading is not known. (Known by: inferred.)
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=camera-firmware-parameter -->
- HAZARD: **A camera parameter writes firmware into the camera.** Do not set the parameter `update_file_path` of the depth camera's driver. With any text in it the driver sends that file to the camera as a firmware update at the start and then exits. A wrong file or a lost supply can make the camera unusable. Leave it empty, as the maker's launch file does. (Known by: inferred.)
<!-- END GENERATED -->

</details>

## Reference

If you know the part and not the act, look here. The table lists every hazard by name, and the page in its row describes the part or
interface concerned.

<!-- BEGIN GENERATED table file=data/hazards.yaml columns=title,severity,page,known_by notes=no -->
| Title | Severity | Page | Known by |
|---|---|---|---|
| Never run the robot from its charger | critical | [hardware/power.md](../hardware/power.md) | Hiwonder's document |
| A velocity command makes the robot walk without end | critical | [api/walking.md](../api/walking.md) | Hiwonder's code |
| Zero steps means walk until told to stop | critical | [api/walking.md](../api/walking.md) | Hiwonder's code |
| Requests for servo state can end the program that drives every servo | critical | [api/servo-control.md](../api/servo-control.md) | Hiwonder's code |
| Opening the control board's serial port carelessly can stop the board | caution | [api/control-board-serial-protocol.md](../api/control-board-serial-protocol.md) | Hiwonder's schematic |
| Servos without power or holding force let the robot fall | critical | [api/servo-control.md](../api/servo-control.md) | inferred |
| Asking to enable the holding force releases the servo | critical | [api/servo-control.md](../api/servo-control.md) | Hiwonder's code |
| A limp joint beyond its stored limits moves even when it is ordered to the place where it lies | caution | [api/servo-control.md](../api/servo-control.md) | measured |
| Starting a launch file can move the robot at once | critical | [api/ros2-launch-files.md](../api/ros2-launch-files.md) | Hiwonder's code |
| A phone app mode can go on walking without its client | critical | [api/maker-applications.md](../api/maker-applications.md) | Hiwonder's code |
| A posture message without a height lowers the body to the floor | caution | [api/walking.md](../api/walking.md) | Hiwonder's code |
| Gait 3 can tip the robot over | caution | [api/walking.md](../api/walking.md) | inferred |
| Touching the gamepad moves the robot | caution | [api/using-display-and-controls.md](../api/using-display-and-controls.md) | Hiwonder's code |
| The example automatic_transport moves leg servos as if they were an arm | caution | [api/maker-applications.md](../api/maker-applications.md) | Hiwonder's code |
| A servo that is too hot or outside its voltage limits lets go | caution | [hardware/servos.md](../hardware/servos.md) | Hiwonder's document |
| One wrong ID write can give many servos the same ID | caution | [hardware/servos.md](../hardware/servos.md) | Hiwonder's code |
| By the published firmware a low battery only makes the board beep | caution | [hardware/power.md](../hardware/power.md) | Hiwonder's firmware file |
| Holding button K2 on the control board can make the legs move | caution | [software/control-board-firmware.md](../software/control-board-firmware.md) | measured |
| The schematic shows no fuse and no polarity protection on the battery side | caution | [hardware/power.md](../hardware/power.md) | Hiwonder's schematic |
| The battery charger may fit the computer's supply socket | critical | [hardware/power.md](../hardware/power.md) | inferred |
| The servo sockets carry battery voltage | caution | [hardware/power.md](../hardware/power.md) | Hiwonder's schematic |
| The 5 V socket for the computer may give more than 5 V to other devices | caution | [hardware/power.md](../hardware/power.md) | inferred |
| With the switch off, the USB cable still powers the control board | caution | [hardware/power.md](../hardware/power.md) | inferred |
| Writing firmware to the control board can leave the robot without servo control | caution | [hardware/control-board.md](../hardware/control-board.md) | inferred |
| A beep or light time out of range can end the servo driver | caution | [api/using-display-and-controls.md](../api/using-display-and-controls.md) | Hiwonder's code |
| A servo message with a value out of range can end the servo driver | caution | [api/servo-control.md](../api/servo-control.md) | Hiwonder's code |
| Stopping a stored motion makes all servos jump | caution | [api/walking.md](../api/walking.md) | Hiwonder's code |
| The stored motion wave_and_grip is made for another robot | caution | [api/walking.md](../api/walking.md) | Hiwonder's code |
| The examples for edges and bridges walk at once and may misjudge the edge | caution | [api/walking.md](../api/walking.md) | Hiwonder's code |
| With a voice device plugged in the robot walks on spoken words | caution | [api/using-display-and-controls.md](../api/using-display-and-controls.md) | Hiwonder's code |
| A camera parameter writes firmware into the camera | caution | [hardware/depth-camera.md](../hardware/depth-camera.md) | inferred |
| The picking examples can grip into the robot itself or walk on blindly | caution | [rebuild/example-programs-transport-picking.md](../rebuild/example-programs-transport-picking.md) | Hiwonder's code |
| The gripper can open so far that its gears part | caution | [api/manipulator.md](../api/manipulator.md) | inferred |
| A spoken walk can lose its stop | caution | [rebuild/voice-programs.md](../rebuild/voice-programs.md) | Hiwonder's code |
| A lithium battery pack can burn | critical | [hardware/power.md](../hardware/power.md) | inferred |
| A joint that is held fast can overheat its cable | caution | [hardware/wiring.md](../hardware/wiring.md) | inferred |
| A program that writes a disk erases the disk you name | critical | [rebuild/computer-system-image.md](../rebuild/computer-system-image.md) | inferred |
<!-- END GENERATED -->

<details>
<summary>Every hazard in one line, with a link to its full text</summary>

<!-- BEGIN GENERATED hazards form=short -->
- HAZARD: Never switch the robot on while its charger is plugged in. ([full text](../hardware/power.md#charge))
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
- HAZARD: A walking command with 0 steps also walks without end. ([full text](../api/walking.md#choose-the-values-of-a-counted-walk))
- HAZARD: Asking through ROS for a servo's voltage or torque state ends the program that drives all 24 servos. ([full text](../api/servo-control.md#ask-a-servo-where-it-really-is))
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](../api/control-board-serial-protocol.md#link-settings))
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
- HAZARD: Setting `enable_torque` to 1 makes the servo go limp; the name is the wrong way round. ([full text](../api/servo-control.md#holding-force))
- HAZARD: A limp joint that lies beyond the limits stored in its servo turns to the limit by itself as soon as it is ordered to the place where it lies. ([full text](../api/servo-control.md#take-hold-again-without-a-jump))
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
- HAZARD: A running app mode (line following and others) keeps the robot walking if the program or phone that started it disappears. ([full text](../api/maker-applications.md#start-and-leave-a-mode))
- HAZARD: A message on `/controller/set_pose_euler` whose height is left at 0 lowers the body onto the floor. ([full text](../api/walking.md#put-the-body-in-a-posture))
- HAZARD: The undocumented gait 3 leaves the robot on two feet for part of every step. ([full text](../api/walking.md#how-the-feet-take-turns))
- HAZARD: The gamepad is live whenever the robot's programs run; a touched stick makes the robot walk. ([full text](../api/using-display-and-controls.md#gamepad))
- HAZARD: The robot's copy of the example `automatic_transport` sends arm positions to leg servos as soon as it starts. ([full text](../api/maker-applications.md#examples))
- HAZARD: A servo that gets too hot, or whose supply leaves its limits, drops its holding force without a command. ([full text](../hardware/servos.md#what-makes-a-servo-let-go))
- HAZARD: Writing a servo ID to the broadcast address 254 gives every connected servo that ID. ([full text](../hardware/servos.md#replace-a-servo))
- HAZARD: By the published firmware file the control board only beeps on a low battery; nothing switches off or lowers the robot. ([full text](../hardware/power.md#voltages-at-which-something-happens))
- HAZARD: On the examined robot the legs moved for about 7 seconds after button `K2` of the control board was held for about 2 seconds; no program had ordered it. ([full text](../software/control-board-firmware.md#what-the-board-does-by-itself))
- HAZARD: By the schematic battery input, charger jack and servo sockets have no fuse, and the charger jack always carries battery voltage. ([full text](../hardware/power.md#what-is-protected-and-what-is-not))
- HAZARD: Never plug the 12.6 V battery charger into the round supply socket of the computer; that input is made for 5 V. ([full text](../hardware/power.md#charge))
- HAZARD: By the schematic the servo sockets carry the battery's voltage, up to 12.6 V; never feed a Jetson Nano or a 5 V part from them. ([full text](../hardware/power.md#what-is-protected-and-what-is-not))
- HAZARD: Plug nothing but the computer's supply cable into the socket 5V5A-OUT. ([full text](../hardware/power.md#the-computers-supply-can-rise-above-5-v))
- HAZARD: While the computer has its own supply, the USB cable keeps the control board and its servo sockets under voltage. ([full text](../hardware/power.md#what-the-data-cable-keeps-alive))
- HAZARD: Do not write firmware to the control board, not even the file that the maker publishes for the ROSpider. ([full text](../hardware/control-board.md#firmware-start-up-mode-and-recovery))
- HAZARD: A time below 0 or above 65.535 seconds sent to the buzzer or the light ends the program that drives every servo. ([full text](../api/using-display-and-controls.md#buzzer))
- HAZARD: A servo number above 255, an offset outside -128 to 127 or a list that is too short ends the program that drives every servo. ([full text](../api/servo-control.md#settings-that-a-servo-keeps))
- HAZARD: The name `stop` on `/controller/run_actionset` makes all legs and the arm jump to the start pose within 0.2 seconds. ([full text](../api/walking.md#play-a-stored-motion))
- HAZARD: The stored motion `wave_and_grip` sends legs and arm to positions meant for another robot. ([full text](../api/walking.md#play-a-stored-motion))
- HAZARD: The examples `prevent_falling` and `cross_bridge` walk as soon as they start, and may use an old floor distance. ([full text](../api/walking.md#examples-of-the-maker-that-walk-by-themselves))
- HAZARD: If the maker's voice device is plugged in, every start of the robot also starts a program that walks on spoken words. ([full text](../api/using-display-and-controls.md#spoken-orders))
- HAZARD: The depth camera's parameter `update_file_path` makes its driver write that file into the camera as firmware. ([full text](../hardware/depth-camera.md#settings))
- HAZARD: The examples that carry a block can push the arm against the body, or walk on, when the depth picture has gaps. ([full text](../rebuild/example-programs-transport-picking.md))
- HAZARD: Do not send the gripper, servo 24, above 700 counts, although the servo accepts 800. ([full text](../api/manipulator.md#opening-and-closing-the-gripper))
- HAZARD: With the WonderEcho Pro, the order "come here" during a spoken walk leaves the robot walking without end. ([full text](../rebuild/voice-programs.md#turning-to-the-voice))
- HAZARD: A shorted, damaged, overcharged or wrongly charged lithium battery pack can catch fire. ([full text](../hardware/power.md#charge))
- HAZARD: A leg or arm joint that is held against its command can overheat its plug and wire; no fuse stops that. ([full text](../hardware/wiring.md#limits))
- HAZARD: A program that writes a card image or changes a partition erases whatever disk you name, also the one your PC runs from. ([full text](../rebuild/computer-system-image.md#write-the-card))
<!-- END GENERATED -->

</details>

<details>
<summary>The sources of every hazard: documents, places in the code and readings</summary>

<!-- BEGIN GENERATED hazards form=evidence -->
- **Never run the robot from its charger:** [maker-manual-chapter-1](references.md#maker-manual-chapter-1) section 1.3.1; [maker-schematic](references.md#maker-schematic) sheet 2, power input
- **A velocity command makes the robot walk without end:** [maker-code](references.md#maker-code) src/driver/controller/controller/step_controller.py, function cmd_vel; [maker-code](references.md#maker-code) src/driver/controller/controller/move_controller.py, function set_traveling_callback; [maker-code](references.md#maker-code) src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
- **Zero steps means walk until told to stop:** [maker-code](references.md#maker-code) src/driver/controller/controller/step_controller.py, function set_step_mode_base
- **Requests for servo state can end the program that drives every servo:** [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions get_bus_servo_state and get_pwm_servo_state; [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_read_position and bus_servo_read_and_unpack (and the two functions called that do not exist); [maker-code](references.md#maker-code) src/driver/ros_robot_controller_msgs/msg/BusServoState.msg; [maker-code-pull-request-3](references.md#maker-code-pull-request-3) (open, not merged); [ros2-rclpy-source](references.md#ros2-rclpy-source) rclpy/rclpy/executors.py, class SingleThreadedExecutor (an error in a service's program is raised again and ends the node); [evidence/2026-12-30-servo-holding/limp-legs.txt](../evidence/2026-12-30-servo-holding/limp-legs.txt); [evidence/2026-12-31-servo-limits/limp-joints.txt](../evidence/2026-12-31-servo-limits/limp-joints.txt)
- **Opening the control board's serial port carelessly can stop the board:** [maker-schematic](references.md#maker-schematic) sheet 1, serial download circuit and buttons; [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board; robot:/home/ubuntu/wifi_manager/button_scan.py; robot:/home/ubuntu/.stop_ros.sh inside the container; [evidence/2026-12-30-control-board-timing/opening-the-port.txt](../evidence/2026-12-30-control-board-timing/opening-the-port.txt)
- **Servos without power or holding force let the robot fall:** pending: two readings of all servos through the control board on 2026-12-28; [evidence/2026-12-30-servo-holding/release-and-hold.txt](../evidence/2026-12-30-servo-holding/release-and-hold.txt); [evidence/2026-12-30-arm-servos-released/releases.csv](../evidence/2026-12-30-arm-servos-released/releases.csv)
- **Asking to enable the holding force releases the servo:** [evidence/2026-12-30-servo-holding/release-and-hold.txt](../evidence/2026-12-30-servo-holding/release-and-hold.txt); [maker-control-board-firmware](references.md#maker-control-board-firmware) address 0x080118F2 (command 0x0B, load 0) and address 0x08011904 (command 0x0C, load 1); jump table at address 0x0801175E; [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_enable_torque; [maker-servo-bus-protocol](references.md#maker-servo-bus-protocol) section 4, command 31; [maker-rrc-host-protocol](references.md#maker-rrc-host-protocol) pages 14, 15 (sister board: 0x0B unload, 0x0C load); robot:/home/ubuntu/software/actionset_editor/bus_servo_control.py, function unloadBusServo (frees a servo by asking for enable); robot:/home/ubuntu/software/servo_tool/bus_servo_control.py, function unloadBusServo (sends 0 instead)
- **A limp joint beyond its stored limits moves even when it is ordered to the place where it lies:** [evidence/2026-12-31-servo-limits/held-beyond-the-limit.csv](../evidence/2026-12-31-servo-limits/held-beyond-the-limit.csv); [evidence/2026-12-31-servo-limits/limp-joints.txt](../evidence/2026-12-31-servo-limits/limp-joints.txt)
- **Starting a launch file can move the robot at once:** [maker-code](references.md#maker-code) src/bringup/launch/bringup.launch.py, init_pose_launch; [maker-code](references.md#maker-code) src/driver/controller/controller/init_pose.py; [maker-code](references.md#maker-code) src/example/example/body_control/include/tripod_gait.py, function main; [maker-code](references.md#maker-code) src/app/app/self_balancing.py, debug; robot:/home/ubuntu/ros2_ws/src/slam/launch/include/robot.launch.py, joystick_control_launch; robot:/home/ubuntu/ros2_ws/src/peripherals/peripherals/joystick_control.py, function __init__ (slam); pending: reading of 2026-12-28, maker-programs-restarted.log, the start pose
- **A phone app mode can go on walking without its client:** [maker-code](references.md#maker-code) src/app/app/common.py, class Heart; robot:/home/ubuntu/ros2_ws/src/app/app/line_following.py, functions image_callback, lidar_callback and main; robot:/home/ubuntu/ros2_ws/src/app/app/hand_gesture.py, functions get_hand_points_callback and move_action; robot:/home/ubuntu/ros2_ws/src/app/app/lidar_controller.py, function set_running_srv_callback; robot:/home/ubuntu/ros2_ws/src/app/app/hand_trajectory.py
- **A posture message without a height lowers the body to the floor:** [maker-code](references.md#maker-code) src/driver/controller/controller/move_controller.py, function set_pose_euler_callback; [maker-code](references.md#maker-code) src/driver/controller/controller/pose_transformer.py, function PoseTransformer (absolutely); [maker-code](references.md#maker-code) src/driver/controller/controller/step_controller.py, org_transform; [maker-code](references.md#maker-code) src/driver/controller/controller/build_in_pose.py, DEFAULT_POSE_TRANSFORM; [maker-pc-program](references.md#maker-pc-program) resources/app.asar, rospider.ts
- **Gait 3 can tip the robot over:** [maker-code](references.md#maker-code) src/driver/kinematics/kinematics/kinematics.so, gait tables at 0x48E4C; [maker-code](references.md#maker-code) src/driver/controller/controller/move_controller.py, function set_traveling_callback
- **Touching the gamepad moves the robot:** robot:/home/ubuntu/ros2_ws/src/peripherals/peripherals/joystick_control.py, functions axes_callback, start_callback and joy_callback; [maker-code](references.md#maker-code) src/bringup/launch/bringup.launch.py, joystick_control_launch
- **The example automatic_transport moves leg servos as if they were an arm:** robot:/home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples/transport_dietitianl/automatic_transport.py, the calls of set_servo_position; [maker-code](references.md#maker-code) src/driver/servo_controller/config/servo_controller.yaml, servo IDs of the leg joints
- **A servo that is too hot or outside its voltage limits lets go:** [maker-servo-bus-protocol](references.md#maker-servo-bus-protocol) section 4, command 22 (voltage limits) and command 24 (temperature limit); pending: reading of 2026-12-28, control-board.json and control-board-after-walk-2.json, temperature and temperature limit of each servo; [evidence/2026-12-31-servos-under-weight/temperatures.csv](../evidence/2026-12-31-servos-under-weight/temperatures.csv)
- **One wrong ID write can give many servos the same ID:** robot:/home/ubuntu/software/servo_tool/main.py, branch name == 'default'; [maker-servo-bus-protocol](references.md#maker-servo-bus-protocol) section 4, command 13; [maker-schematic](references.md#maker-schematic) sheet 2, servo sockets; pending: reading of 2026-12-28, control-board.json, offsets and limits of each servo
- **By the published firmware a low battery only makes the board beep:** [maker-control-board-firmware](references.md#maker-control-board-firmware) address 0x0800F16E; [maker-manual-chapter-1](references.md#maker-manual-chapter-1) section 1.3.1.1; pending: reading of 2026-12-28, control-board.json, voltage limits of the servos
- **Holding button K2 on the control board can make the legs move:** [evidence/2026-12-30-button-k2/leg-angles.csv](../evidence/2026-12-30-button-k2/leg-angles.csv); [evidence/2026-12-30-control-board-after-k2/board-answers.csv](../evidence/2026-12-30-control-board-after-k2/board-answers.csv); [evidence/2026-12-30-control-board-after-k2/joint-ranges.csv](../evidence/2026-12-30-control-board-after-k2/joint-ranges.csv)
- **The schematic shows no fuse and no polarity protection on the battery side:** [maker-schematic](references.md#maker-schematic) sheet 2, power input (J8, DC-IN, S1), servo sockets and 3.3 V supply (fuse F1); [maker-manual-chapter-1](references.md#maker-manual-chapter-1) section 1.3.1.2 (the plug behind the cover)
- **The battery charger may fit the computer's supply socket:** [maker-manual-chapter-1](references.md#maker-manual-chapter-1) section 1.1.2; [nvidia-jetson-nano-module-data-sheet](references.md#nvidia-jetson-nano-module-data-sheet) table 28; [nvidia-jetson-nano-developer-kit-user-guide](references.md#nvidia-jetson-nano-developer-kit-user-guide) page 3
- **The servo sockets carry battery voltage:** [maker-schematic](references.md#maker-schematic) sheet 2, servo sockets (net VIN); [maker-manual-chapter-1](references.md#maker-manual-chapter-1) section 1.2.2.4
- **The 5 V socket for the computer may give more than 5 V to other devices:** [maker-schematic](references.md#maker-schematic) sheet 1, PD output circuit (U4, U8, PP1, R42); [maker-schematic](references.md#maker-schematic) sheet 2, 5V5A supply (R56); [injoinic-ip2723t-data-sheet](references.md#injoinic-ip2723t-data-sheet)
- **With the switch off, the USB cable still powers the control board:** [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topic /ros_robot_controller/battery, first message; [maker-schematic](references.md#maker-schematic) sheet 1, UART socket (diode D3); [maker-schematic](references.md#maker-schematic) sheet 2, voltage sensing (R26, R27) and servo sockets (both on net VIN); [evidence/2026-12-29-control-board-on-usb-power/readings.txt](../evidence/2026-12-29-control-board-on-usb-power/readings.txt)
- **Writing firmware to the control board can leave the robot without servo control:** [maker-control-board-firmware](references.md#maker-control-board-firmware) address 0x08008E18 (USART1); [maker-control-board-firmware](references.md#maker-control-board-firmware) address 0x080117DE (move command: time at bytes 2 and 3, number at byte 4, servos from byte 6); [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position (time at bytes 1 and 2, number at byte 3, servos from byte 4); [maker-rrc-v1-1-lesson-sources](references.md#maker-rrc-v1-1-lesson-sources); [maker-schematic](references.md#maker-schematic) sheet 1, buttons BOOT and RST; [st-stm32-boot-mode-application-note](references.md#st-stm32-boot-mode-application-note); [hmarthens1-rrc-lite-firmware-lab](references.md#hmarthens1-rrc-lite-firmware-lab) (reading protection; written for a related board)
- **A beep or light time out of range can end the servo driver:** [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions set_buzzer and set_led; [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions set_buzzer_state and main; [ros2-rclpy-source](references.md#ros2-rclpy-source) rclpy/rclpy/executors.py, class SingleThreadedExecutor
- **A servo message with a value out of range can end the servo driver:** [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions set_bus_servo_position, set_bus_servo_state and main; [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_set_position, bus_servo_set_offset and bus_servo_set_temp_limit; [ros2-rclpy-source](references.md#ros2-rclpy-source) rclpy/rclpy/executors.py, class SingleThreadedExecutor
- **Stopping a stored motion makes all servos jump:** [maker-code](references.md#maker-code) src/driver/controller/controller/move_controller.py, function run_actionset_callback; robot:/home/ubuntu/software/actionset_editor/ActionGroups/init_pose.d6a
- **The stored motion wave_and_grip is made for another robot:** robot:/home/ubuntu/software/actionset_editor/ActionGroups/wave_and_grip.d6a; [maker-spiderpi-pro-source](references.md#maker-spiderpi-pro-source) section "action_groups/wave_and_grip.d6a"
- **The examples for edges and bridges walk at once and may misjudge the edge:** robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/include/prevent_falling_node.py, functions move_policy and main; robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/prevent_falling.launch.py; robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/include/cross_bridge_node.py, functions move_policy and main; robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/cross_bridge.launch.py
- **With a voice device plugged in the robot walks on spoken words:** robot:/home/ubuntu/ros2_ws/src/bringup/bringup/startup_check.py, function check_mic; robot:/home/ubuntu/ros2_ws/src/xf_mic_asr_offline/launch/startup_test.launch.py; robot:/home/ubuntu/ros2_ws/src/xf_mic_asr_offline/scripts/voice_control_move.py, function main; robot:/home/ubuntu/ros2_ws/src/xf_mic_asr_offline/scripts/wonder_echo_pro_node.py, en_cmd; [maker-wonderecho-pro-command-words](references.md#maker-wonderecho-pro-command-words)
- **A camera parameter writes firmware into the camera:** [deptrum-aurora-930-ros2-driver-source](references.md#deptrum-aurora-930-ros2-driver-source) src/aurora900_ros2_device.cc, function SetDeviceParams
- **The picking examples can grip into the robot itself or walk on blindly:** robot:/home/ubuntu/ros2_ws/src/example/example/navigation_transport/automatic_pick.py, functions pick_handle and action_thread; robot:/home/ubuntu/ros2_ws/src/example/example/intelligent_transport/intelligent_pick.py, functions pick_handle and action_thread
- **The gripper can open so far that its gears part:** [maker-code](references.md#maker-code) src/simulations/rospider_description/urdf/gripper.urdf.xacro, joints and shapes of the gripper; worked out on rebuild/frame-arm-parts.md, section "How far you may open it"; [maker-code](references.md#maker-code) src/example/example/navigation_transport/automatic_pick.py (servo 24 at 450, 500 and 700); pending: reading of 2026-12-28, control-board.json, position limits of servo 24; [evidence/2026-12-31-arm-joint-ranges/motor-test.csv](../evidence/2026-12-31-arm-joint-ranges/motor-test.csv); [evidence/2026-12-31-arm-joint-ranges/turntable-and-gripper.csv](../evidence/2026-12-31-arm-joint-ranges/turntable-and-gripper.csv)
- **A spoken walk can lose its stop:** robot:/home/ubuntu/ros2_ws/src/xf_mic_asr_offline/scripts/voice_control_move.py, function main (inside the container); robot:/home/ubuntu/ros2_ws/src/xf_mic_asr_offline/launch/mic_init.launch.py (inside the container)
- **A lithium battery pack can burn:** [maker-manual-chapter-1](references.md#maker-manual-chapter-1) section 1.3.1.1; [maker-schematic](references.md#maker-schematic) sheet 2, power input
- **A joint that is held fast can overheat its cable:** [maker-hx-35h-user-manual](references.md#maker-hx-35h-user-manual); [maker-hts-20h-user-manual](references.md#maker-hts-20h-user-manual); [jst-ph-connector-data-sheet](references.md#jst-ph-connector-data-sheet) page 1; [molex-5264-product-specification](references.md#molex-5264-product-specification) page 2; [maker-schematic](references.md#maker-schematic) sheet 2, servo sockets
- **A program that writes a disk erases the disk you name:** [nvidia-jetpack-461-card-image](references.md#nvidia-jetpack-461-card-image); robot:/home/ubuntu/software/.expand_rootfs.sh
<!-- END GENERATED -->

</details>

**Next:** [as examined](as-examined.md), to see whether your robot is like the one on which all this rests. For faults that do not hurt anyone but
cost you time, see [known problems](known-problems.md); to make the robot walk with the stop ready, follow the [quick start](quick-start.md).

## Open questions

Nobody has yet tried the stop, or watched what the joints do when the power goes. Until then rely on free space and on a support under the
robot, not on the stop.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Protection you can add:** write and test on a stand a small program in the container that sends the stop when velocity commands stop arriving; keep it under `examples/`.
- TODO(robot-on): **Before you switch off, or leave the robot standing:** record what the servos do when the control board restarts and when the robot is switched off while it stands (hold, or go limp), with the body and the arm on supports.
- TODO(robot-on): **What the robot does by itself, and what it does not:** the test of the low-battery alarm is described on [power](../hardware/power.md#voltages-at-which-something-happens); enter its result here.
- TODO(robot-on): **What the robot does by itself, and what it does not:** on a stand, feet clear, owner at the switch: send one small velocity, then a velocity of zero, then `gait` 0, and watch which of them ends the stepping.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>23 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](references.md#maker-code))

  <details>
  <summary>29 places cited</summary>

  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/driver/controller/controller/step_controller.py, function set_step_mode_base
  - src/driver/controller/controller/move_controller.py, function set_pose_euler_callback
  - src/driver/controller/controller/pose_transformer.py, function PoseTransformer (absolutely)
  - src/driver/controller/controller/step_controller.py, org_transform
  - src/driver/controller/controller/build_in_pose.py, DEFAULT_POSE_TRANSFORM
  - src/driver/kinematics/kinematics/kinematics.so, gait tables at 0x48E4C
  - src/driver/controller/controller/move_controller.py, function run_actionset_callback
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/app/app/common.py, class Heart
  - src/bringup/launch/bringup.launch.py, joystick_control_launch
  - src/driver/servo_controller/config/servo_controller.yaml, servo IDs of the leg joints
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions get_bus_servo_state and get_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_read_position and bus_servo_read_and_unpack (and the two functions called that do not exist)
  - src/driver/ros_robot_controller_msgs/msg/BusServoState.msg
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_enable_torque
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions set_bus_servo_position, set_bus_servo_state and main
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_set_position, bus_servo_set_offset and bus_servo_set_temp_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions set_buzzer and set_led
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions set_buzzer_state and main
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro, joints and shapes of the gripper; worked out on rebuild/frame-arm-parts.md, section "How far you may open it"
  - src/example/example/navigation_transport/automatic_pick.py (servo 24 at 450, 500 and 700)
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position (time at bytes 1 and 2, number at byte 3, servos from byte 4)

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](references.md#maker-schematic))

  <details>
  <summary>10 places cited</summary>

  - sheet 2, power input
  - sheet 2, power input (J8, DC-IN, S1), servo sockets and 3.3 V supply (fuse F1)
  - sheet 2, servo sockets (net VIN)
  - sheet 1, PD output circuit (U4, U8, PP1, R42)
  - sheet 2, 5V5A supply (R56)
  - sheet 1, UART socket (diode D3)
  - sheet 2, voltage sensing (R26, R27) and servo sockets (both on net VIN)
  - sheet 2, servo sockets
  - sheet 1, serial download circuit and buttons
  - sheet 1, buttons BOOT and RST

  </details>

- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](references.md#maker-manual-chapter-1))
  - section 1.3.1.1
  - section 1.3.1
  - section 1.1.2
  - section 1.3.1.2 (the plug behind the cover)
  - section 1.2.2.4
- [Pull request 3 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/3) ([details](references.md#maker-code-pull-request-3)): (open, not merged)
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](references.md#maker-control-board-firmware))
  - address 0x0800F16E
  - address 0x080118F2 (command 0x0B, load 0) and address 0x08011904 (command 0x0C, load 1); jump table at address 0x0801175E
  - address 0x08008E18 (USART1)
  - address 0x080117DE (move command: time at bytes 2 and 3, number at byte 4, servos from byte 6)
- [Hiwonder's PC program](https://drive.google.com/drive/folders/1bSe7b36dKtH4FgoWORtREqIzb5oGVoOl#RoSpider%20Terminal%20Setup%201.0.0.exe) ([details](references.md#maker-pc-program)): resources/app.asar, rospider.ts
- [WonderEcho Pro command words](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#Command%20Word%20Broadcast%20Protocol%20English%20Template.xlsx) ([details](references.md#maker-wonderecho-pro-command-words))
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](references.md#maker-servo-bus-protocol))
  - pages 7 and 8
  - section 4, command 22 (voltage limits) and command 24 (temperature limit)
  - section 4, command 31
  - section 4, command 13
- [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([details](references.md#maker-hx-35h-user-manual))
- [HTS-20H manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view) ([details](references.md#maker-hts-20h-user-manual))
- [JST PH data sheet](https://www.jst-mfg.com/product/pdf/eng/ePH.pdf) ([details](references.md#jst-ph-connector-data-sheet)): page 1
- [Molex 5264 specification](https://www.farnell.com/datasheets/2649112.pdf) ([details](references.md#molex-5264-product-specification)): page 2
- [Sister board: serial protocol](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t#Lesson%2014%20RRC%20Communication%20Protocol%20with%20the%20Host%20Computer%20Analysis.pdf) ([details](references.md#maker-rrc-host-protocol)): pages 14, 15 (sister board: 0x0B unload, 0x0C load)
- [Sister board v1.1: lessons and source](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t) ([details](references.md#maker-rrc-v1-1-lesson-sources))
- [SpiderPi Pro code](https://github.com/Hiwonder/SpiderPi-Pro) ([details](references.md#maker-spiderpi-pro-source)): section "action_groups/wave_and_grip.d6a"
- [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([details](references.md#nvidia-jetson-nano-module-data-sheet)): table 28
- [Jetson Nano developer kit user guide](https://developer.download.nvidia.com/embedded/L4T/r32-3-1_Release_v1.0/Jetson_Nano_Developer_Kit_User_Guide.pdf) ([details](references.md#nvidia-jetson-nano-developer-kit-user-guide)): page 3
- [STM32 boot mode note (AN2606)](https://www.st.com/resource/en/application_note/cd00167594-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf) ([details](references.md#st-stm32-boot-mode-application-note))
- [IP2723T data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20210701/C2838875_666915D3270A55C14E1355E28560FD2D.pdf) ([details](references.md#injoinic-ip2723t-data-sheet))
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](references.md#deptrum-aurora-930-ros2-driver-source)): src/aurora900_ros2_device.cc, function SetDeviceParams
- [NVIDIA's card image for the Nano](https://developer.nvidia.com/jetson-nano-sd-card-image) ([details](references.md#nvidia-jetpack-461-card-image))
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](references.md#ros2-rclpy-source))
  - rclpy/rclpy/executors.py, class SingleThreadedExecutor (an error in a service's program is raised again and ends the node)
  - rclpy/rclpy/executors.py, class SingleThreadedExecutor
- [Reading and writing the Lite board from Linux](https://github.com/hmarthens1/rpi5-ros2-rrclite/blob/4991dc22cedf46aa15f900b19e5c4e4ce6d7d5d1/Lab_02/index.md) ([details](references.md#hmarthens1-rrc-lite-firmware-lab)): (reading protection; written for a related board)

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
