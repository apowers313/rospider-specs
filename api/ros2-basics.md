<!--
title: ROS 2 basics on this robot
description: "How to reach ROS 2 on this robot from the robot itself or another computer -- a shell in the container, the commands that list what exists, settings, delivery, names, frames and time."
part: api
status: draft
order: 2
group: Use the robot
-->
# ROS 2 basics on this robot

ROS 2 carries the messages between the programs of the robot: walking commands, servo positions, pictures and scans. Your own program
joins the same exchange to read a sensor or to ask for a movement. This is the way into the upper two of the three [control layers](control-layers.md). The other ways in are the
[bridge for web clients](network-services.md#bridge-for-web-clients), or to stop the maker's programs and talk to the control board yourself.

ROS 2 runs only in the robot's Docker container, a second Linux system beside the computer's own. So begin in a shell there that has loaded the maker's settings.
Remember one thing: your program and the robot's must agree on a few settings and names. If one of them does not match, you get silence, not an error.

This page rests on readings of the examined robot of 2026-12-29, all taken in the container, and on the maker's files. Reaching the robot's ROS 2
from another computer was not tried. ROS 2 itself is explained only as far as you need it here; the rest is in the
[ROS 2 Humble documentation](../overview/references.md#ros2-humble-documentation).

The drawing shows the two places where your program can run, and how a reading of the battery voltage gets there. In both places the program needs the robot's *domain number*, 14:
only programs with the same number find each other.

```mermaid
flowchart TB
  login(["Your login on the<br/>robot's computer:<br/>Ubuntu 18.04, no ROS 2"])
  board["Control board"]
  subgraph container ["Container with ROS 2"]
    shell["Shell with the<br/>maker's settings"]
    driver["Board driver"]
    topic["Topic for the<br/>battery voltage"]
    yours(["Your program or<br/>a ros2 command"])
  end
  other(["Your program on<br/>another computer"])
  login -- "docker exec" --> shell
  shell -- "starts it on<br/>domain 14" --> yours
  board -- "voltage" --> driver
  driver -- "publishes" --> topic
  topic -- "message, if the<br/>delivery settings fit" --> yours
  topic -. "network, domain 14<br/>(not tried)" .-> other
```

## How a reading reaches your program

Follow one reading of the battery voltage. The control board measures it and reports it to the board driver (`/ros_robot_controller`). The board driver is a
*node*: a running program, or a part of one, that has a name in ROS 2. About once a second it publishes, that is sends out, the voltage on the *topic* `/ros_robot_controller/battery`.
A topic is a named channel, and each has a *type* that says which fields its messages have. This one has the type
`std_msgs/msg/UInt16`, a single whole number. It counts millivolts, so 11261 means 11.3 V.

Your program subscribes to that topic, that is, it asks for the messages. No central program brings the two together. A messaging library inside every ROS 2 program, here Fast DDS, announces the
program's nodes and topics, and the others find them. But it joins only programs with the same domain number. Your program takes that number from
the shell that starts it, so it matters where you start it.

Then the library compares the *delivery settings* of the two ends, for example whether a lost message is sent again. If they fit, the reading arrives and ROS 2
calls the function that you named for it. If they do not fit, it never arrives.

A command goes the same way in the other direction: your program publishes and a program of the maker subscribes. For a question with one answer there
are *services*, and for a longer job that ends with a result there are *actions* ([services and actions](ros2-services.md)).

This has three consequences:

- **The shell decides.** A program that was started without the maker's settings is on domain 0 and finds none of the robot's topics.
- **A mistake is silent.** When you hear nothing, go through [the checks below](#when-nothing-arrives) instead of waiting for an error.
- **The end of your program does not stop the robot.** Its messages end, but a [walk at a velocity](walking.md#walk-at-a-velocity) that they started goes on.

How this is known: the names, the type, the library and the domain number are measured; the rate and the value 11261 were read on 2026-12-28. How programs find each other is
from the [ROS 2 Humble documentation](../overview/references.md#ros2-humble-documentation). What a program does on domain 0 is inferred, and that a walk goes on is from Hiwonder's code.

## Get a shell

To get the right settings, begin with a shell in the container, because the computer's own system has no ROS 2. The robot must be on. Log in to the computer as described under
[connect to the robot](../software/network.md#connect-to-the-robot), then type this. It moves nothing (no run of this form on the examined robot is recorded):

```sh
docker exec -it -u ubuntu -w /home/ubuntu rospider /bin/zsh
```

You are in the right place when `echo $ROS_DISTRO` prints `humble`. Leave with `exit`; the robot's programs keep running.
If Docker says that the container is not running, see [recover from a fault](../software/operations.md#recover-from-a-fault).

For one command without a shell that stays open, use this form. The ROS readings in this spec were taken with it on the examined robot:

```sh
docker exec -u ubuntu -w /home/ubuntu rospider /bin/zsh -c 'source ~/.zshrc; ros2 topic list'
```

Here the file `~/.zshrc` has to be named, because only a shell that stays open reads it by itself. The file prints nine lines of its own before the answer, so a script must
skip them. If you type `bash` in place of `zsh`, nothing of ROS 2 is loaded.

The file first loads the maker's switches from `~/ros2_ws/.typerc`: the domain number, the kind of microphone and so on. Then come ROS 2 Humble, the maker's
workspace (the folder with the maker's programs), and two folders with software of others, among it the camera's driver. The order matters, because a package that is loaded later hides an earlier one of the same name.
Each step is on [ROS 2 set-up](../rebuild/ros-setup.md#the-four-shell-files), and what the parts of the two commands do is on
[the container's page](../software/container.md#getting-a-shell-with-ros-ready).

### Start a program of your own

Your program needs the same settings, so start it from such a shell, or in the second form in place of `ros2 topic list`. To bring its files into the container, use the
[shared folder](../software/container.md#folders-shared-with-the-computer): what you save on the computer in `/home/ubuntu/docker/tmp` is in the container under
`/home/ubuntu/share/tmp`. Modules that you can import are on [Python libraries](python-libraries.md).

How this is known: measured, with the second form of the command, and the robot's own files `~/ros2_ws/.zshrc`, `~/ros2_ws/.robotrc` and `~/.bashrc`, read.

## Commands that list what exists

In that shell you can ask the robot itself which names a program of yours can use. The commands below only read. Find your question in the first column, and put a name from one of the lists
in place of the angle brackets. The page in the last column explains what the names mean. If a command does not end by itself, as `ros2 topic hz` does not, stop it with Ctrl+C.

A *parameter*, in the last row, is a setting that a node keeps while it runs.

| Question | Command | Explained on |
|---|---|---|
| Which nodes run? | `ros2 node list` | [nodes](ros2-nodes.md) |
| What does one node publish, subscribe to and answer? | `ros2 node info <node>` | [nodes](ros2-nodes.md) |
| Which topics exist, with their types? | `ros2 topic list -t` | [topics](ros2-topics.md) |
| What does a topic say now? | `ros2 topic echo --once <topic>` | [sensor interfaces](sensor-interfaces.md) |
| How often do messages arrive? | `ros2 topic hz <topic>` | [topics](ros2-topics.md) |
| Who publishes and subscribes, with which delivery settings? | `ros2 topic info -v <topic>` | [topics](ros2-topics.md) |
| Which services exist, with their types? | `ros2 service list -t` | [services](ros2-services.md) |
| Which actions exist, with their types? | `ros2 action list -t` | [actions](ros2-services.md#actions) |
| What are the fields of a type? | `ros2 interface show <type>` | [message types](ros2-message-types.md) |
| Which parameters does a node have now? | `ros2 param dump <node>` | [parameters](ros2-parameters.md) |

Start with `ros2 topic list -t`: it gives you the name and the type, the two things that a program needs to subscribe. What starts all the nodes
is on [launch files](ros2-launch-files.md); a launch file is a list of programs that ROS 2 starts together.

`ros2 node list` warns that some nodes share one name. That is normal on this robot, because several programs each bring their own copy of a [helper node](ros2-nodes.md): `/controller_client` stood in the list six times,
`/step_controller` and `/joint_control` four times each. But a command that takes a node's name cannot tell such nodes apart.

How this is known: measured. What the lists printed on the examined robot is in the files of 2026-12-29 under `evidence/`. No run of `ros2 topic echo` or `ros2 topic hz` is recorded;
they are ordinary commands of ROS 2.

## Settings that must match

Those names appear only if your program and the robot's agree on a few settings, all of them environment variables. A shell opened as above has them already. Read this
section if your program starts in another way or runs on another computer. Three settings decide:

- **`ROS_DOMAIN_ID`**, the domain number, must be 14 on both sides.
- **`RMW_IMPLEMENTATION`** chooses the messaging library. It is not set on the robot, so ROS 2 uses Fast DDS; leave it unset on your side too.
- **`ROS_LOCALHOST_ONLY`** must not be 1, because that keeps ROS 2 inside one computer.

Of the three the maker sets only the domain number, in the file `~/ros2_ws/.typerc`. What the other settings of ROS 2 do is in the [reference](#reference) below.

You can leave the messaging library as it is. If you want the other one that is installed, Cyclone DDS, mind its settings file, `/etc/cyclonedds/config.xml`, to which the maker's variable `CYCLONEDDS_URI` points.
The file has no effect as long as Fast DDS is in use. It limits Cyclone DDS to the computer
itself ([its content](../rebuild/ros-setup.md#the-unused-file-for-cyclone-dds)). If you switch to Cyclone DDS and leave the file as it is, programs on other computers should no longer see the robot's (inferred).

To change a setting for good, follow [configuration](../software/configuration.md#how-to-change-a-setting). The robot's programs read it only at their start, so they must then be started again. The joints move when they do, so rest the body and the arm on a support first.

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

How this is known: the values are measured. What `ROS_DOMAIN_ID` and `ROS_LOCALHOST_ONLY` do is from the [ROS 2 Humble documentation](../overview/references.md#ros2-humble-documentation).

## From another computer

With the same settings a program should also work from your own computer, in the same network as the robot. You want this when the robot's computer is too slow for the work. The maker's manual, for
example, runs RViz, a viewer for maps and sensor data, on a second computer for that reason
([mapping and navigation course](../overview/references.md#maker-manual-chapter-5) section 5.1). None of this section was tried on the examined robot.

A lost connection ends your messages, not what they started. So do not walk the robot by velocity from here. [Walk a counted number of steps](walking.md#walk-a-few-steps) instead, because that ends by itself.

Do not subscribe to the full camera pictures or the camera's points from here either. On another ROSpider [every camera topic fell to 1.2 messages a second](../overview/known-problems.md#one-slow-reader-can-slow-every-camera-stream) while a second computer
did so, and the robot's own programs may then wait too. Make the pictures smaller on the robot first.

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

1. Install ROS 2 Humble on your computer and join [the robot's network](../software/network.md#connect-to-the-robot).
2. Read the domain number in the robot's container with `echo $ROS_DOMAIN_ID`. On the examined robot it is 14.
3. Set the same number in the shell on your computer: `export ROS_DOMAIN_ID=14`. Do not take it from the
   maker's published [settings file](../overview/references.md#maker-simulation-settings-file) for the second computer, because that file holds another number, 12.
4. Type `ros2 topic list`. It should show the robot's topics. If it does not, go through [the checks below](#when-nothing-arrives).
5. Only for the maker's own message types, build the maker's message packages. Topics of standard types, such as `/scan`, work without them. Copy the folders `interfaces`, `kinematics_msgs`,
   `servo_controller_msgs`, `arm_kinematics_msgs` and `ros_robot_controller_msgs` into a workspace of your own and run `colcon build`. You find them on the robot in
   `/home/ubuntu/ros2_ws/src`, or in the [public code](../overview/references.md#maker-code), where they are the same.

To undo it, close that shell; nothing on the robot was changed. A program without ROS 2 uses the
[bridge for web clients](network-services.md#bridge-for-web-clients) instead.

How this is known: the domain number, and that the message packages are the same in both places, are measured; the number 12 is from the maker's published file; the slow camera topics were measured by a student team on its own robot.

## Delivery settings

Once two programs see each other, the delivery settings of the topic still have to fit. The publisher offers a kind of delivery and the subscriber asks for one. If it
asks for more than is offered, it gets nothing.

In Python the default works for every sensor and command topic of the robot, because they fit "reliable, volatile": a lost message is sent again, and you get only what is sent after you subscribed.
For the lidar's scans, for example, the call in your node is `create_subscription(LaserScan, '/scan', callback, 1)`. Here `callback` is your function, and the 1 is the number of messages that may wait.

Only two topics that you are likely to need are different. `/tf_static` (the fixed coordinate frames) and `/robot_description` (the robot's model) are kept for late
subscribers, so ask for "transient local" there; otherwise you miss what was sent before you came.

The Delivery column on [topics](ros2-topics.md) writes these settings as, for example, "reliable, volatile, last 1". For the topics of public programs it leaves out the number; those stand on [delivery settings](../rebuild/ros-setup-delivery.md#the-public-programs). The table says what each word means in ROS 2 in general, and what it asks of your subscriber:

| Word | Meaning | What a subscriber must do |
|---|---|---|
| reliable | A lost message is sent again | May ask for reliable or best effort |
| best effort | A lost message stays lost | Must ask for best effort; asking for reliable gets nothing |
| volatile | Only messages sent after you subscribed arrive | Must ask for volatile; asking for transient local gets nothing |
| transient local | The last messages are kept and given to a late subscriber | Must ask for transient local to get the kept ones |
| last N | At this end up to N messages may wait | Nothing; it is not compared |

The number behind "last" matters when you send commands. The walking program (`/controller`) and the servo program (`/controller_manager`) let only the last one wait, so two commands sent without a pause can become one.

The Delivery column shows the settings of the robot's main node on each topic; those of every publisher and subscriber are in the tables of [the graph](../rebuild/ros-setup.md#every-end-of-the-graph).

How this is known: the settings of the robot's topics were measured on 2026-12-29; that commands can become one is from Hiwonder's code. The words are those of ROS 2.

## Names and name spaces

Settings that fit are not enough: your program also has to give the topic's name exactly. After a normal start the robot's nodes run without a *name space*, a prefix that keeps the names of several robots apart:
the walking program is `/controller`, not `/robot_1/controller`. The camera's node is the exception, `/aurora/aurora`.

In the maker's code a name that begins with `~/` stands under the node's own name: `~/traveling` in the node `/controller` is
`/controller/traveling`. Use the full name in your program.

### Several robots in one network

With two robots in one network the same names exist twice. So give each robot a domain number of its own, because programs with different numbers do not find each other. The maker has two other switches for this in `~/ros2_ws/.typerc`: `HOST`, the robot's name, and `MASTER`, the name of the leading robot.
They are both `/` as shipped. The launch files for mapping, navigation and some examples read them, as the default of their arguments `robot_name`
and `master_name`. But the programs that start at power-on do not, so these switches alone do not keep two robots apart. Which names follow a name space and which do not is on
[ROS 2 set-up](../rebuild/ros-setup.md#names-and-remappings).

How this is known: the node names are measured; the rest is from the robot's own files, for example `slam/launch/slam.launch.py`.

## Coordinate frames and time

A message that has arrived still has to be read correctly: against which axes, and from which moment. Each is told in full on another page:

- Which coordinate frame a sensor's message uses: [sensor interfaces](sensor-interfaces.md#coordinate-frames).
- What the time in each sensor's message means: [time stamps](sensor-interfaces.md#time-stamps).
- Which way the axes point, and the units: [conventions](../overview/conventions.md#units-axes-and-number-formats).

The times themselves can be wrong, because the robot's clock is wrong after the start until the network is up. On 2026-12-29 it [jumped ahead](../software/startup.md#the-clock-is-wrong-for-a-while-after-the-start) by about two and a half hours.
So wait for the network before you start a recording, and measure durations with a clock that does not jump, such as `time.monotonic()` in Python.

How this is known: measured.

## When nothing arrives

A wrong setting, a wrong name and a silent sensor all look the same: no message comes, and no error says why. So go through the path of a message in order, in the shell from which your program starts. All commands only read.

1. **Is ROS 2 loaded?** `echo $ROS_DISTRO` must print `humble`. If it prints nothing, you are on the computer's own system or in `bash`: [get a shell](#get-a-shell) again.
2. **Is it the right domain?** `echo $ROS_DOMAIN_ID` must print 14, or the number of your robot.
3. **Is the topic there?** Look for its exact name and type in `ros2 topic list -t`. If the domain is right and the robot's topics are still missing, the maker's programs probably do not run ([operations](../software/operations.md#see-what-is-running)).
4. **Does anybody send?** `ros2 topic hz <topic>` counts the messages. A topic can exist and be silent: `/imu` was silent on 2026-12-29, when the control board had no battery power.
5. **Do the delivery settings fit?** `ros2 topic info -v <topic>` shows those of both ends while your program runs. Compare them with [the table above](#delivery-settings).

If camera pictures arrive at first and stop after some minutes, the cause is another one. Programs on one computer pass messages through shared memory, and the library's block of it is smaller than one color picture (that this stops them is inferred).
The cure is on [operations](../software/operations.md#restart-the-camera-program-with-larger-shared-memory).

How this is known: the silent topic and the settings are measured. The order of the checks follows from the path of a message; it was not tried as a whole on a real fault.

## Reference

Two small tables answer what each setting of ROS 2 on the robot does. The three that [must match](#settings-that-must-match) are among them. The first table has the variables of ROS 2 and its messaging library, which none of the maker's files sets:

<!-- BEGIN GENERATED table file=data/software/settings.yaml columns=name,shipped_value,effect where=subject:ros,kind:environment-variable notes=no -->
| Setting | Value as shipped | Effect |
|---|---|---|
| RMW_IMPLEMENTATION | not set | Which messaging library ROS 2 uses. Use the same one on both sides. |
| ROS_LOCALHOST_ONLY | 0 | With 1, ROS programs on another computer no longer see the robot's. |
| FASTRTPS_DEFAULT_PROFILES_FILE | not set | Lets you give the messaging library a settings file, for example with a larger shared-memory block for camera pictures. |
<!-- END GENERATED -->

The second has the maker's switches in `~/ros2_ws/.typerc`:

<!-- BEGIN GENERATED table file=data/software/settings.yaml columns=name,shipped_value,effect where=subject:ros,kind:switch notes=no -->
| Setting | Value as shipped | Effect |
|---|---|---|
| HOST | / | A name was meant to become the prefix of map making and navigation. The launch files join the names wrongly, so with any value but / navigation should not start and mapping should not work. The start at power-on does not read it. (inferred) |
| MASTER | / | It was meant to name the leading robot when several share a map. It only makes the name of one frame, which no program uses. (Hiwonder's code) |
| ROS_DOMAIN_ID | 14 | Only programs with the same number see each other. A computer beside the robot needs 14 too. |
| CYCLONEDDS_URI | file:///etc/cyclonedds/config.xml | Nothing as shipped, because the robot's programs use the other library, Fast DDS. |
<!-- END GENERATED -->

For a single robot you can leave all of them as they are; only the domain number has to be known on your side. Before you change one, open the full table. It says where the setting is made, which values it takes, and what happens without it.

<details>
<summary>All eight settings of ROS 2: allowed values, effect if missing, file</summary>

<!-- BEGIN GENERATED table file=data/software/settings.yaml columns=name,shipped_value,allowed_values,value_if_missing,set_in,takes_effect,known_by where=subject:ros -->
| Setting | Value as shipped | Allowed values | If it is missing | Set in | Takes effect | Known by |
|---|---|---|---|---|---|---|
| HOST | / | /; a name such as robot_1 was meant for several robots in one ROS domain, but should not work | The launch files that read it stop with an error. (Hiwonder's code) | /home/ubuntu/ros2_ws/.typerc in the container | start the robot's programs again; a shell that is already open keeps the old value | measured |
| MASTER | / | /; the name of a leading robot was meant for several that work together, but changes nothing | The launch files that read it stop with an error. (Hiwonder's code) | /home/ubuntu/ros2_ws/.typerc in the container | start the robot's programs again; a shell that is already open keeps the old value | measured |
| ROS_DOMAIN_ID | 14 | 0 to 232; the documentation of ROS 2 advises 0 to 101 | The domain number is 0. A program then sees none of the robot's topics, and no error is shown. (inferred) | /home/ubuntu/ros2_ws/.typerc in the container | start the robot's programs again; a shell that is already open keeps the old value | measured |
| CYCLONEDDS_URI | file:///etc/cyclonedds/config.xml | the address of a settings file | Nothing changes on this robot. | /home/ubuntu/ros2_ws/.typerc in the container | start the robot's programs again; a shell that is already open keeps the old value | measured |
| RMW_IMPLEMENTATION | not set | rmw_fastrtps_cpp (Fast DDS), rmw_cyclonedds_cpp (Cyclone DDS); both are installed | ROS 2 uses Fast DDS. This is the state as shipped. | not set; the maker's file .typerc in the container has a line for it that is switched off | starting the programs again | measured |
| ROS_LOCALHOST_ONLY | 0 | 0: programs on other computers are seen. 1: only programs on this computer | The same as 0. (inferred) | ROS 2's own set-up files under /opt/ros/humble in the container (inferred) | starting the programs again | measured |
| FASTRTPS_DEFAULT_PROFILES_FILE | not set | the path of a Fast DDS settings file | Fast DDS uses its built-in values, among them a shared-memory block of about 0.5 MB. This is the state as shipped. | not set | starting the program again | measured |
| config.xml | does not apply | does not apply | Nothing changes on this robot. | /etc/cyclonedds/config.xml in the container | starting the programs again | measured |

- **CYCLONEDDS_URI:** The line that would choose Cyclone DDS (RMW_IMPLEMENTATION) stands in the same file and is switched off.
- **RMW_IMPLEMENTATION:** The settings file for Cyclone DDS that the robot holds limits it to the computer itself. If you switch to Cyclone DDS and leave that file as it is, programs on other computers should no longer see the robot's (inferred, not tried).
- **FASTRTPS_DEFAULT_PROFILES_FILE:** The cure for camera pictures that stop arriving uses it (software/operations.md).
- **config.xml:** A companion file, /etc/sysctl.d/10-cyclone-max.conf in the container, was added with it. The settings use the old form of version 0.7 and before (NetworkInterfaceAddress, MinimumSocketReceiveBufferSize), while Cyclone DDS 0.10.4 is installed; whether that version still takes them was not tried.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

ROS 2 itself is public software. Which package comes from whom, the messaging library included, is on [the ROS 2 workspace](../software/ros2-workspace.md) and
[the software stack](../software/software-stack.md).

**Next:** [walking](walking.md) to send the first command that moves the robot, or [sensor interfaces](sensor-interfaces.md) to read a first sensor, which moves nothing.

## Open questions

Nobody has yet reached the robot's ROS 2 from a second computer. Until somebody has, treat that section as a plan. In the container the main gap is load: how many programs of your own
the computer carries beside the robot's is not known.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Settings that must match:** read the same settings from the environment of a running robot program and note any difference from the files.
- TODO(robot-on): **From another computer:** measure whether camera pictures arrive whole on the other computer, over Wi-Fi and over a cable.
- TODO(robot-on): **Commands that list what exists:** note which of these commands are slow or incomplete on this robot, and what to do then.
- TODO(robot-on): whether starting a second program with a different messaging library or domain disturbs the robot's own programs.
- TODO(robot-on): how many extra subscribers to the camera topics the computer can serve before the rates drop.
- TODO(robot-on): **From another computer:** on a computer in the robot's network run `ros2 topic list` with `ROS_DOMAIN_ID` 14 and then 12, only listing. It settles whether the robot's topics are seen as shipped and which number counts.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>7 places cited</summary>

  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)

  </details>

- [Hiwonder's manual, chapter 5](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/5_Mapping_and_Navigation_Course.html) ([details](../overview/references.md#maker-manual-chapter-5)): section 5.1
- [Hiwonder's published .typerc](https://drive.google.com/drive/folders/14vpqxGBRmrJOEMnqXS1iwp8ipDndMqwE#.typerc) ([details](../overview/references.md#maker-simulation-settings-file))
- [ROS 2 Humble documentation](https://github.com/ros2/ros2_documentation/tree/humble) ([details](../overview/references.md#ros2-humble-documentation))
  - topic "The ROS_DOMAIN_ID"
  - topic "The ROS_LOCALHOST_ONLY variable"
- [Fast DDS shared memory](https://fast-dds.docs.eprosima.com/en/v2.6.8/fastdds/transport/shared_memory/shared_memory.html) ([details](../overview/references.md#eprosima-fast-dds-shared-memory-documentation)): section "Shared Memory Transport", default of segment_size

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
