<!--
title: Refitting and first power-on
description: "Layers 10 to 12 of the teardown -- put the robot together, look for a short, check voltages and servo positions before anything moves, measure under power with the body open, close it and walk."
part: teardown
status: draft
order: 4
-->
# Refitting and first power-on

Refitting turns an opened robot back into one that stands and walks. These are layers 10 to 12 of the [teardown plan](teardown-plan.md), its last three stages. They begin when every part lies tagged on the bench, or
when you stop the teardown early. At the end the robot works as before, and you have the voltages and currents that only an open, running robot shows. You need the tools of the plan, the
[teardown record](teardown-record.md) of your own work and the servo positions that you read in layer 1. Remember one thing: a crossed plug or a pinched wire shows itself when the
battery goes back in. So let the current reach the parts one after another, and check at each step.

The examined robot has not been opened, so nobody has carried out these steps. Limits of resistance and voltage without a link are general practice in electronics, not values from the maker.

Read first: the plan's [safety rules](teardown-plan.md#safety-rules), which hold here too. "Switch off" means what rule 9 there says: support the robot, shut the computer down, then use the switch.

<!-- BEGIN GENERATED hazards id=battery-side-unprotected form=short -->
- HAZARD: By the schematic battery input, charger jack and servo sockets have no fuse, and the charger jack always carries battery voltage. ([full text](../hardware/power.md#what-is-protected-and-what-is-not))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=charger-while-on form=short -->
- HAZARD: Never switch the robot on while its charger is plugged in. ([full text](../hardware/power.md#charge))
<!-- END GENERATED -->

## How the power comes back

Follow the battery's current. At first there is none: the robot is screwed together, but the pack is still in its box. You look for a short with the meter at the [control board](../hardware/control-board.md),
the maker's board that feeds the computer and the servos, the motors in the joints. Without the pack a short does no harm yet; with the pack in, it can destroy the board.

Then the pack goes in, and the current reaches the control board alone. The cables to the servos, the computer and the lidar, the turning distance sensor,
are still unplugged. You measure what the board offers at the end of the computer's supply cable and at a servo socket. If a voltage or a polarity is wrong,
nothing is plugged in there that it could destroy.

Now the pack comes out again, and the cables go in. With the pack back, the current reaches the servos and the computer. But the robot's programs are kept
from starting, so none of them commands a joint. (About a minute after switch-on all servos of the examined robot [were limp](../api/servo-control.md#holding-force);
whether a joint twitches in the first seconds is not known, so keep your hands clear.) You read every servo's position and compare it with layer 1. Last you let the programs start, and they move the joints.

The drawing shows this as a chain of checks. Every check that fails leads to the same place: battery out, then look for the cause. Note that the battery also comes out before the cables are plugged in.

```mermaid
flowchart TB
  refit["Refitted, battery out"] --> short{"Any supply shorted<br/>to ground?"}
  short -- yes --> fault["Battery out,<br/>find the cause"]
  short -- "no: battery in" --> volts{"Voltage and polarity<br/>right at the board?"}
  volts -- no --> fault
  volts -- yes --> plug["Battery out: plug in<br/>servos, computer, lidar"]
  plug -- "battery in" --> servos{"Every servo where<br/>it was in layer 1?"}
  servos -- no --> fault
  servos -- "yes: let the<br/>programs start" --> moves["Joints move, on the stand"]
  moves --> open["Layer 11: measure<br/>with the body open"]
  open --> close["Layer 12: close,<br/>stand, walk"]
```

Two things follow. Do not plug in everything at once to save time, because then the first fault reaches every part. And do not start the programs before the comparison, because only the [reference pose](teardown-plan.md#the-reference-pose) shows a
disc, the round piece on a servo's shaft, that sits one tooth off.

How this is known: the order is this plan's own. That the start of the programs moves the joints was seen on the examined robot
([operations](../software/operations.md#how-the-robots-programs-start-and-stop)).

## Layer 10: refitting and first power-on, body still open

You always need this layer, also if you opened the robot for one part only. Steps 1 to 5 are done with the pack in its box, 6 to 9 are the first power-on, and 10 to 12 come before the first movement. Item numbers such as 1.8 are those of the plan.

When you plug the cables back, mind two kinds of socket on the control board. The servo sockets carry more than 5 V, and the computer's supply socket looks the same as the data socket beside it:

<!-- BEGIN GENERATED hazards id=servo-sockets-carry-battery-voltage form=short -->
- HAZARD: By the schematic the servo sockets carry the battery's voltage, up to 12.6 V; never feed a Jetson Nano or a 5 V part from them. ([full text](../hardware/power.md#what-is-protected-and-what-is-not))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=computer-supply-socket form=short -->
- HAZARD: Plug nothing but the computer's supply cable into the socket 5V5A-OUT. ([full text](../hardware/power.md#the-computers-supply-can-rise-above-5-v))
<!-- END GENERATED -->

1. Refit in reverse order, from the highest step number in the [record](teardown-record.md) to the first, but leave off every cover that hides a board. Start every screw by hand.
2. Match every plug to its tag and compare it with its photographs of layers 3 to 6. Leave unplugged for now: every servo cable at the control board, every cable between the control board and the computer, and the lidar.
3. Move each joint slowly through its travel by hand and compare the cables with item 3.6: none may be tighter or more pinched than before.
4. Look for left-over screws and parts. Find where each belongs before going on.
5. Set the power switch to ON. On the control board, measure resistance to ground at the battery input and at each supply output. A reading that climbs is normal; one that stays near zero is a short: do not connect the pack; find it. Set the switch to OFF.
6. Take off the strap. Put the robot on the stand, off the grounded mat, feet clear, arm supported, no loose screw or tool near the boards. Clip test leads to the ends of the cable that powers the computer, or have the probes ready there. Check that no bare metal can touch.
7. Fit the pack, polarity checked against items 2.1 and 2.2, because a reversed pack can destroy the control board or start a fire. At a screw terminal fit the positive lead first and the negative last. Keep hands clear. If you have a bench supply with a current limit, do step 8 once with it before the pack goes in, at 11.1 V and 0.5 A, its plus proved with the meter and joined to the robot's plus: a fault then meets the limit of the supply and not the current of a battery (advice, not tried). Switch it off and take it away before you fit the pack.
8. Switch on. **Switch off at once if there is smoke, a smell or heat.** Measure voltage and polarity on the cable that powers the computer and at the supply pin of one servo socket. Compare with the marking beside the socket, with [power](../hardware/power.md#power-tree) and with [what the computer needs](../hardware/computer.md#supply-input). If they disagree, switch off and find out why.
9. Switch off, take the pack out, and do [layer 2](teardown-plan.md#layer-2-the-battery-and-power-gate), steps 9 to 11. Put the strap on again, because you now touch the boards. Then plug in all cables left out in step 2, and put the storage card in if it is out. Take the strap off before the pack goes back in.
10. The robot's programs are still kept from starting (item 1.7). Pack in the box. Set the [reference pose](teardown-plan.md#the-reference-pose) of item 1.8 by hand and compare it with its photographs.
11. Fit the pack, hands clear, switch on, and read the position of every servo as in item 1.8. Compare with the readings taken before. A difference clearly larger than the spread between your first two readings means that a disc or bracket sits in another position: switch off, take the pack out and correct it. Do not hide the difference by writing an offset into the servo.
12. Repeat items 1.1 ([how](../software/operations.md#save-the-state-of-the-robot)) and 1.2 (in the way used in step 11), as far as they work without the robot's programs, and compare: every servo answers, and the lists and the servos' settings are the same.
13. Only now turn the start of the robot's programs back on ([how](../software/operations.md#choose-what-starts-at-power-on)). Tie cables clear of the joints, free the arm to move, keep the robot on the stand, stand clear, and switch off and on. The joints will move. Switch off if one pushes against a stop.
14. Check that the motion sensor, the lidar and the depth camera send data ([sensor interfaces](../api/sensor-interfaces.md)). Move each joint a little, one at a time ([servo control](../api/servo-control.md)).
15. Enter all results in the record.

If you came for one part only, go on to the closing steps of [layer 12](#layer-12-closing-and-last-measurements). Otherwise leave the covers off for layer 11.

## Layer 11: powered measurements, body open

The robot works again, but its boards can still be reached. Only in this state can you measure the supplies and signals of the running robot. All checks of layer 10 are passed, the robot is on the stand, off the
grounded mat, and the covers over the boards are still off.

A slipped probe can now destroy what you have just refitted, because by the maker's schematic no fuse guards the battery side. So work by these rules:

- Charger unplugged. Stay clear of the joints: they can move at switch-on. No USB, network or screen cable: reach the robot over the wireless network.
- No strap. Insulated probes. Clip the ground lead on first, then touch the other probe with one hand, keeping the other hand away from the robot.
- Probe at connectors and test pads, never at the fine legs of a chip. If a point cannot be reached safely, fit a clip lead with the pack out (layer 2, steps 9 to 11), or leave the item open.
- **Oscilloscope and logic analyzer:** clip their ground only to the robot's ground, at a point proven with the meter, never to a supply pin. The ground clip of a mains oscilloscope is joined to earth and shorts whatever else it touches. The analyzer's inputs must stand the voltage of the line; measure it with the meter first.

The first two items need only a multimeter. The other four need an oscilloscope or a logic analyzer; leave them open if you have none. "Fills" names the pages that wait for the answer.

| Item | Kind | What to do | Fills |
|---|---|---|---|
| 11.1 | Measure | Voltage of each supply, idle: battery input, servo supply, the computer's supply, and each lower supply on the control board. | [power](../hardware/power.md) |
| 11.2 | Measure | Voltage and polarity at each supply pin of each connector that can be reached, the lidar's included. | [power](../hardware/power.md), [wiring](../hardware/wiring.md) |
| 11.3 | Measure | Only with an oscilloscope: ripple on the same supplies, idle and while joints move. | [power](../hardware/power.md) |
| 11.4 | Measure | Only with an oscilloscope: high level, low level and speed of each serial line and of the servo bus. | [buses and registers](../hardware/buses-and-registers.md), [servo bus protocol](../api/servo-bus-protocol.md) |
| 11.5 | Measure | Only with an oscilloscope or logic analyzer: how long the servo bus is busy when all servos are commanded at once. | [buses and registers](../hardware/buses-and-registers.md) |
| 11.6 | Save | Only with a logic analyzer, clips fitted with the pack out: the traffic on the motion sensor's bus while the control board starts. | [buses and registers](../hardware/buses-and-registers.md), [IMU](../hardware/imu.md) |

Compare item 11.1 with the [power tree](../hardware/power.md#power-tree), whose voltages so far come from the maker's documents and not from a meter. How to note a reading is on
[teardown photographs and measurements](teardown-photographs-and-measurements.md#writing-down-measurements).

## Layer 12: closing and last measurements

At the end the body closes, and the robot stands and walks once more. What is measured here needs a robot that carries its own weight.

The first walk is a counted one, because a counted walk ends by itself. Two other ways of commanding it do not:

<!-- BEGIN GENERATED hazards id=zero-steps-means-forever form=short -->
- HAZARD: A walking command with 0 steps also walks without end. ([full text](../api/walking.md#choose-the-values-of-a-counted-walk))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

1. Switch off, take the pack out, do layer 2, steps 9 and 10. Fit the lead for item 12.2 if a free socket is there. Fit the last covers and compare the cables with the photographs once more. Take off the tags.
2. Fit the pack and the cover over it. On the stand, switch on and repeat items 1.1 and 1.2: this must agree with layer 10.
3. Set the robot on the floor with room around it. See that it stands level, then let it take a counted number of steps ([walking](../api/walking.md#walk-a-few-steps)). Read the hazards on that page first, and know [the stop](../api/walking.md#stop-the-robot).
4. Do the items below, then enter all results in the record.

Item 12.3 needs two or more states of charge, but do not go below the [10 V at which the maker says to stop](../hardware/power.md#voltages-at-which-something-happens):

<!-- BEGIN GENERATED hazards id=low-battery-only-beeps form=short -->
- HAZARD: By the published firmware file the control board only beeps on a low battery; nothing switches off or lowers the robot. ([full text](../hardware/power.md#voltages-at-which-something-happens))
<!-- END GENERATED -->

| Item | Kind | What to do | Fills |
|---|---|---|---|
| 12.1 | Measure | Battery current with the clamp meter around one battery lead, if one can be reached: idle on the stand, standing on the floor, and during a counted number of steps. Tie the meter to the body, set it to hold the highest value, and film its display; do not walk beside the robot holding it. | [power](../hardware/power.md) |
| 12.2 | Measure | Servo supply voltage at the last servo of one leg while the robot stands, through the lead fitted in step 1. Leave it open if there was no free socket. | [power](../hardware/power.md) |
| 12.3 | Measure | The battery voltage the robot reports against the cell checker, read at the same moment, at two or more states of charge. Leave the item open if there is no balance plug. | [sensors](../hardware/sensors.md), [power](../hardware/power.md) |
| 12.4 | Measure | The gripper's opening at several positions of its servo between closed and 700, each with the position read back from the servo. Go in steps of 10 near the closed end, stop when the servo no longer follows, and do not go above 700, because [the gears can part](../rebuild/frame-arm-parts.md#how-far-you-may-open-it). | [manipulator](../api/manipulator.md), [mechanical](../hardware/mechanical.md) |
| 12.5 | Measure | Center of mass, seen from above, with a stiff board, a straight edge and a scale. | [mechanical](../hardware/mechanical.md) |

For item 12.3, take off only the cover over the pack, with the robot switched off on the stand, and plug the cell checker into the balance plug. Then switch on and read both. Switch off before unplugging it. This is the one exception to safety rule 6, which otherwise forbids plugging anything while the pack is in.

For item 12.5, stand the robot on a stiff board, low over the floor, that rests on the straight edge at one end and on the scale at the other. Subtract the scale's reading for the board alone. The distance
of the center from the edge is that difference times the distance between edge and scale, divided by the robot's weight. Turn the robot a quarter and repeat.

Do not block a joint to measure its stall current. It can ruin the servo; take the figure from the documents of the servo models: [HX-35H](../overview/references.md#maker-hx-35h-user-manual),
[HTS-20H](../overview/references.md#maker-hts-20h-user-manual), [HX-12H](../overview/references.md#maker-hx-12h-user-manual).

**Next:** the [teardown record](teardown-record.md), to enter the results of the checks; then [operations](../software/operations.md), for daily use of the robot.

## Open questions

One gap concerns your hands. About a minute after switch-on, with no program commanding them, all servos of the examined robot [were limp](../api/servo-control.md#holding-force). But nobody has watched whether a joint twitches in the first seconds, and steps 7 to 12 of layer 10 rely on it. So stand clear at every switch-on.
The line that tracks this is on the [teardown plan](teardown-plan.md#open-questions).

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/controller/controller/step_controller.py, function set_step_mode_base
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 2, power input (J8, DC-IN, S1), servo sockets and 3.3 V supply (fuse F1)
  - sheet 2, power input
  - sheet 2, servo sockets (net VIN)
  - sheet 1, PD output circuit (U4, U8, PP1, R42)
  - sheet 2, 5V5A supply (R56)
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - section 1.3.1.2 (the plug behind the cover)
  - section 1.3.1
  - section 1.2.2.4
  - section 1.3.1.1
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware)): address 0x0800F16E
- [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([details](../overview/references.md#maker-hx-35h-user-manual))
- [HTS-20H manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view) ([details](../overview/references.md#maker-hts-20h-user-manual))
- [HX-12H manual](https://drive.google.com/file/d/1r_L8-aj1H0S94IMv0RAg3v7i0OkexT0r/view) ([details](../overview/references.md#maker-hx-12h-user-manual))
- [IP2723T data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20210701/C2838875_666915D3270A55C14E1355E28560FD2D.pdf) ([details](../overview/references.md#injoinic-ip2723t-data-sheet))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
