<!--
title: Quick start
description: "From switching the robot on to five steps across the floor -- what to check first, the way into its programs, the stop, the walk, and how to switch it off without dropping it."
part: overview
status: draft
order: 2
-->
# Quick start

At the end of this chapter the robot has walked five steps across the floor on a command that you typed, and
you have switched it off without dropping it. You need the robot with a charged battery, a flat floor with a meter free
ahead of it, and a computer with Wi-Fi and an SSH client. The commands are short, but they work in one place only: inside
the robot, where its own programs run. So the chapter first takes you there, then lets you look without moving
anything, and only then walks. What the parts of the robot are is on the [system overview](system-overview.md). The robot does not watch over itself, so what protects it is free space and your
hand near the power switch.

Not every step was tried. On the examined robot the login, the shell in the container and the list of topics (steps 4, 6 and 7) were used as
shown or in a close form. The standing pose and the walk (steps 10 and 11) were sent there by a program with exactly
these values; the command lines printed here have not been typed. The stop, the battery command and the shutdown have not been
tried in any form. The rest is the maker's manual and code; [each step has its source](#how-each-step-is-known) below.

These three can happen at any step:

<!-- BEGIN GENERATED hazards id=charger-while-on form=short -->
- HAZARD: Never switch the robot on while its charger is plugged in. ([full text](../hardware/power.md#charge))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=gamepad-moves-robot form=short -->
- HAZARD: The gamepad is live whenever the robot's programs run; a touched stick makes the robot walk. ([full text](../api/using-display-and-controls.md#gamepad))
<!-- END GENERATED -->

## How you reach the robot's programs

You type in three places, one inside the other. Your own computer reaches the robot's computer over Wi-Fi. From there
one command leads into the container, a closed-off second system in which ROS 2 runs, the messaging system of the robot's
programs. The drawing shows the way in, and what your message does there: the walking program (`/controller`) receives it and moves the
legs.

```mermaid
flowchart TB
  you[Your computer] -- "ssh, steps 3 and 4" --> robot
  subgraph robot [The robot]
    direction TB
    host[Its computer, Ubuntu 18.04] -- "docker exec, step 6" --> box[Container with ROS 2]
    box -- "message, steps 10 and 11" --> walk["Walking program, /controller"]
    walk --> legs[Six legs]
  end
```

The command `exit` takes you back out by one place. If a command is not found, you are most likely one place too far
out.

## Before you begin

Check these four things while the robot is still switched off.

- **It is the same robot.** The commands come from the version with a Jetson Nano computer and the maker's software V1.1.0. With another
  computer or version, treat every name here as unproven; [as examined](as-examined.md) shows how to compare.
- **The battery is joined and charged.** Before the very first start, check that the battery's plug is joined. Charge
  with the robot switched off, then unplug the charger; [power](../hardware/power.md#charge-switch-on-switch-off) has the steps.
- **There is room.** Choose a flat floor away from edges and stairs, with free space all around, at least a meter ahead,
  and nothing in reach of the arm.
- **The gamepad is off,** because a touched stick makes the robot walk.

If you charge first, mind which socket you use, because the plug of the charger may fit two of them:

<!-- BEGIN GENERATED hazards id=charger-in-computer-socket form=short -->
- HAZARD: Never plug the 12.6 V battery charger into the round supply socket of the computer; that input is made for 5 V. ([full text](../hardware/power.md#charge))
<!-- END GENERATED -->

## Switch on and log in

The robot moves by itself while it starts, so put it down before you touch the switch.

1. **Stand the robot on the floor in its starting posture.** The maker shows the right and the wrong posture in photographs in
   [Hiwonder's manual, chapter 1](references.md#maker-manual-chapter-1) section 1.3.2.2, and warns that a wrong one can stall
   the servos.

2. **Switch on, take your hands off the joints, and wait.** The switch is on the right side of the robot. You should see legs
   and arm move to the standing posture, and hear one short beep at the end, about two and a half minutes after the computer has begun to
   start. If no beep comes, go by the list of running programs instead, because the beep follows a fixed wait and tests nothing:
   [how to tell that the robot is ready](../software/startup.md#how-to-tell-that-the-robot-is-ready).

3. **Join the robot's Wi-Fi network.** With its factory settings the robot opens a hotspot whose name begins with `WN`. The manual prints the
   password in section 1.4.2.1. Your computer should connect; it has no internet while it is in this network. If you find no such
   network, the robot may have joined another one: read its address from the second line of
   [the display](../hardware/display-and-controls.md#display) in the front plate, and see
   [network](../software/network.md#connect-to-the-robot).

4. **Log in to the robot's computer** with the user name and password that the manual prints in the same section. In the
   hotspot its address is the one in this command:

   ```sh
   ssh <user name>@192.168.149.1
   ```

   You should get a prompt of the robot's own system. If there is no answer, check that your computer is still in the robot's
   network.

5. **Change the password,** because the present one is printed in a public manual. The steps are on
   [accounts and security](../software/accounts-and-security.md#do-these-first). You need to do this only once.

## Look before you move

Nothing in this part moves the robot. It shows that you are in the right place and that the programs run.

6. **Open a shell in the container.**

   ```sh
   docker exec -it -u ubuntu -w /home/ubuntu rospider /bin/zsh
   ```

   The command `echo $ROS_DISTRO` should now print `humble`. If Docker says that the container is not running, see
   [recover from a fault](../software/operations.md#recover-from-a-fault). More on this shell is on
   [the container](../software/container.md#getting-a-shell-with-ros-ready).

7. **List the topics,** the named channels on which the robot's programs exchange messages.

   ```sh
   ros2 topic list -t
   ```

   One line should be `/controller/traveling [kinematics_msgs/msg/Traveling]`, the topic that makes the robot walk. If it is
   missing, the programs are not up yet: wait a little and repeat, then see
   [recover from a fault](../software/operations.md#recover-from-a-fault).

8. **Read the battery voltage.**

   ```sh
   ros2 topic echo --once /ros_robot_controller/battery
   ```

   The number is in millivolts. The examined robot reported about 11800 before its first walk. Below 10000, or when the buzzer keeps
   beeping, stop and charge. Do not wait for the beeping, because it starts only after about 10 seconds below 9600.

Do not go on to read the servos in the same way. It looks just as harmless, but it is not:

<!-- BEGIN GENERATED hazards id=servo-state-request-ends-driver form=short -->
- HAZARD: Asking through ROS for a servo's voltage or torque state ends the program that drives all 24 servos. ([full text](../api/servo-control.md#ask-a-servo-where-it-really-is))
<!-- END GENERATED -->

## Walk

The walk comes in three steps, and the stop is prepared first, because once the robot walks there is no time to type. The
stop has two limits. The robot finishes the step it is in, and the command itself needs some time to start (not measured), so on
a walk this short it may come too late. The free space is your real protection.

9. **Prepare the stop in a second window.** Log in once more (step 4), open a shell in the container (step 6), type this line, and
   do **not** press Enter:

   ```sh
   ros2 topic pub --once /controller/traveling kinematics_msgs/msg/Traveling "{gait: 0, time: 1.0}"
   ```

   Press Enter only if you need to stop early. If the robot does not stop at all, use the power switch; the robot then drops.

10. **Take the standing pose.** Type this in the first window, and wait three seconds:

    ```sh
    ros2 topic pub --once /controller/traveling kinematics_msgs/msg/Traveling "{gait: -2, time: 2.0}"
    ```

    The legs should move into the standard stance within two seconds. If nothing moves, do not send the walk: check that the programs
    run ([how to tell](../software/startup.md#how-to-tell-that-the-robot-is-ready)).

The number of steps is what ends the walk, so never leave `steps` out of the next command and never set it to 0:

<!-- BEGIN GENERATED hazards id=zero-steps-means-forever form=short -->
- HAZARD: A walking command with 0 steps also walks without end. ([full text](../api/walking.md#choose-the-values-of-a-counted-walk))
<!-- END GENERATED -->

11. **Walk five steps.** Type this in the first window:

    ```sh
    ros2 topic pub --once /controller/traveling kinematics_msgs/msg/Traveling \
      "{gait: 2, stride: 40.0, height: 15.0, direction: 0.0, rotation: 0.0, time: 1.0, steps: 5, relative_height: false, interrupt: true}"
    ```

    The robot should walk straight ahead for about 6 seconds and stop by itself. Expect about 0.28 m, because on longer walks
    each step came to 56 to 57 mm. If it goes on walking, press Enter in the second window. What each value means is on
    [walking](../api/walking.md#walk-a-few-steps).

## Switch off

Without power every joint goes limp at once, so the body and the arm must rest on something before the power goes.

12. **Support the robot.** Set it on a stand, or hold the body and the arm.

13. **Shut the computer down.** Leave the container with `exit`, because this command belongs to the robot's computer:

    ```sh
    sudo poweroff
    ```

    Your login ends at once, but the computer is still working. Go on supporting the robot and give it time to stop; how to tell
    that it has stopped is not known yet. Without a login, a button on the robot does the same: see
    [operations](../software/operations.md#shut-down-and-switch-off).

14. **Set the power switch to off** and let the legs sink.

## How each step is known

The fold names the source of every step, for a reader who wants to check one.

<details>
<summary>Sources of the four checks and the 14 steps</summary>

- **Before you begin:** computer and software version were read on the examined robot. The battery's plug, charging and the switch
  are in [Hiwonder's manual, chapter 1](references.md#maker-manual-chapter-1) section 1.3.1 and section 1.3.2. The distances are advice. That the
  gamepad is live is read from the maker's code.
- **Steps 1 and 2:** switch, posture and beep are in [Hiwonder's manual, chapter 1](references.md#maker-manual-chapter-1) section 1.3.2.2, which describes a
  missing beep as a sign of a fault. By the maker's start-up program the beep follows a fixed wait of 100 seconds and no test
  ([known problems](known-problems.md)). The time is that wait added to the start measured on 2026-12-29; it was
  not taken from the switch.
- **Step 3:** the hotspot is in [Hiwonder's manual, chapter 1](references.md#maker-manual-chapter-1) section 1.3.2.2 and section 1.4.2.1;
  not tried. What the display shows, and where it sits, is on [display](../hardware/display-and-controls.md#display) with its sources; nobody has
  looked at the examined robot's display for this spec.
- **Step 4:** the examined robot was read over SSH; the address is the manual's statement.
- **Step 5:** not tried for this spec.
- **Step 6:** run on 2026-12-29 with a single command in place of the open shell.
- **Step 7:** run on 2026-12-29.
- **Step 8:** the value was read on 2026-12-28 by a program; this command itself was not run. The limit is in
  [Hiwonder's manual, chapter 1](references.md#maker-manual-chapter-1) section 1.3.1.1. The start of the beeping is
  read from [Hiwonder's firmware file](references.md#maker-control-board-firmware) and was most likely heard once on the examined robot (reported by its owner).
- **Step 9:** the stop is read from the maker's code and has not been tried in any form.
- **Steps 10 and 11:** on 2026-12-28 a program sent the stance and the walk with exactly these values, and the robot did this. The
  command lines printed here have not been run. The distance is worked out from the measured length of a step.
- **Steps 12 to 14:** that the robot drops without power is inferred. The command is Ubuntu's own. This order of steps was not recorded on the
  examined robot.

</details>

**Next:** read [hazards](hazards.md) before you let a program of your own walk. Then [control layers](../api/control-layers.md) says which
interface to use. A first program that moves nothing can write a line on the display or beep:
[display, buzzer, lights, buttons and gamepad from a program](../api/using-display-and-controls.md).

## Open questions

Nobody has yet followed this chapter from its first step to its last, so a step may need a hint that is missing here.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): run the chapter from the first step to the last as it is printed, and enter what differs from what each step says you should see.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](references.md#maker-code))
  - src/bringup/launch/bringup.launch.py, joystick_control_launch
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions get_bus_servo_state and get_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_read_position and bus_servo_read_and_unpack (and the two functions called that do not exist)
  - src/driver/ros_robot_controller_msgs/msg/BusServoState.msg
  - src/driver/controller/controller/step_controller.py, function set_step_mode_base
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](references.md#maker-schematic)): sheet 2, power input
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](references.md#maker-manual-chapter-1))

  <details>
  <summary>6 places cited</summary>

  - section 1.3.2.2
  - section 1.3.1 and section 1.3.2
  - section 1.3.2.2 and section 1.4.2.1
  - section 1.3.1.1
  - section 1.3.1
  - section 1.1.2

  </details>

- [Pull request 3 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/3) ([details](references.md#maker-code-pull-request-3)): (open, not merged)
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](references.md#maker-control-board-firmware))
- [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([details](references.md#nvidia-jetson-nano-module-data-sheet)): table 28
- [Jetson Nano developer kit user guide](https://developer.download.nvidia.com/embedded/L4T/r32-3-1_Release_v1.0/Jetson_Nano_Developer_Kit_User_Guide.pdf) ([details](references.md#nvidia-jetson-nano-developer-kit-user-guide)): page 3
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](references.md#ros2-rclpy-source)): rclpy/rclpy/executors.py, class SingleThreadedExecutor (an error in a service's program is raised again and ends the node)

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
