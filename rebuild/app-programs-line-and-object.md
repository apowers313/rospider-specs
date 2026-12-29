<!--
title: "App programs: line following and object tracking"
description: "How to write the two modes that steer by a color in the camera picture -- choosing a color, searching the picture step by step, the rules that turn a place into a velocity, and tests."
part: rebuild
status: draft
order: 73
group: The robot programs
-->
# App programs: line following and object tracking

Line following and object tracking steer the robot by a color in the camera picture. The first walks along a line of that
color. The second walks up to a colored object and keeps it at a fixed place in the picture. A client, which is any
program that calls their services, chooses the color and switches the walking on and off. Both send velocities to the walking
program (`/controller`), which moves the legs. You write both yourself, with OpenCV for the pictures, inside the frame that
the modes of the maker's phone app share. Remember one consequence: when line following loses its line or sees an obstacle, it sends
nothing, so the robot walks on.

This page rests on the maker's code, read completely, as it is on the examined robot. Neither mode was run on the robot, so how well they
follow on the floor is not known. For the tests, the parts of the original that search a picture were run on a desk computer with made-up pictures.
Read first: [the frame, with services, topics, replies, start and end](app-programs-lidar-line-tracking.md#the-frame-all-modes-share).

<!-- BEGIN GENERATED hazards id=app-mode-keeps-walking form=short -->
- HAZARD: A running app mode (line following and others) keeps the robot walking if the program or phone that started it disappears. ([full text](../api/maker-applications.md#start-and-leave-a-mode))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

The drawing shows the way of one picture. The two programs share its beginning and part once the pixels of the color are marked. Only
line following also listens to the lidar.

```mermaid
flowchart TB
  P["Camera picture"] --> K{"Is a color<br/>known?"}
  K -->|"no, one is<br/>being picked"| Q["Average the color<br/>at the picked point"]
  K -->|yes| M["Mark the pixels<br/>of that color"]
  M --> L["Line following:<br/>find the line in 3 bands"]
  M --> O["Object tracking:<br/>find the largest area"]
  S["Lidar scan"] -->|"obstacle<br/>or none"| LV
  L -->|"place of the line"| LV["Fixed speed,<br/>turn toward the line"]
  O -->|"place of the object"| OV["Steps of speed<br/>and turning rate"]
  LV -->|velocity| W["Walking program<br/>/controller"]
  OV -->|velocity| W
```

## How it works

Follow one picture of a line, with the color known and the mode running. The program copies the picture and cuts three narrow bands out of its lower half.
In each band it marks the pixels whose color lies within the limits. It takes the largest marked area for the line,
and the middle of that area for the line's place. The three places are weighed into one, the nearest band most.

The distance of this place from a wanted column of the picture becomes an angle, and the angle becomes a turning rate. The rate goes out
together with a fixed forward speed, as one velocity on the topic `/controller/cmd_vel`. The copy, with the areas drawn in, is
published for the client's screen.

Object tracking works on the whole picture, shrunk to a quarter of its area, and uses only the largest marked area. It walks
forward or backward and turns until that area is at the wanted place.

This has three consequences:

- **Both programs work at the pace of the camera.** When pictures stop, commands stop too, and the last velocity goes on.
- **A lost target does not end the walk.** Line following then sends nothing. Object tracking sends a velocity of zero, and with that the robot steps in place.
- **The client ends the walk,** with `set_running` false or with `exit`. Both make the program send the *stance*, a message on
  `/controller/traveling` that ends a walk at once and puts the legs in the standard standing pose.

How this is known: Hiwonder's code (`line_following.py`, `object_tracking.py`). That a zero velocity steps in place is read from
[the walking program](../api/walking.md#walk-at-a-velocity), not tried.

## What you need

Both programs are Python, belong to the ROS package `app`, and use the same parts. OpenCV searches the pictures. The [shared libraries](maker-libraries.md) hold two helpers:

- The [`ColorPicker`](maker-libraries.md#color-picker-appcommoncolorpicker) learns a color from the pictures.
- The [controller class](maker-libraries.md#controller-sdkpid) turns an error, the distance from the wanted place, into a command. It has three gains: P acts on the error, I on its sum over time, and D on
  its change. Its wanted value stays 0 in both programs, so its output has the opposite sign of what it is given.

The versions are on the page of the frame, under [what you need](app-programs-lidar-line-tracking.md#what-you-need); the package and what starts the programs are under
[package and launch files](app-programs-launch-files.md).
The window that shows the pictures on the robot's own screen is on the page of the frame too, under [debug mode](app-programs-lidar-line-tracking.md#debug-mode).

How this is known: Hiwonder's code.

## Colors: picked or named

Before a program can search, it needs a color, and both programs get it in the same way. The client points at a place in the picture, or it gives a name. Each
program holds either a picked color or a name, and the last call decides.

Colors are compared as Lab values: L is lightness, A runs from green to red, B from blue to yellow. All three are on OpenCV's 8-bit scale, 0 to 255.

### A color picked in the picture

The service `set_target_color` takes a point, with x and y from 0 to 1, counted from the upper left corner. The program then does this:

1. Drop the present color and make a [`ColorPicker`](maker-libraries.md#color-picker-appcommoncolorpicker) for the point.
2. Hand it each new picture. Line following takes the average of 5 pictures, object tracking of 10. Meanwhile search nothing and send no velocity.
3. With the picture that completes it, store the average as Lab and as RGB (red, green, blue). Begin the search with the next picture.

A call with x and y both -1 stops the picking and leaves no color. Without a color and without a picker at work, both programs only publish
the picture. They then send no velocity, not even zero, and no stance, whether the mode runs or not. This is also the state after `enter`, if the mode was last used with a picked color.

A pixel belongs to the picked color if each of its Lab values lies within the limits of this table. L0, A0 and B0 are the stored average, and t is the threshold:

| Value | Lowest | Highest |
|---|---|---|
| L | whole part of (L0 - 100 t) | whole part of (L0 + 100 t) |
| A | whole part of (A0 - 50 t) | whole part of (A0 + 50 t) |
| B | whole part of (B0 - 50 t) | whole part of (B0 + 50 t) |

"Whole part" cuts toward zero. The threshold is 0.5 after `enter`. The service `set_threshold` stores any number unchecked, and it acts from the next picture on.

### A color chosen by name

The service `set_color` stores the text that it gets and answers true, whatever the text is. Only five names work: those of the table `range_rgb` in the module `sdk.common`.
Their limits come from a file, so the threshold plays no part.

The file is `/home/ubuntu/software/lab_tool/lab_config.yaml`. In it the limits stand under `lab`, then `Stereo` (written into both programs), then the name, then
`min` and `max`, each a list of L, A, B. It is read once, at the start of the program, so a change takes effect after a restart. The limits of the examined robot are on
[camera calibrations](camera-calibrations.md#the-limits-in-the-file). Each name also has a color of its own for drawing:

| Name | Drawn with, and answered by `get_target_color` |
|---|---|
| `red` | 0, 50, 255 |
| `green` | 50, 255, 0 |
| `blue` | 255, 50, 0 |
| `black` | 0, 0, 0 |
| `white` | 255, 255, 255 |

The last column is in the order blue, green, red, but the programs use it as red, green, blue. So `get_target_color` answers `0,50,255` for red, and object tracking
draws a blue ring around a red object. After a picked color both are right.

Any other name, or a name without limits in the file, gives one of three results:

- **Unknown or empty name.** Line following sends the stance for every picture, whether the mode runs or not. Object tracking sends no command. Both still publish the picture.
- **`yellow`.** The file holds it, but these two programs treat it as unknown, because `range_rgb` lacks it. All limits are on [camera calibrations](camera-calibrations.md#color-limits).
- **A name that `range_rgb` holds and the file lacks.** It ends the program with the next picture.

`enter` empties the name but does not switch back to picking. So a mode that was once used with a name has an empty name after each later `enter`, until a color is chosen.

### What `get_target_color` answers

A client asks this service whether a color is known. The program keeps the color of the last search, and a call that changes the choice does not always
drop it, so the answer can be an old one. This is what a client sees:

| After | Answer |
|---|---|
| `enter`, `exit`, or any `set_target_color` | no color, until the picker is done |
| `set_color`, before the next picture | still the color from before, or none if there was none |
| `set_color` with a known name, from the next picture on | that color, whether the mode runs or not |
| `set_color` with an unknown name | the color from before, for as long as the name stays |

`set_color` also ends a picker at work: it gets no more pictures, and a later `set_target_color` makes a new one.

### The picture that both programs publish

The client sees what the program sees, because every picture after `enter` comes back with marks drawn in, running or not. The camera sends pictures of 640 x 400 [in the order blue, green, red](lidar-and-camera-camera-driver.md) (`bgr8`). Both programs turn them into
RGB, with `imgmsg_to_cv2(message, "rgb8")` of `cv_bridge`, and draw into a copy. Whoever takes the bytes as they come exchanges red and blue. They publish the copy on `/<mode>/image_result` as `rgb8`, in the same size and with an empty header. The search and its drawing
also go on while the mode does not run, so that the client sees what would be followed. The drawing colors below are red, green, blue.

### Errors while a picture is worked on

An error, for example from OpenCV, ends the original in some cases and is only logged in others. A program that ends sends no stop. The two programs differ:

| While | Line following | Object tracking |
|---|---|---|
| turning the camera's message into an array | not caught: the program ends | not caught: the program ends |
| picking | logged, picture published, picking goes on | not caught: the program ends without a stop |
| searching for a picked color | logged, picture published | logged, picture published |
| searching for a named color | not caught: the program ends | not caught: the program ends |

A point that lies one pixel left of or above the picture [causes such an error](maker-libraries.md#color-picker-appcommoncolorpicker) while picking. In your copy log all errors and publish the picture.

How this is known: Hiwonder's code (`line_following.py`, `object_tracking.py`, `sdk/common.py`) and the file `lab_config.yaml` of the examined robot.

## Line following

With a color known, line following answers three questions: where the line is, how fast to turn toward it, and whether something stands in the way.

### Services of line following

Three services begin, end and switch the mode. The *arm pose* is the [usual pose of the arm](app-programs-lidar-line-tracking.md#two-commands-that-every-mode-uses); the bands described below belong to what the camera sees from it.

- `enter`: set the name to empty, no obstacle, not running, no picked color, threshold 0.5, and make a new steering controller. Subscribe to pictures and scans unless that is already done. Send the arm pose.
  It sends **no** stance, so a walk under way goes on.
- `exit`: end both subscriptions, forget the picked color, set threshold 0.5 and not running, and send the stance.
- `set_running`: store the value; for false also send the stance. In the maker's public code every call sends a zero velocity and the stance.

### The line in one picture

The line is searched in three bands across the full width, one by one. Top and bottom are shares of the picture's height h, cut to whole rows. The bottom row is not included.
The nearest band has the greatest weight:

| Band | From | To | Rows of 400 | Weight |
|---|---|---|---|---|
| near | 0.81 | 0.83 | 324 to 331 | 0.7 |
| middle | 0.69 | 0.71 | 276 to 283 | 0.2 |
| far | 0.57 | 0.59 | 227 to 235 | 0.1 |

In each band:

1. Cut the band out and convert it from RGB to Lab (8 bits).
2. Blur it: Gaussian blur, 3 x 3, sigma 3.
3. Mark the pixels within the limits (`inRange`).
4. Erode once (shrink the marked areas at their edges), then dilate once (let them grow again), each with a 3 x 3 square.
5. Find the outer outlines (`RETR_EXTERNAL`, `CHAIN_APPROX_TC89_L1`). Keep the one with the largest area, if that is above 30 square pixels.
6. Lay the smallest turned rectangle around it (`minAreaRect`), take its corners with `boxPoints` and cut them to whole pixels. The middle between the first and the third corner, in the order of `boxPoints`, is the line's place.
   For a tilted line the second and the fourth can give a middle up to a pixel away, because the corners were cut.
7. Add the band's top row to the rows of the corners. Draw the rectangle (0, 255, 255; 2 wide) and a full dot at the middle (0, 0, 255; radius 5) into the whole picture, not only into the band, so both reach a little beyond it.
   The middle can lie on a half pixel; cut it for the dot, but keep the half for x below.

The columns of the three places, x_near, x_middle and x_far, then become one column x:

    x = 0.7 x_near + 0.2 x_middle + 0.1 x_far

A band without a line adds nothing, and the sum is **not** divided by the weights that were found. So a line that is missing from a band seems to lie further left than it does.
If the sum is 0, there is no line. Otherwise the deflection a, in radians, is

    a = -arctan( (x - w / 1.8) / (h / 2) )

where w is the width and h the height of the picture in pixels. The wanted column is thus w / 1.8, which is 355.6 of 640, a little right of the middle. Why is not known.
A line left of that column gives a positive a.

### From the line to a velocity

The deflection now becomes a velocity: `linear.x` is the speed ahead and `angular.z` the turning rate, positive to the left. For each picture, if the mode runs, there is a line, and no obstacle is noted:

1. Update the controller (P 1.1, I 0, D 0) with a. Its output is u = -1.1 a.
2. If u is not 0, send `linear.x` 0.05 m/s and `angular.z` = -u / 5, limited to 0.35 rad/s either way. This equals 0.22 a. A line on the right gives a negative rate, a turn to the right.
3. If u is exactly 0, send the stance. With a picture 640 wide this practically never happens.

Otherwise clear the controller and send nothing. The robot then walks on with the last velocity.

With a 640 x 400 picture the rate stays within -0.21 and 0.23 rad/s, so the limit never acts. The speed is the same in bends as on a straight line.

### The obstacle note

The third question is answered by the lidar. Each scan updates one yes-or-no note, which the steps above read. The program looks at a sector of 45 degrees ahead, 22.5 to each
side, and this angle is fixed. The sector is built [as in the lidar program](app-programs-lidar-line-tracking.md#the-sector).

1. If one side has no valid reading, change nothing.
2. If the nearest reading of either side is below 0.4 m, note an obstacle.
3. Else add 1 to a counter. When it passes 5, set it to 0 and clear the note.

The counter also runs while the way is free, and an obstacle does not set it back. So the note goes after 1 to 6 clear scans, and they need not follow each other. `enter` clears the note but not the counter.

The note only keeps new velocities back. It does not stop a robot that already walks.

How this is known: Hiwonder's code (`line_following.py`). The range of the rate was worked out from the formula.

## Object tracking

Object tracking uses no lidar and no bands. It finds one object and steers in two directions at once: ahead or back by the object's row, left or right by its column.

### Services of object tracking

The same three services begin, end and switch this mode, but its `enter` also changes how the robot walks:

- `enter`: set not running, threshold 0.5, no color, name empty. Subscribe to pictures unless that is done. Send the arm pose. Send one `CmdParam` on `/step_controller/cmd_param`: `pose` `DEFAULT_POSE`, `gait` 1 (ripple), `height` 10, `period` 1.0.
- `exit`: end the subscription, forget the picked color, set threshold 0.5 and not running, and send the stance.
- `set_running`: store the value; for false also send the stance.

A gait is the order in which the feet take turns; [ripple](../api/walking.md#how-the-feet-take-turns) is one of two in use. On the `CmdParam` message the walking program drops a walk under way and takes
the stance in 2 s, so unlike line following this `enter` ends a walk. It keeps gait, step height (mm) and period (s) for every later velocity, also of other programs. `exit` does not set them back; the values at power-on are 2, 20 and 1.0.

In the maker's public code leaving or switching off sends a zero velocity before the stance.

### The object in one picture

The search takes the whole picture, but a small copy of it:

1. Shrink the picture to 320 x 200 (OpenCV's default, linear) and convert it to Lab.
2. Gaussian blur, 5 x 5, sigma 5.
3. Mark the pixels within the limits; erode once and dilate once with a 3 x 3 square.
4. Find the outer outlines with all their points (`CHAIN_APPROX_NONE`). Drop those of 40 square pixels (of the small picture) or less.
5. Take the largest and its smallest enclosing circle. Scale middle and radius back to the full picture of width w and height h: x and the radius by w / 320, y by h / 200. Keep the fractions; the errors below are worked out with them.
6. Draw a full dot (255, 255, 0; radius 15) at column 320, row 350, and a ring of the target color, 2 wide, around the object. Only for the ring cut middle and radius to whole pixels. Without an object draw nothing.

For the same ring to the pixel divide by 320 or 200 first and multiply then; the other order moves it by one pixel in a few pictures out of ten thousand.

The code also has a rule that follows the circle nearest to the last one. But the last one is never stored, so the largest always wins.

### From the object to a velocity

The aim is to bring the object to column 320 and row 350, near the lower edge. In the maker's public code the row is 300. The errors are e_x = x - 320 and e_y = y - 350, in pixels of the full picture.
Each has a controller of its own:

| Controller | P | I | D | Updated with | Sets |
|---|---|---|---|---|---|
| distance | 0.002 | 0 | 0 | e_y | `linear.x` in m/s |
| turn | 0.009 | 0 | 0.001 | e_x | `angular.z` in rad/s |

The output of each is limited, and the limit depends on the size of the error:

| Error, either way | Output limited to | In effect |
|---|---|---|
| e_y more than 60 | 0.05 m/s | +0.05 for an object higher in the picture, -0.05 for a lower one |
| e_y more than 30, up to 60 | 0.01 m/s | +0.01 or -0.01 |
| e_y 30 or less | none | 0; clear the controller |
| e_x more than 40 | 0.1 rad/s | -0.1 for an object on the right, +0.1 on the left |
| e_x 40 or less | none | 0; clear the controller |

The limits always cut the proportional part, so these are steps and not a smooth law. Only the D part of the turn can change that. It answers to the change of the error, so with a picked color an object that moves quickly toward the
middle can weaken or reverse the turn.

What is sent depends on the state of the mode at each picture:

| State | Velocity | Controllers |
|---|---|---|
| running, color known, object found | from the table above | updated or cleared as above |
| running, color known, no object | zero, which makes the robot step in place, not stand | neither updated nor cleared |
| not running, color known | none | both cleared after the picture |
| picker at work, no color, or unknown name | none | not used |

How long the controllers live differs between the two kinds of color:

- **Picked color.** Both are made new with the picture that completes the picking, and live until the color is dropped. So when a lost object comes back, the D part compares with the place where it was last seen, over the whole time since then.
- **Named color.** The original makes new controllers for each picture. So the D part always has the sign of the error and changes nothing.

How this is known: Hiwonder's code (`object_tracking.py`, `step_controller.py` for the walking settings). "In effect" was worked out from the gains and limits. That a zero velocity steps in place is read from the walking program, not tried.

## Check your copy

The tables below tell whether your copy decides like the original. They need no robot, and nothing moves: replace the publishers by lists and hand the callbacks made-up messages. Use the real OpenCV, because the numbers rest on its outlines and circles. Set by hand
`time.time()`, which the controllers read, and any other clock that your copy uses.

### Test the line

Use white pictures of 640 x 400 with upright bars of pure red (255, 0, 0). Set the color name `red`, running, and no obstacle. Allow a difference of 0.005 for a and 0.001 for the rate.

| Bar, columns (both included) | x | a in rad | Expected `linear.x`, `angular.z` |
|---|---|---|---|
| 310 to 329 | 319.5 | 0.178 | 0.05, +0.039 |
| 90 to 109 | 99.5 | 0.908 | 0.05, +0.200 |
| 530 to 549 | 539.5 | -0.744 | 0.05, -0.164 |
| 346 to 365, only in rows 320 to 399 | 248.9 | 0.490 | 0.05, +0.108 |
| 318 to 321 (4 wide) | none | none | nothing: no area is above 30 |
| 318 to 322 (5 wide) | 32.0 | 1.017 | 0.05, +0.224: only the far band, which has 9 rows, sees it |
| 318 to 323 (6 wide) | 320.5 | 0.174 | 0.05, +0.038 |
| none | none | none | nothing |

Rows four and six show the missing division: the line is where it should be, but the robot turns left. A copy with the division gives 0.000 rad and a rate of 0.000 in row four, and 0.176 and +0.039 in row six. All other rows stay.

A tilted line tells whether you took the right corners. Color a pixel red if its column differs by at most 9 from 500 - row / 2, with rows counted from 0. Then a must be 0.0495 and the rate +0.0109, both within 0.0005. With the other two corners a is 0.0472.
Another version of OpenCV may give the corners in another order (inferred); for the walk the difference means nothing.

Two short checks belong to the color. With the name `red`, `set_threshold` with 0.01 must change nothing. Then set running, pick a point, and show pictures that are red all over: no velocity may come while the picker works, and the first comes with the sixth picture (in object tracking with the eleventh).

Then test the obstacle note. After one scan with 0.39 m at 20 degrees no velocity may come. A reading of 0.39 m at 24 degrees must not set the note.
Starting with counter 0, the note must go with the sixth clear scan. Now start again with counter 0. Give three clear scans, call `enter`, and set color and running once more. After an obstacle the note must then go with the third clear scan, because `enter` keeps the counter.
A scan with 0.39 m on the left but no valid reading on the right must not set the note.

### Test the object

Use white pictures of the same size with a disc of pure red, radius 20, name `red`, running.

| Middle of the disc | Expected `linear.x`, `angular.z` |
|---|---|
| 320, 350 | 0, 0 |
| 320, 250 | +0.05, 0 |
| 320, 305 | +0.01, 0 |
| 420, 350 | 0, -0.1 |
| 220, 200 | +0.05, +0.1 |
| radius 3, anywhere | 0, 0 |

These rows do not test the D part of the turn. For it, pick the red with `set_target_color`, set the program's clock by hand, and show discs in row 350, one picture every 0.033 s. Compare `angular.z`:

| Columns of the disc, picture by picture | Color picked | Color named |
|---|---|---|
| 600, 460 | -0.1, +0.1 | -0.1, -0.1 |
| 600, no disc, 460 | -0.1, 0, +0.1 | -0.1, 0, -0.1 |

A copy that clears the controllers when the object is lost gives -0.1 at the end of the second row with the picked color.

To see that the largest object wins and not the one nearest to the last, use the picked color again. Show a disc at column 100, row 350, then the same disc with a second one of radius 40 at column 540, row 350. The first picture gives +0.1, the second -0.1.
Without any color, directly after `enter` and `set_running` true, a picture must bring no velocity at all.

### Test the picking

Show pure red pictures and pick a point. Line following must have a color after the fifth picture, object tracking after the tenth. The Lab value is 136, 208, 195, and `get_target_color` answers `255,0,0`.
At t = 0.5 the limits are 86, 183, 170 and 186, 233, 220.

Then call `set_color` with `red`. The answer is still `255,0,0`, and after one more picture `0,50,255`. A copy that puts the order right answers `255,50,0`.

Only a picked color shows whether the threshold works. Pick pure red in line following, set running, and show a bar in columns 310 to 329 of a paler red. The table says for which threshold the line is found, which gives 0.05 and +0.039:

| Color of the bar (its Lab value) | t = 0.9 | t = 0.5 | t = 0.3 | t = 0.1 |
|---|---|---|---|---|
| 230, 30, 30 (126, 199, 181) | found | found | found | nothing sent |
| 200, 60, 60 (119, 183, 160) | found | nothing sent | nothing sent | nothing sent |

### Test the messages and the marks

A copy can steer correctly and still send too much or too little. Record all publishers, and compare what each call brings. "Stance" is the message described with [the frame](app-programs-lidar-line-tracking.md#two-commands-that-every-mode-uses):

| Call or input | Line following | Object tracking |
|---|---|---|
| `enter` | the arm pose, no stance | the arm pose and one `CmdParam` (`DEFAULT_POSE`, 1, 10, 1.0) |
| `set_running` false | one stance | one stance |
| `exit` | one stance; no subscription is left | the same |
| a picture with the name `pink` | one stance and the picture | the picture |
| `set_color` `red`, one picture, `exit`, `enter`, one picture | one stance and the picture with the last one; `get_target_color` answers false | the picture; `get_target_color` answers false |

Then look at the published pictures, with the name `red`:

- Line following, bar in columns 310 to 329: three frames in 0, 255, 255 and three dots in 0, 0, 255 with their middles in column 319 and rows 327, 279 and 231. The frames cover rows 323 to 332, 275 to 284 and 226 to 236, and columns 309 to 330. A copy that draws only inside the bands lacks the first and last of these rows.
- Object tracking, disc with the middle at 200, 200: a ring in 0, 50, 255 on the edge of the disc, in columns and rows 178 to 220, and the dot in 255, 255, 0 at 320, 350.

How this is known: every number and answer of these tests was given by the original's own classes, the two nodes included, on 2026-12-29 on a desk computer with OpenCV 4.11.0, with ROS replaced by lists and the clock set by hand. The
limits follow from the code. Nothing was run on the robot.

## What a rebuild should not copy

The original has three faults on which no other program depends. The worst is the first, because it turns the robot away from a line that lies straight ahead; the second also changes what the legs do.
Build your copy like the original first and pass the tests. Repair the faults then. The tables above show the original; where a repair changes a result, the text beside the table gives the new one.

<!-- BEGIN GENERATED problems page=rebuild/app-programs-line-and-object.md -->
### Line following turns left when it sees only part of the line

- **Affects:** `/line_following`
- **What you see:** When the line shows only in the nearest or only in the far part of the picture, the robot turns to the left although the line is straight ahead.
- **Why:** The places of the line in three bands of the picture are weighted and added, but the sum is not divided by the weights of the bands in which the line was found.
- **What to do:** In your own copy divide by the weights that were found. On the original keep the line visible in all three bands.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/line_following.py, class LineFollower

### A color chosen by name disturbs the next use of the mode

- **Affects:** `/line_following`, `/object_tracking`
- **What you see:** After `set_color` was used once, a later `enter` does not go back to picking. Until a color is chosen, line following tells the robot to take the standard stance for every picture, and object tracking does nothing.
- **Why:** `enter` empties the name of the color but not the note that a name is in use.
- **What to do:** Choose a color directly after `enter`, or call `set_target_color` with -1 and -1.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/line_following.py, functions enter_srv_callback and image_callback; robot:/home/ubuntu/ros2_ws/src/app/app/object_tracking.py, functions enter_srv_callback and image_callback

### The answer for a named color has red and blue exchanged

- **Affects:** `get_target_color` of `/line_following` and `/object_tracking`
- **What you see:** After red was chosen by name the answer is `0,50,255`, and object tracking draws a blue ring.
- **Why:** The table of names holds blue, green, red, and the programs use it as red, green, blue.
- **What to do:** Turn the order round for a color that you chose by name. In your own copy do it in the program.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/line_following.py, function get_target_color_srv_callback; [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/common.py, range_rgb
<!-- END GENERATED -->

### Send a stop when the target is lost

The original also lacks a stop, and the last velocity goes on without one. In your copy send `Traveling` with `gait` 0 and `time` 1.0, once, and only if the last command was a velocity of yours. The original gives no times for this; those of the table are suggestions of this page:

| Case | Send the stop | Until then |
|---|---|---|
| the line is lost | after 0.5 s without a line in any picture | send nothing, like the original |
| the object is lost | after 0.5 s without it in any picture; send no more zero velocities after it | send the zero velocity, like the original |
| an obstacle is noted | at once | -- |
| no color to search for: one is being picked, none is known, or the name is unknown to object tracking | after 0.5 s of such pictures | send nothing, like the original |
| line following is entered again during a walk | at once | -- |
| the pictures stop | about 1 s after the last one; use a timer | -- |
| the program ends | before ROS shuts down ([how](app-programs-launch-files.md#end-a-program-with-a-stop)) | -- |

In short, every picture without a target counts while the mode runs, whatever the reason. Entering object tracking again needs no stop, because its `CmdParam` message ends the walk, and for an unknown name line following already sends the stance.

Do not stop at the first picture without a target, because the [stop](walking-program-commands.md#the-stop-gait-0) makes the original walking program finish its step and handle nothing else until then. One missed picture would make the robot halt and start again.
Nothing special is needed to go on: the next picture that shows the target, with no obstacle noted, brings a velocity again, and with it the robot walks.

How this is known: Hiwonder's code for what is missing. The repair is a proposal of this page and was not tried on the robot.

## What it must copy to stay compatible

Other programs and the client rely on four things, so keep them as they are:

- The services, replies and node names of [the frame](app-programs-lidar-line-tracking.md#the-frame-all-modes-share).
- The arm pose, because bands, rows and gains belong to what the camera sees from there.
- The order of events when a color is picked: the reply comes first, the color some pictures later. A client asks `get_target_color` until it answers true.
- `lab_config.yaml` with its nesting, because the maker's color tool writes it.

**Next:** [ball kicking and hand signs](app-programs-kick-gestures-actions.md), the remaining programs that act on the camera picture.

## Open questions

What the two programs compute is settled. How well they follow on the floor is not known, because neither was run.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Check your copy:** with the robot on a stand (its legs will walk in the air) and the camera program stopped, enter each original mode, publish the made-up pictures of the tables on `/depth_cam/rgb/image_raw`, record `/controller/cmd_vel`, and enter any row that differs.
- TODO(robot-on): **The line in one picture:** enter how far ahead of the robot the three bands lie on the floor in the usual arm pose, and which column of the picture is straight ahead.
- TODO(ask-maker): **The line in one picture:** ask why the wanted column is the width divided by 1.8.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/app/app/common.py, class Heart
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/driver/sdk/sdk/common.py, range_rgb

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
