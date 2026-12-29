<!--
title: "App programs: ball kicking and hand signs, tests"
description: "How to check a copy of the kick and hand sign programs -- inputs with the exact messages that must follow, from finger angles to the three foot places."
part: rebuild
status: draft
order: 75
group: The robot programs
-->
# App programs: ball kicking and hand signs, tests

These tests tell a wrong copy of three programs from the original. `hand_trajectory` reads signs and paths from a hand before the camera. `hand_gesture`
turns them into stored motions and short walks. `intelligent_kick` follows a colored ball and kicks it. The phone app uses all three, and the walking and servo programs carry out what they ask for.
Each test gives an input and the messages that must follow. Run the tests against listeners that only record, never against
the real walking and servo programs, because there the same messages move the robot.

The expected results are those of the original. They were worked out on a PC, and none was run on the robot. Most were also run through the maker's code on a PC, against stand-ins for ROS and for the program
that finds the hand; each section says so. What only the robot can show stays open, above all which of a person's hands counts and whether the foot meets a real ball.

Read first: [ball kicking and hand signs](app-programs-kick-gestures-actions.md), which holds the rules that are tested here.

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

The drawing shows the rules in the order in which a hand or a ball passes them. Each box is one rule with a test below, and each arrow says what it hands on.

```mermaid
flowchart TB
  A["hand_trajectory:<br/>points to angles"] -->|five angles| S["hand_trajectory:<br/>angles to a sign"]
  S -->|sign of each picture| P["hand_trajectory:<br/>pictures to a path"]
  P -->|list of points| W["hand_gesture:<br/>path to a walk"]
  P -->|sign messages| M["hand_gesture:<br/>held sign to a motion"]
  C["intelligent_kick:<br/>color pick"] -->|color of the ball| B["intelligent_kick:<br/>ball to a control step"]
  B -->|ball is near| L["intelligent_kick:<br/>three foot places"]
```

## How the tests follow a hand and a ball

A hand passes four rules. The first turns the 21 points of the hand, which the hand finder MediaPipe delivers, into five angles, one for each finger. The second turns the angles into a sign, such as `fist`. The third
watches the signs over many pictures and publishes one that is held. An open hand begins a path, a fist ends it, and the places between them are the path. These three belong to `hand_trajectory`. The fourth belongs to `hand_gesture`. It turns
the path into one velocity, waits, and sends a stance, which ends the walk. The same program also plays a stored motion when a sign is held long enough.

A ball passes two rules in `intelligent_kick`, once a color is chosen; two further tests follow what the program does without a ball and when the mode ends. A control step runs for every picture: it turns the camera toward the ball and chooses the walking speed. When the ball is near, a fixed
sequence takes over and moves the left front foot through three places.

This has two consequences. Test in the order of the page, because each step uses the one before. And do not stop after the single rules:
the pictures-to-path test finds mistakes that they cannot show, namely what counts as the first picture and what a request leaves behind.

The tests do not cover everything. The texts of the replies have none here, so compare those with
the [rules](app-programs-kick-gestures-actions.md#requests-to-the-kick) themselves.

## What you need

The first two tests need no ROS, only the function that you wrote. For the others, put stand-ins in the place of the neighbors:

| Stand-in | Needed for | What it must do |
|---|---|---|
| listeners in place of the walking and servo programs | every test that sends messages | record `/controller/cmd_vel`, `/controller/traveling` and `/servo_controller` with their times; move nothing |
| a listener for the beep | held sign to a motion, pictures to a path | record `/ros_robot_controller/set_buzzer` |
| the services that a program waits for | starting `hand_gesture` or `intelligent_kick` | exist and answer; without them the program [waits without end and without a message](app-programs-kick-gestures-actions.md#package-start-and-stop) |
| a list in place of the hand finder | pictures to a path | give the sign and the middle of one hand for each picture |

If a robot is switched on in the same network, give the test another [domain number](../api/ros2-basics.md) than the robot's 14, because programs with the same number see each other.

Two words return in the results. A "stance" is a message on `/controller/traveling` with `gait` -2, `time` 1 and `steps` 0, which ends a walk. A "beep" is one message on `/ros_robot_controller/set_buzzer`.

The original has [faults that a rebuild should not copy](app-programs-kick-gestures-actions.md#what-a-rebuild-should-not-copy). A copy that leaves one out differs in that one place. On this page that concerns slanting paths, the
search for a lost ball, the end of the kick mode, and the kick that cannot be stopped.

How this is known: the services and topics from the maker's code, as on [ball kicking and hand signs](app-programs-kick-gestures-actions.md#package-start-and-stop).

## From points to angles

Begin with the rule that everything else on the hand side uses. Give your function these points as parts of the picture's width and height, not as pixels, because pixels change the angles.
The numbers of the points are MediaPipe's; the points that are missing here are not used by the [five angles](app-programs-kick-gestures-actions.md#signs-from-hand-points).

| Finger | Points (x, y) | Angle in degrees |
|---|---|---|
| wrist, used by all | 0: (0.50, 0.90) | |
| thumb, A0 | 2: (0.40, 0.80), 4: (0.28, 0.70) | 2.7 |
| index finger, A1 | 6: (0.44, 0.60), 7: (0.43, 0.52), 8: (0.42, 0.44) | 4.2 |
| middle finger, A2 | 10: (0.50, 0.58), 11: (0.50, 0.49), 12: (0.50, 0.41) | 0.0 |
| ring finger, A3 | 14: (0.56, 0.60), 15: (0.56, 0.68), 16: (0.55, 0.74) | 178.2 |
| little finger, A4 | 18: (0.61, 0.64), 19: (0.60, 0.70), 20: (0.59, 0.75) | 168.4 |

Read in order, the angles are 2.7, 4.2, 0.0, 178.2 and 168.4 degrees. A straight finger gives an angle near 0, so index and middle finger are straight here and the other two are bent. The sign is nevertheless `None`, because the thumb angle is below 10; with a thumb above 10 it would be `two`.

How this is known: worked out from the rules and run through the maker's code on a PC.

## From angles to a sign

The next rule takes the five angles and gives one word. Feed it these sets, thumb first:

| A0 to A4 | Sign |
|---|---|
| 20, 100, 100, 100, 100 | `fist` |
| 8, 100, 100, 100, 100 | `thumbs_up` |
| 20, 10, 100, 100, 10 | `rock` |
| 20, 10, 100, 100, 100 | `hand_heart` |
| 55, 10, 100, 100, 100 | `one` |
| 20, 10, 10, 100, 100 | `two` |
| 20, 100, 10, 10, 10 | `OK` |
| 8, 10, 10, 10, 10 | `five` |
| 20, 10, 10, 10, 10 | `four` |
| 8, 57, 10, 10, 10 | `None` |

Three pairs differ only in the thumb: `fist` and `thumbs_up`, `four` and `five`, `hand_heart` and `one`. If one of a pair comes out as the other, look at the thumb limits and at the order of the rules, because the first rule that fits wins. In the last row the index finger, at 57, is neither
straight (below 49) nor bent (above 65), so no sign fits. The signs `three` and `six` have no set here; the program never publishes either.

How this is known: worked out from the rules and run through the maker's code on a PC.

## From a held sign to a motion

A sign alone does nothing. `hand_gesture` acts only when the same word has come often enough, and this test counts how often. Start the program fresh and call `/hand_gesture/enter` once, because
in the original [each further entry makes signs act sooner](app-programs-kick-gestures-actions.md#each-entry-of-the-hand-mode-makes-hand-signs-act-sooner). Then publish `rock` on `/hand_trajectory/gesture`:

| Messages with `rock` | What must follow |
|---|---|
| 1 to 10 | nothing |
| 11 | a beep, then the first row of the stored motion `attack`, with servo 24 (the gripper) at 700 |
| further ones during the motion | nothing new |
| the tenth after the end of the motion | the motion starts again |

The second start needs one message less, because the messages during the motion have already told the program which word is shown. If your copy needs eleven again, it does not take note of the messages that come during a motion.

Then start the program fresh again and publish `rock` ten times, wait a second, and publish it once more. The motion starts, because a pause clears nothing.

How this is known: worked out from the rules and run through the maker's code on a PC.

## From pictures to a path

This test runs `hand_trajectory` over 29 pictures and so checks its memory. Replace the hand finder by a list of signs and middles of one counted hand, that is, one that MediaPipe calls "Left". Start the program fresh, so that no hand was seen before, call
`/hand_trajectory/enter` and `/hand_trajectory/start`, and number the pictures after `start` from 1:

| Pictures | Sign | Middle of the hand, in pixels |
|---|---|---|
| 1 | `one` | (300, 200) |
| 2 to 12 | `five` | (200, 200) |
| 13 | `five` | (190, 200) |
| 14 to 21 | `three` | (200, 200), (220, 200), ..., (340, 200) |
| 22 to 29 | `fist` | (350, 200) |

Compare what is sent with this list:

| With picture | Must be sent | Why |
|---|---|---|
| 7 to 13 | `five` on `/hand_trajectory/gesture`, once with each | a sign counts from its sixth picture on |
| 12 | a beep | the path begins with the eleventh picture of the open hand |
| 14 to 21 | no sign | `three` is never published, and `five` stays the sign that counts |
| 27 to 29 | `fist` on `/hand_trajectory/gesture`, once with each | the sixth picture of the fist is picture 27 |
| 27 | a beep, and the path on `/hand_trajectory/points` | the fist ends the path |

The path has eight points: (220, 200), (240, 200), ..., (340, 200), (350, 200). The place (200, 200) is missing, because a place more than 100 pixels from the last one is not added, and the last place is (0, 0) at that moment. If your path has nine points and begins with (200, 200),
your copy looks at the place of the hand one picture too early: picture 12 only begins the path, and picture 13 is only counted. The point (350, 200) comes from the closing
hand: until picture 27 the fist does not count yet, so its first place is still added.

Now call `/hand_trajectory/stop` and `/hand_trajectory/start` and show the same fist again. `fist` is published with the first picture, without a beep. `start` does not clear the count of the sign, but it does end the path. A copy that waits for
the sixth picture here clears too much.

One more run shows a path that was left over. Start fresh and show pictures 1 to 21 again, then six pictures without a hand, then the fist of pictures 22 to 29. The original publishes the old path of seven points with the sixth fist, without a beep. A copy that [repairs this](app-programs-kick-gestures-actions.md#smaller-faults-to-repair-as-well) publishes only the sign.

How this is known: worked out from the rules and run through the maker's code on a PC, with scripted hands. The wrong path of nine points was made on purpose with a changed copy.

## From a path to a walk

`hand_gesture` receives such a path and lays a straight line through it. The direction of the line chooses one of four velocities, and the number of points sets how long the walk lasts: a third of a second for each. In the pictures x
grows to the right and y grows downward. For the robot `linear.x` is ahead and `linear.y` is to its left.

For each row start a fresh program, because the program compares the first point with the last one of the path before. Call `/hand_gesture/enter` and `/hand_gesture/set_running` with true. Both send a stance
of their own, so begin to record after them. Then publish the path on `/hand_trajectory/points`; where only its ends are given, space the points evenly:

| Points | Velocity in m/s (`linear.x`, `linear.y`) | Stance after |
|---|---|---|
| (200, 200), (220, 204), (240, 200), (260, 204), (280, 200), (300, 204) | 0, 0.06 | 2.0 s |
| 9 points from (420, 200) to (260, 200) | 0, -0.06 | 3.0 s |
| (300, 300), (300, 275), (300, 250), (300, 225), (300, 200) | 0.06, 0 | 1.67 s |
| 6 points from (300, 100) to (300, 225) | -0.06, 0 | 2.0 s |
| 6 points from (200, 200) to (300, 300) | 0, 0; nothing if your copy ignores slanting paths | 2.0 s |
| any 4 points | nothing sent | |

After `enter` alone, without `set_running`, none of them sends anything. The column that matters most is the last one: the stance is what ends the walk, so a copy that sends the right velocity and no stance leaves the robot walking.

How this is known: worked out from the rules and run through the maker's code on a PC.

## From a ball to a servo message and a speed

The kick program is tested without pictures: give it the place of the ball and look at one [control step](app-programs-kick-gestures-actions.md#following-the-ball-and-walking-to-it). The mode must be running and a color must be set. Use the depth camera, not `usb_cam`, for which other rows hold.
The program remembers where it wants the camera's two servos, in counts (steps of the servo): p for servo 19, which turns the camera, and q for servo 22, which tilts it. Before each step set p = 500 and q = 150.

Four controllers, objects of the [class `PID`](maker-libraries.md#controller-sdkpid), do the arithmetic of the step. Make them at least 0.1 s before it. Their D part divides by the time since they were made, so just after their making it is large and can change the row of the speed table that fits. The turning rate may differ by 0.0001:

| Ball (x, y) in pixels | Servo 19, servo 22 sent | Turning rate in rad/s | Speed ahead in m/s |
|---|---|---|---|
| (400, 300) | 493.8, 148 | -0.0046 | -0.02 |
| (305, 220) | 500, 150 | 0 | 0.02 |
| (305, 230) | 500, 150 | 0 | none sent; the kick starts |
| (305, 245) | 500, 149 | 0 | none sent; the kick starts |
| (200, 120) | 506.8, 152 | 0.0051 | 0.02 |

The three rows in the middle differ only in y, and they show whether your copy changes from walking to the kick at the right place. They depend on q before it is cut to a whole number for the servo message, and on d, the output of the distance controller:

| Ball y | q | d | Which [row of the speed table](app-programs-kick-gestures-actions.md#following-the-ball-and-walking-to-it) fits |
|---|---|---|---|
| 220 | 150.2 | 0.996 | row 1, because d is below 1 |
| 230 | exactly 150 | not below 1 | row 3, the kick |
| 245 | 149.7 | 1.006 | row 3, the kick |

A copy that cuts q to a whole number before it works out d takes 150 at y 220 as well, and kicks there instead of walking on. Of the other two balls, (400, 300) falls in row 2, a step back, and (200, 120) in row 1.

How this is known: worked out from the rules and run through the maker's code on a PC.

## The search for a lost ball

Without a ball the same step moves the camera on a zigzag line, and this test finds a turn at the wrong end. Let the mode run with a color set and no ball in the picture, from p = 500 and q = 150 and with both directions up, as after the start of the program. Number the messages on `/servo_controller` from 1; each holds only servos 19 and 22 and lasts 0.2 s:

| Message | Servo 19, servo 22 | What happens |
|---|---|---|
| 1, 2 | 510, 160; 520, 170 | both rise by 10 |
| 15, 16, 17 | 650, 300; 660, 300; 670, 290 | 22 reaches its end, stays for one message, turns |
| 25, 26, 27 | 750, 210; 750, 200; 740, 190 | the same for 19 |
| 36, 37, 38 | 650, 100; 640, 100; 630, 110 | 22 turns at its lower end |
| 76, 77, 78 | 250, 120; 250, 110; 260, 100 | 19 turns at its lower end |

The original also sends a velocity of zero before each of these messages. A copy that [repairs this](app-programs-kick-gestures-actions.md#while-it-searches-for-the-ball-the-robot-steps-on-the-spot) sends one stance, at the beginning of the search and so here before message 1, and no velocity. If the ball is lost while a kick is under way, that stance waits until the kick is over.

How this is known: run through the maker's code on a PC on 2026-12-29.

## Ending the kick mode while it walks

This test looks at what comes last, because that decides whether the robot stands. Feed 30 pictures a second with a ball that is far away, so that velocities go out. End the mode at a random moment, once by `/intelligent_kick/set_running` with false and once by `/intelligent_kick/exit`. Then record for 0.1 s, and repeat this 100 times for each.

In your copy the stance must be the last command every time. In the original a velocity followed it in more than half of 600 tries, which is a [fault](app-programs-kick-gestures-actions.md#the-kick-mode-can-walk-on-after-it-was-ended) not to copy. A single try proves nothing.

How this is known: run through the maker's code on a PC on 2026-12-29, with stand-ins for ROS and the camera.

## The three foot places of the kick

Once the kick has started, its places depend only on the ball that started it. Leg 1 is the left front leg. For the ball (305, 245) in a picture of 640 x 400 its foot goes to these places, in mm ahead, to the left and up from the center of the body:

| Step | Place | When |
|---|---|---|
| 1 | (130, 160, -50) | start of the leg's motion |
| 2 | (295, 25, -50) | 0.5 s later |
| 3 | (160, 140, -70) | 0.5 s after that |

A stance goes out directly before step 1. If the ball is still there afterwards, one message on `/controller/traveling` follows 0.5 s after step 3: `gait` 2, `stride` 30, `height` 15, `direction` 3.1416, `time` 1, `steps` 2. "Kicking" is cleared 2.0 s later. If the ball was forgotten before the kick thread began, nothing is sent at all.

Only the second place follows from the ball. Read all three from the calls of `set_leg_position`, because `/servo_controller` shows servo positions and not places.

If `set_running` false comes 0.2 s after the first of them, the original sends the other two all the same. That is a [known fault](app-programs-kick-gestures-actions.md#a-kick-that-has-begun-cannot-be-stopped); a copy that repairs it stops there and sends the stance.

How this is known: worked out from the rules and run through the maker's code on a PC on 2026-12-29.

## A new pick while a named color is in use

The last test returns to the start of the ball's way, the color, and looks at what a request leaves alone. Choose a color by name with `/intelligent_kick/set_color`, and show a ball of it. Then call `/intelligent_kick/set_target_color` with a point on the ball. The program now needs ten pictures to learn the color at that point.

The ball stays known in all ten pictures of the pick. If your copy loses it, it takes the old color away when the pick begins; the original keeps it until the pick is over.

How this is known: worked out from the rules and run through the maker's code on a PC, on 2026-12-29 like all results of this page. The rules were worked out with a small program of our own.

**Next:** [the dances](app-programs-dances.md), the last program of the package `app`.

## Open questions

No result here needs the robot. What only the robot can show is listed on [ball kicking and hand signs](app-programs-kick-gestures-actions.md#open-questions).

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
