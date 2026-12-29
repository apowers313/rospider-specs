<!--
title: Network services
description: "How a program or a person uses what the robot offers over the network -- topics and services for programs without ROS 2, camera pictures in a browser, what the phone app uses, and copying files."
part: api
status: draft
order: 15
group: Serial protocols and network
-->
# Network services

Two servers on the robot let a device that has no ROS 2 (the messaging system that joins the robot's programs) work
with the robot over the network. The bridge for web clients passes messages in both directions, so a web page or a small program can
read a sensor or make the robot walk. The camera page shows the camera's pictures in a browser. The maker's phone app
needs both. The two servers stand between your device and the robot's own programs, and they start together with those programs. Remember one thing
before you send a motion: a lost connection ends your messages, not the walk that they started.

What the two servers do is taken from their public source code and documentation, and that they run was measured on the examined robot. No client
was connected to either one for this spec, so every message and page address below is untested.

Read first: [network](../software/network.md#connect-to-the-robot), which tells how your device and the robot come into the
same network. How to protect the robot there is on [accounts and security](../software/accounts-and-security.md).

The drawing shows that both servers sit beside the robot's own programs, and that a command from the bridge
ends at the same walking program as any other.

```mermaid
flowchart TB
  program(["Your program"])
  browser(["Web browser"])
  subgraph robot["The robot, in the container"]
    bridge["Bridge for web clients"]
    page["Camera page"]
    driver["Board driver"]
    walking["Walking program"]
    camera["Camera driver"]
  end
  program <-- "JSON, port 9090" --> bridge
  bridge -- "walking commands" --> walking
  driver -- "battery voltage" --> bridge
  page -- "pictures, port 8080" --> browser
  camera -- "picture topics" --> page
```

## How a reading reaches your device

Follow one battery reading from the robot to a web page. The [control board](../hardware/control-board.md), to which the battery and the servos
are joined, reports the voltage about once a second. The board driver (`/ros_robot_controller`) receives it. This program runs in
[the container](../software/container.md), the closed-off Linux system on the robot's computer that holds ROS 2. It publishes the voltage on a
topic, which is a named stream of messages: `/ros_robot_controller/battery`. A ROS 2 program would subscribe to that topic, which means that it asks to receive every message.

Your web page has no ROS 2, so it asks the bridge (`/rosbridge_websocket`) to subscribe for it. The page opens a WebSocket to the bridge, a connection
that stays open and carries messages both ways. Then it sends one line of JSON text that names the topic. From then on the bridge sends every new
reading as JSON text, until the page asks it to end or the connection closes.

A command takes the same way in the other direction. The bridge publishes it on a topic, and the program that listens there,
for example the walking program (`/controller`), carries it out. Pictures go another way: the camera page (`/web_video_server`)
takes them from the picture topics and gives them to a browser, without the bridge.

This has three consequences:

- The bridge moves nothing by itself, but a motion command through it moves the robot like one from a program on the robot.
- When the connection breaks, no further command arrives, also no stop. A walk without an end goes on.
- Readings and pictures come from other programs, not from the two servers. If the program that publishes a topic does not run, you connect and receive nothing.

How this is known: the nodes and topics are measured (`evidence/2026-12-29-computer-and-container/ros-graph.json`), the pace of the battery
reading too (2026-12-28). That a robot walks on after its client has gone is inferred from the maker's code.

## Which service to use

Because messages and pictures go separate ways, first choose the server by what your device should do. You reach it at the robot's address and a port, the number that selects
the server.

| You want | Use | Node | Port |
|---|---|---|---|
| Topics and services from a web page, or from a language without ROS 2 | [bridge for web clients](#bridge-for-web-clients) | `/rosbridge_websocket` | 9090 |
| Camera pictures in a browser | [camera page](#camera-page) | `/web_video_server` | 8080 |

A program of your own needs only these two ports. If your computer has ROS 2, you need neither server: join the robot's topics
as told on [ROS 2 basics](ros2-basics.md#from-another-computer) (not tried on the robot). For files and a command line, use the
[login](#login-on-the-command-line).

How this is known: measured on 2026-12-29; the bridge's port stands in
`evidence/2026-12-29-computer-and-container/ros-parameters.txt`. The port of the camera page is the program's default, and the maker's
launch file (the file that starts it) sets none.

## Bridge for web clients

The bridge is the server for everything except pictures in a browser. It gives you the robot's
[topics](ros2-topics.md) and its [services](ros2-services.md), which are requests that a program answers. It is public software,
[rosbridge_suite](../overview/references.md#robotwebtools-rosbridge-source), installed as a ready-made package in version 2.0.1.
A client exchanges JSON messages with it; the [rosbridge protocol](../overview/references.md#robotwebtools-rosbridge-protocol)
section 4 describes every one.

### Read a topic

Start with the battery voltage, because reading it moves nothing. The robot's programs must be running. A client in Python or JavaScript need not
write the messages itself, since libraries such as roslib do. By hand, open a WebSocket to
`ws://<address of the robot>:9090` and send the first line as text; the second line ends the asking (not tried on the robot):

```json
{"op": "subscribe", "topic": "/ros_robot_controller/battery", "type": "std_msgs/msg/UInt16"}
{"op": "unsubscribe", "topic": "/ros_robot_controller/battery"}
```

About once a second you should then receive
`{"op": "publish", "topic": "/ros_robot_controller/battery", "msg": {"data": 11261}}`. The number is the voltage in millivolts, here 11.3 V
([battery](sensor-interfaces.md#battery)).

For another topic, change the name and the type; both are listed on [topics](ros2-topics.md). The bridge takes type names with or without `/msg/` in the middle; the
maker's PC program uses the short form. When you publish, use only fields that the type has, because the bridge refuses a message
with any other field.

How this is known: the form of the messages is that of the protocol named above, and the value 11261 was read on the robot on 2026-12-28 with another
program. For the refused field and the two forms of a type name no source is recorded.

### Make the robot walk

Walking needs more care than reading, because the robot must be able to stop without you. Publish a counted walk as on
[walking](walking.md#walk-a-few-steps): it ends by itself, also when the connection is lost. Two other commands do not:

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=zero-steps-means-forever form=short -->
- HAZARD: A walking command with 0 steps also walks without end. ([full text](walking.md#choose-the-values-of-a-counted-walk))
<!-- END GENERATED -->

The count is the field `steps` of the message; always write it, because a message without it counts as `steps` 0. If the robot walks on after your
connection is gone, [stop the robot](walking.md#stop-the-robot) from a shell in the container.

How this is known: the maker's code, read and not tried; that a counted walk ends by itself is measured. No walk was commanded
through the bridge.

### Ask what exists

A client can also ask the robot what it offers, in place of a list typed into your program. The node `/rosapi` runs beside the bridge and answers such questions
as services: `/rosapi/topics` lists all topics with their types, and `/rosapi/services` lists all services. The complete list is under
[services and actions](ros2-services.md#bridge-for-web-clients).

How this is known: that the node runs is measured; what its services do is from the public source.

### How the bridge is set

Two of the bridge's settings can surprise a client. The bridge answers one service call at a time (`call_services_in_new_thread` is false), so a second
call waits while a slow one is being answered. It also sets no time limit of its own (`default_call_service_timeout` is 0.0). Name a time limit
in a call that may be slow.

None of the recorded settings can be changed while the bridge runs. They are in the [reference](#reference) at the end of this page.

How this is known: the public source of version 2.0.1; the values on the running robot are measured.

## Camera page

Pictures have a server of their own, the camera page, which shows them in an ordinary web browser. It is the public program
[web_video_server](../overview/references.md#robotwebtools-web-video-server-source), built from source on the robot and not changed by the
maker. Its package calls itself version 1.0.0.

Start with the first address, because it lists the picture topics for you. The other three show one topic whose name you
already know; put `http://<address of the robot>:8080` in front of them (none was tried on the robot):

| Page address | What its documentation says it shows |
|---|---|
| `http://<address of the robot>:8080/` | a list of the picture topics, with links |
| `/stream_viewer?topic=<topic>` | a page with the moving picture |
| `/stream?topic=<topic>` | the moving picture alone |
| `/snapshot?topic=<topic>` | one picture |

In place of `<topic>` write a picture topic such as `/depth_cam/rgb/image_raw`, the color picture of the
[depth camera](sensor-interfaces.md#depth-camera). Only topics that are published give a picture. Width, height, quality and stream type can be
added to the address, as section "URL Parameters for Streaming" of the project's page explains. That page describes a newer version than the
robot's, so a setting named there may be missing here.

Close a viewer that you do not need, because each one costs the robot's computer work. How much was not measured.

How this is known: version and origin are measured. The addresses are from the project's documentation; the phone app uses
`/stream` and `/snapshot` in this form (inferred, from the app's program).

## The phone app's use of these services

The maker's two remote programs use the same servers as your own program would, so they show what can be done
through them. The table tells which program uses which:

| Program | [Bridge](#bridge-for-web-clients) | [Camera page](#camera-page) |
|---|---|---|
| Phone app WonderNex | yes, for every screen: it publishes and calls services, and subscribes to nothing | yes: `/stream` for the moving picture, `/snapshot` for picking a color |
| PC program RoSpider Terminal | yes: two topics | no |

Do not run two of these programs, or one of them and your own, at the same time, because their walking commands would mix. To learn what an app sends,
watch the topics it uses; those of every screen are on [maker applications](maker-applications.md#phone-app-modes).

How this is known: inferred, from the [Android app](../overview/references.md#maker-android-app) and the
[PC program](../overview/references.md#maker-pc-program) themselves, read and not run.

## Login on the command line

For work that neither server covers, such as copying files or starting programs, log in to the computer itself. How to do that is under
[connect to the robot](../software/network.md#connect-to-the-robot). ROS 2 is not there but in the container, so go on with
[a shell in the container](../software/container.md#getting-a-shell-with-ros-ready).

The login program is OpenSSH 7.6 of Ubuntu 18.04, so `scp` and `sftp` copy files to and from the robot. To hand a file to a program in the
container, put it into the folder `/home/ubuntu/docker/tmp` on the computer. It is at once in `/home/ubuntu/share/tmp` in the
container, and the other way round ([shared folders](../software/container.md#folders-shared-with-the-computer)).

How this is known: the version and the shared folder are measured.

## When nothing arrives

If your device reaches the robot but no answer, reading or picture comes, look for one of these causes:

- **The robot is still starting.** The bridge is the last of the robot's programs to start, on one measured start about 80 s after the
  computer's system began. It runs when `ros2 node list`, typed [in the container](ros2-basics.md#get-a-shell), shows `/rosbridge_websocket`.
- **The server has ended.** Neither one starts again by itself. [Start the robot's programs again](../software/operations.md#start-the-robots-programs-again)
  (not tried on the robot). Rest the body and the arm on a support first and keep clear, because all legs and the arm then go to the start pose within one second.
- **Nobody publishes the topic.** Some topics exist only while a certain program runs; see [topics](ros2-topics.md).
- **A service call waits for another one.** See [how the bridge is set](#how-the-bridge-is-set).
- **Only the pictures stop, after some minutes.** The camera driver, from which the camera page takes its pictures, has a known fault of this kind.
  See [known problems](../overview/known-problems.md#camera-pictures-stop-arriving-after-some-minutes) for what to do.

How this is known: the order of the start is measured on 2026-12-29, the fault of the pictures on 2026-12-28. That neither server starts again is read
in the launch files that start them (the bridge's own, and Hiwonder's `bringup.launch.py` for the camera page); neither one was ended to try it.

## Reference

When the bridge behaves in a way you did not expect, look here. The table answers what the settings for passing on messages do, in the bridge and in its helper node `/rosapi`, and
which value the robot uses.

<details>
<summary>Settings of the bridge and of its helper node (17 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,node,effect,shipped_value,unit,live_change,known_by where=page:api/network-services.md -->
| Parameter | Node | Effect | Value as shipped | Unit | Can change while running | Known by |
|---|---|---|---|---|---|---|
| port | /rosbridge_websocket | The port that the server asks for. | 9090 | does not apply | no | part maker's document |
| actual_port | /rosbridge_websocket | None: the server writes here the port that it got. | 9090 | does not apply | no | part maker's document |
| url_path | /rosbridge_websocket | The path in the address that a client opens. | / | does not apply | no | part maker's document |
| retry_startup_delay | /rosbridge_websocket | How long the server waits before it tries again when it cannot open its port. | 5.0 | s | no | part maker's document |
| fragment_timeout | /rosbridge_websocket | How long the server keeps the parts of a message that arrives in pieces and is not complete. | 600 | s | no | part maker's document |
| delay_between_messages | /rosbridge_websocket | A pause after every message that the server sends to a client. | 0 | s | no | part maker's document |
| max_message_size | /rosbridge_websocket | The size above which a message to a client is cut into pieces. | 10000000 | bytes | no | part maker's document |
| unregister_timeout | /rosbridge_websocket | How long the server keeps a topic open for publishing after the last client that published on it has gone. | 10.0 | s | no | part maker's document |
| use_compression | /rosbridge_websocket | If true, messages to clients are compressed. | false | does not apply | no | part maker's document |
| call_services_in_new_thread | /rosbridge_websocket | If true, several service calls can run at once; if false, one waits for the other. | false | does not apply | no | part maker's document |
| default_call_service_timeout | /rosbridge_websocket | The time allowed for a service call that names none itself; 0.0 means no limit. | 0.0 | s | no | part maker's document |
| send_action_goals_in_new_thread | /rosbridge_websocket | If true, several action goals can run at once; if false, one waits for the other. | false | does not apply | no | part maker's document |
| bson_only_mode | /rosbridge_websocket | If true, every message is sent as BSON, a binary form of JSON, in place of text. | false | does not apply | no | part maker's document |
| websocket_ping_interval | /rosbridge_websocket | How often the server sends a ping to a client to see whether the connection still stands; 0 means never. (inferred) | 0 | s | no | part maker's document |
| websocket_ping_timeout | /rosbridge_websocket | How long the server waits for the answer to a ping before it closes the connection. (inferred) | 30 | s | no | part maker's document |
| params_timeout | /rosapi | How long the node waits for another node's answer about a parameter. | 5.0 | s | no | part maker's document |
| use_private_service_names | /rosapi | If true, the node's services are named after the node itself; if false, their names begin with /rosapi/. | false | does not apply | no | part maker's document |

- **call_services_in_new_thread:** While a slow service is being answered, a second service call through the bridge waits.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

**Next:** [ROS 2 topics](ros2-topics.md) to look up the name and type of every topic that a client can use, or [walking](walking.md) for
the messages that move the robot.

## Open questions

Because no client was connected, treat your first connection as a test, and begin with a topic that only reads. How fast pictures arrive and what a viewer
costs the computer is also unknown.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Camera page:** open each page address on the robot and enter what it shows.
- TODO(robot-on): **Camera page:** measure picture rate and delay for one viewer, and the load on the computer with and without that viewer.
- TODO(ask-maker): ask whether the services differ on kits with another computer.
- TODO(robot-on): **Bridge for web clients:** run the two messages above from another computer and enter the reply; then give a small program under `examples/` that connects, reads one topic and disconnects.
- TODO(robot-on): **The phone app's use of these services:** use the app on a stand while the bridge's log is shown, and check that no request is refused.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/driver/controller/controller/step_controller.py, function set_step_mode_base
- [Hiwonder's phone program (Android)](https://drive.google.com/drive/folders/1SzHDghipgb-eiQit991knCaPnlXYtHrh#WonderNex-V1.1.3.apk) ([details](../overview/references.md#maker-android-app))
- [Hiwonder's PC program](https://drive.google.com/drive/folders/1bSe7b36dKtH4FgoWORtREqIzb5oGVoOl#RoSpider%20Terminal%20Setup%201.0.0.exe) ([details](../overview/references.md#maker-pc-program))
- [rosbridge_suite](https://github.com/RobotWebTools/rosbridge_suite) ([details](../overview/references.md#robotwebtools-rosbridge-source))

  <details>
  <summary>9 places cited</summary>

  - file rosbridge_server/scripts/rosbridge_websocket.py at tag 2.0.1
  - file rosbridge_server/launch/rosbridge_websocket_launch.xml at tag 2.0.1
  - file rosbridge_library/src/rosbridge_library/capabilities/defragmentation.py at tag 2.0.1
  - file rosbridge_library/src/rosbridge_library/protocol.py at tag 2.0.1
  - file rosbridge_library/src/rosbridge_library/internal/publishers.py at tag 2.0.1
  - file rosbridge_library/src/rosbridge_library/capabilities/call_service.py at tag 2.0.1
  - file rosbridge_library/src/rosbridge_library/internal/services.py at tag 2.0.1
  - file rosbridge_library/src/rosbridge_library/capabilities/send_action_goal.py at tag 2.0.1
  - file rosapi/scripts/rosapi_node at tag 2.0.1

  </details>

- [rosbridge protocol](https://github.com/RobotWebTools/rosbridge_suite/blob/humble/ROSBRIDGE_PROTOCOL.md) ([details](../overview/references.md#robotwebtools-rosbridge-protocol)): section 4
- [web_video_server](https://github.com/RobotWebTools/web_video_server/tree/c23b9078b614abdde9270ddd5d9f13c1fc4ad172) ([details](../overview/references.md#robotwebtools-web-video-server-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
